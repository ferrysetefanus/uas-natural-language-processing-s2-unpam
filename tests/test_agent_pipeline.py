"""Unit tests for Stage 2 — Agentic LLM Verifier & Normalize-and-Retry Loop."""

from __future__ import annotations

import pandas as pd

from src.agent_pipeline import AgenticSKUPipeline, looks_heavily_abbreviated
from src.config import NO_MATCH_SKU_ID, STATUS_AUTO_MATCH, STATUS_NEED_REVIEW, STATUS_NO_MATCH
from src.retriever import HFEmbeddingRetriever


class _MockLLMClient:
    """Deterministic offline mock LLM to test Agentic loop, anti-hallucination, and batching."""

    def __init__(self, mode: str = "match") -> None:
        self.mode = mode
        self.last_provider_used = "MockLLM:unit-test"

    def available_providers(self) -> list[str]:
        return ["MockLLM (unit-test)"]

    def generate_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.0) -> dict:
        if "normalized_query" in system_prompt:
            return {
                "normalized_query": "Teh Botol Sosro Original 350ml Pcs",
                "detected_uom": "Pcs",
                "notes": "Expanded distributor consonant abbreviation",
            }
        if self.mode == "hallucinate":
            return {
                "matched_sku_id": "SKU-9999",
                "status": "AUTO_MATCH",
                "confidence": 0.99,
                "attribute_check": {"brand_match": True},
                "reasoning": "Hallucinated SKU ID test",
            }
        if self.mode == "low_conf":
            return {
                "matched_sku_id": "SKU-0029",
                "status": "AUTO_MATCH",
                "confidence": 0.72,
                "attribute_check": {"brand_match": True, "size_match": True},
                "reasoning": "Kemiripan cukup namun perlu verifikasi manual.",
            }
        if self.mode == "no_match":
            return {
                "matched_sku_id": "NO_MATCH",
                "status": "NO_MATCH",
                "confidence": 0.95,
                "attribute_check": {"brand_match": False, "size_match": False},
                "reasoning": "Produk tidak tersedia di Master SKU.",
            }
        return {
            "matched_sku_id": "SKU-0029",
            "status": "AUTO_MATCH",
            "confidence": 0.96,
            "attribute_check": {
                "brand_match": True,
                "variant_match": True,
                "size_match": True,
                "uom_match": True,
            },
            "reasoning": "Brand, varian Original, ukuran 350ml, dan satuan Pcs cocok eksak.",
        }


def test_abbreviation_detector() -> None:
    assert looks_heavily_abbreviated("TH BTL SSR ORI 350ML") is True
    assert looks_heavily_abbreviated("INDMIE GRG ORI 85GR") is True
    assert looks_heavily_abbreviated("KCP BNG RFL 520ML") is True
    assert looks_heavily_abbreviated("Teh Botol Sosro Original 350ml") is False


def test_agentic_normalize_and_retry_trace() -> None:
    retriever = HFEmbeddingRetriever()
    pipeline = AgenticSKUPipeline(retriever=retriever, llm_client=_MockLLMClient("match"))

    res = pipeline.run_single("TH BTL SSR ORI 350ML")
    assert res["retried"] is True
    assert res["normalized_query"] == "Teh Botol Sosro Original 350ml Pcs"
    assert res["matched_sku_id"] == "SKU-0029"
    assert res["status"] == STATUS_AUTO_MATCH
    assert len(res["agent_trace"]) == 3
    assert "Agentic Loop" in res["agent_trace"][1]["step"]


def test_anti_hallucination_and_gates() -> None:
    retriever = HFEmbeddingRetriever()

    # Anti-hallucination: SKU-9999 is not in retrieved candidates -> forced to NO_MATCH
    hall_pipe = AgenticSKUPipeline(retriever=retriever, llm_client=_MockLLMClient("hallucinate"))
    res_hall = hall_pipe.run_single("TH BTL SSR ORI 350ML")
    assert res_hall["matched_sku_id"] == NO_MATCH_SKU_ID
    assert res_hall["status"] == STATUS_NO_MATCH

    # Low confidence -> coerced to NEED_REVIEW
    low_pipe = AgenticSKUPipeline(retriever=retriever, llm_client=_MockLLMClient("low_conf"))
    res_low = low_pipe.run_single("TH BTL SSR ORI 350ML")
    assert res_low["matched_sku_id"] == "SKU-0029"
    assert res_low["status"] == STATUS_NEED_REVIEW

    # Out-of-catalog -> NO_MATCH
    ooc_pipe = AgenticSKUPipeline(retriever=retriever, llm_client=_MockLLMClient("no_match"))
    res_ooc = ooc_pipe.run_single("Samyang Buldak Carbonara 130g")
    assert res_ooc["matched_sku_id"] == NO_MATCH_SKU_ID
    assert res_ooc["status"] == STATUS_NO_MATCH


def test_batch_execution_with_callback() -> None:
    retriever = HFEmbeddingRetriever()
    pipeline = AgenticSKUPipeline(retriever=retriever, llm_client=_MockLLMClient("match"))
    df = pd.DataFrame({"raw_sku_name": ["TH BTL SSR ORI 350ML", "Teh Botol Sosro Original 350ml"]})
    seen_progress: list[tuple[int, int]] = []

    out_df = pipeline.run_batch(df, "raw_sku_name", progress_callback=lambda i, n: seen_progress.append((i, n)))
    assert len(out_df) == 2
    assert seen_progress == [(1, 2), (2, 2)]
    for col in ["matched_sku_id", "matched_sku_name", "mapping_status", "confidence", "agent_retried", "reasoning"]:
        assert col in out_df.columns


if __name__ == "__main__":
    test_abbreviation_detector()
    test_agentic_normalize_and_retry_trace()
    test_anti_hallucination_and_gates()
    test_batch_execution_with_callback()
    print("All Issue #6 unit tests passed!")
