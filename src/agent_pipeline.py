"""Stage 2: Agentic LLM Verifier with Normalize-and-Retry Loop for SKU Standardization."""

from __future__ import annotations

import re
import time
from typing import Any, Callable

import pandas as pd

from src.config import (
    AGENT_RETRY_THRESHOLD,
    AUTO_MATCH_CONFIDENCE_THRESHOLD,
    NO_MATCH_SKU_ID,
    STATUS_AUTO_MATCH,
    STATUS_NEED_REVIEW,
    STATUS_NO_MATCH,
    TOP_K_CANDIDATES,
)
from src.llm_client import UnifiedLLMClient
from src.retriever import HFEmbeddingRetriever

NORMALIZER_SYSTEM_PROMPT = """Kamu adalah asisten Data Engineer FMCG Indonesia yang ahli menguraikan singkatan nama produk/SKU dari laporan distributor.
Tugasmu: ubah nama produk kotor yang banyak singkatan atau bahasa Inggris menjadi nama produk bahasa Indonesia yang jelas dan lengkap (brand, jenis produk, varian rasa, gramasi/volume, dan satuan seperti Pcs/Pack/Box/Karton).
JANGAN mengarang gramasi atau varian yang tidak ada di teks input.
Kembalikan HANYA JSON valid dengan format:
{"normalized_query": "...", "detected_uom": "Pcs|Pack|Box|Karton|Unknown", "notes": "..."}"""

VERIFIER_SYSTEM_PROMPT = """Kamu adalah Agentic SKU Verifier untuk tim Data Engineering Komersil FMCG Indonesia.
Tugasmu memverifikasi apakah teks SKU kotor cocok secara EKSAK dengan salah satu kandidat Master SKU yang diberikan.

ATURAN KETAT VERIFIKASI:
1. BRAND & PRODUK harus sama persis (contoh: Indomie != Mie Sedaap, Aqua != Le Minerale, Bango != ABC).
2. VARIAN RASA / TIPE harus sama persis (contoh: Original != Less Sugar != Tawar; Cokelat != Vanilla; Klasik != Spesial; Jar != Refill; Light != Reguler).
3. GRAMASI / VOLUME harus sama persis (contoh: 85g != 129g, 250ml != 350ml, 68g != 168g, 1L == 1000ml, 2L == 2000ml).
4. SATUAN (UoM) harus sama persis:
   - Jika input menyebut DUS / CRT / KARTON / ISI 12 / ISI 24 / ISI 30 / ISI 40 / ISI 120 -> WAJIB cocok dengan kandidat Karton dengan isi yang sesuai.
   - Jika input menyebut PACK / BANDED / ISI 5 / ISI 6 / ISI 10 -> WAJIB cocok dengan kandidat Pack dengan isi yang sesuai.
   - Jika input menyebut BOX ISI 17 -> WAJIB cocok dengan kandidat Box (Isi 17).
   - Jika input TIDAK menyebut dus/karton/pack/box (satuan biasa atau botol/kaleng/pouch/sachet) -> cocok dengan kandidat Pcs (atau Box untuk teh celup).
5. JIKA TIDAK ADA kandidat yang memenuhi keempat syarat di atas (produk tidak ada di katalog, ukuran tidak ada, varian tidak ada, atau UoM tidak tersedia), WAJIB pilih "NO_MATCH". Jangan pernah memaksakan kecocokan!

Kembalikan HANYA JSON valid dengan skema:
{
  "matched_sku_id": "SKU-XXXX atau NO_MATCH",
  "status": "AUTO_MATCH atau NEED_REVIEW atau NO_MATCH",
  "confidence": 0.95,
  "attribute_check": {
    "brand_match": true,
    "variant_match": true,
    "size_match": true,
    "uom_match": true
  },
  "reasoning": "Penjelasan singkat dan jelas dalam Bahasa Indonesia (1-2 kalimat)."
}"""


STANDARD_UNIT_TOKENS = {"ml", "gr", "kg", "mg", "ltr", "lt", "pcs", "cc", "oz", "cm", "mm"}


def looks_heavily_abbreviated(text: str) -> bool:
    """Heuristic to detect distributor-style consonant abbreviations (e.g. 'TH BTL SSR')."""
    # Strip trailing unit letters directly attached to numbers (e.g. '350ml', '85gr', '1kg')
    cleaned = re.sub(r"\b\d+(?:\.\d+)?[A-Za-z]+\b", " ", text)
    tokens = [t for t in re.findall(r"[A-Za-z]+", cleaned) if t.lower() not in STANDARD_UNIT_TOKENS]
    if not tokens:
        return False
    vowel_free = [t for t in tokens if len(t) >= 2 and not re.search(r"[aeiouAEIOU]", t)]
    short_upper = [t for t in tokens if t.isupper() and 2 <= len(t) <= 4]
    return len(vowel_free) >= 1 or (len(short_upper) >= 3 and len(short_upper) / len(tokens) >= 0.6)


class AgenticSKUPipeline:
    """Hybrid Agentic RAG pipeline: HF Embedding Retrieval + Normalize-and-Retry + LLM Verifier."""

    def __init__(
        self,
        retriever: HFEmbeddingRetriever | None = None,
        llm_client: UnifiedLLMClient | None = None,
        retry_threshold: float = AGENT_RETRY_THRESHOLD,
        top_k: int = TOP_K_CANDIDATES,
    ) -> None:
        self.retriever = retriever or HFEmbeddingRetriever()
        self.llm = llm_client or UnifiedLLMClient()
        self.retry_threshold = retry_threshold
        self.top_k = top_k

    def _merge_candidates(
        self,
        initial: list[dict[str, Any]],
        retried: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        merged: dict[str, dict[str, Any]] = {}
        for cand in initial + retried:
            sid = cand["sku_id"]
            if sid not in merged or cand["score"] > merged[sid]["score"]:
                merged[sid] = cand
        return sorted(merged.values(), key=lambda x: x["score"], reverse=True)[: self.top_k]

    def _format_candidates_for_prompt(self, candidates: list[dict[str, Any]]) -> str:
        lines = []
        for i, c in enumerate(candidates, start=1):
            lines.append(
                f"{i}. [{c['sku_id']}] {c['full_name']} "
                f"(Brand: {c['brand']} | Varian: {c['variant']} | "
                f"Ukuran: {c['size']} | UoM: {c['uom']} | Skor Retrieval: {c['score']:.4f})"
            )
        return "\n".join(lines)

    def run_single(self, dirty_text: str) -> dict[str, Any]:
        start = time.perf_counter()
        raw_input = (dirty_text or "").strip()
        trace: list[dict[str, Any]] = []

        if not raw_input:
            return {
                "dirty_text": dirty_text,
                "matched_sku_id": NO_MATCH_SKU_ID,
                "matched_sku_name": NO_MATCH_SKU_ID,
                "status": STATUS_NO_MATCH,
                "confidence": 0.0,
                "reasoning": "Input teks kosong.",
                "attribute_check": {},
                "top_candidates": [],
                "agent_trace": trace,
                "retried": False,
                "normalized_query": "",
                "provider_used": "none",
                "latency_sec": round(time.perf_counter() - start, 4),
            }

        # Step 1: Initial Semantic Retrieval (Hugging Face Embedding)
        initial_candidates = self.retriever.retrieve_top_k(raw_input, k=self.top_k)
        top1_score = initial_candidates[0]["score"] if initial_candidates else 0.0
        trace.append(
            {
                "step": "Stage 1: HF Embedding Retrieval",
                "query": raw_input,
                "top1_sku": initial_candidates[0]["sku_id"] if initial_candidates else None,
                "top1_score": top1_score,
            }
        )

        # Step 2: Agentic Gate -> Normalize-and-Retry if score is low or heavily abbreviated
        retried = False
        normalized_query = ""
        final_candidates = initial_candidates

        should_retry = (top1_score < self.retry_threshold) or looks_heavily_abbreviated(raw_input)
        if should_retry:
            try:
                norm_res = self.llm.generate_json(
                    NORMALIZER_SYSTEM_PROMPT,
                    f"Teks SKU kotor: {raw_input}",
                    temperature=0.0,
                )
                normalized_query = str(norm_res.get("normalized_query", "")).strip()
                if normalized_query and normalized_query.lower() != raw_input.lower():
                    retried = True
                    retried_candidates = self.retriever.retrieve_top_k(normalized_query, k=self.top_k)
                    final_candidates = self._merge_candidates(initial_candidates, retried_candidates)
                    trace.append(
                        {
                            "step": "Agentic Loop: Query Normalization & Re-Retrieve",
                            "reason": (
                                f"Top-1 score ({top1_score:.4f}) < {self.retry_threshold} "
                                "atau terdeteksi singkatan distributor"
                            ),
                            "normalized_query": normalized_query,
                            "new_top1_sku": final_candidates[0]["sku_id"],
                            "new_top1_score": final_candidates[0]["score"],
                        }
                    )
            except Exception as exc:  # noqa: BLE001
                trace.append(
                    {
                        "step": "Agentic Loop: Skipped (Error)",
                        "error": str(exc),
                    }
                )

        # Step 3: Stage 2 -> LLM Attribute Verifier
        candidates_block = self._format_candidates_for_prompt(final_candidates)
        verifier_user_prompt = (
            f"Input SKU Kotor: {raw_input}\n"
            + (f"Hasil Normalisasi Agent: {normalized_query}\n" if normalized_query else "")
            + f"\nKandidat Master SKU (Top-{len(final_candidates)}):\n{candidates_block}\n\n"
            "Verifikasi dan tentukan kecocokan final dalam format JSON."
        )

        verdict = self.llm.generate_json(
            VERIFIER_SYSTEM_PROMPT,
            verifier_user_prompt,
            temperature=0.0,
        )

        # Post-validate against hallucinated SKU IDs
        valid_ids = {c["sku_id"] for c in final_candidates}
        matched_sku_id = str(verdict.get("matched_sku_id", NO_MATCH_SKU_ID)).strip()
        if matched_sku_id not in valid_ids:
            matched_sku_id = NO_MATCH_SKU_ID

        try:
            confidence = float(verdict.get("confidence", 0.0))
            confidence = max(0.0, min(1.0, round(confidence, 3)))
        except (TypeError, ValueError):
            confidence = 0.0

        raw_status = str(verdict.get("status", STATUS_NO_MATCH)).strip().upper()
        if matched_sku_id == NO_MATCH_SKU_ID or raw_status == STATUS_NO_MATCH:
            matched_sku_id = NO_MATCH_SKU_ID
            status = STATUS_NO_MATCH
            matched_sku_name = NO_MATCH_SKU_ID
        else:
            matched_sku_name = self.retriever.sku_lookup[matched_sku_id]["full_name"]
            if raw_status == STATUS_NEED_REVIEW or confidence < AUTO_MATCH_CONFIDENCE_THRESHOLD:
                status = STATUS_NEED_REVIEW
            else:
                status = STATUS_AUTO_MATCH

        reasoning = str(verdict.get("reasoning", "")).strip() or "Verifikasi selesai."
        attribute_check = verdict.get("attribute_check", {})
        if not isinstance(attribute_check, dict):
            attribute_check = {}

        trace.append(
            {
                "step": "Stage 2: Agentic LLM Verifier",
                "provider": self.llm.last_provider_used,
                "decision": matched_sku_id,
                "status": status,
                "confidence": confidence,
            }
        )

        return {
            "dirty_text": dirty_text,
            "matched_sku_id": matched_sku_id,
            "matched_sku_name": matched_sku_name,
            "status": status,
            "confidence": confidence,
            "reasoning": reasoning,
            "attribute_check": attribute_check,
            "top_candidates": final_candidates,
            "agent_trace": trace,
            "retried": retried,
            "normalized_query": normalized_query,
            "provider_used": self.llm.last_provider_used,
            "latency_sec": round(time.perf_counter() - start, 4),
        }

    def run_batch(
        self,
        df: pd.DataFrame,
        text_column: str,
        progress_callback: Callable[[int, int], None] | None = None,
    ) -> pd.DataFrame:
        """Run SKU standardization across a batch DataFrame."""
        results = []
        total = len(df)
        for i, text in enumerate(df[text_column].astype(str).tolist(), start=1):
            res = self.run_single(text)
            results.append(
                {
                    "matched_sku_id": res["matched_sku_id"],
                    "matched_sku_name": res["matched_sku_name"],
                    "mapping_status": res["status"],
                    "confidence": res["confidence"],
                    "agent_retried": res["retried"],
                    "reasoning": res["reasoning"],
                }
            )
            if progress_callback:
                progress_callback(i, total)

        out_df = df.reset_index(drop=True).copy()
        res_df = pd.DataFrame(results)
        return pd.concat([out_df, res_df], axis=1)
