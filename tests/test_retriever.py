"""Unit tests for Stage 1 — Hugging Face Embedding Retriever."""

from __future__ import annotations

import pandas as pd

from src.config import EVAL_DIRTY_SKU_PATH, NO_MATCH_SKU_ID, STATUS_NO_MATCH
from src.retriever import HFEmbeddingRetriever


def test_retriever_top_k_and_cache() -> None:
    retriever = HFEmbeddingRetriever()
    cache_file = retriever._cache_path()
    assert cache_file.exists(), f"Expected embedding cache file at {cache_file}"

    # Verify cache reload works
    retriever_cached = HFEmbeddingRetriever()
    assert retriever_cached.master_embeddings.shape == retriever.master_embeddings.shape

    cands = retriever.retrieve_top_k("250ml Chocolate UHT Milk Ultra", k=5)
    assert len(cands) == 5
    scores = [c["score"] for c in cands]
    assert scores == sorted(scores, reverse=True), "Candidates must be sorted by descending score"
    required_keys = {"sku_id", "full_name", "brand", "variant", "size", "uom", "score"}
    assert required_keys.issubset(cands[0].keys())


def test_embedding_only_baseline_and_recall5() -> None:
    retriever = HFEmbeddingRetriever()

    empty_res = retriever.match_embedding_only("")
    assert empty_res["matched_sku_id"] == NO_MATCH_SKU_ID
    assert empty_res["status"] == STATUS_NO_MATCH

    no_match_res = retriever.match_embedding_only("Produk Asing Tidak Ada 9999kg", threshold=0.99)
    assert no_match_res["matched_sku_id"] == NO_MATCH_SKU_ID
    assert no_match_res["status"] == STATUS_NO_MATCH

    eval_df = pd.read_csv(EVAL_DIRTY_SKU_PATH)
    preds = []
    in_top5_hits = []
    for _, row in eval_df.iterrows():
        res = retriever.match_embedding_only(str(row["dirty_sku_name"]))
        preds.append(res["matched_sku_id"])
        gt = str(row["ground_truth_sku_id"])
        if gt != NO_MATCH_SKU_ID:
            top5_ids = [c["sku_id"] for c in res["top_candidates"]]
            in_top5_hits.append(gt in top5_ids)

    acc = (pd.Series(preds) == eval_df["ground_truth_sku_id"]).mean()
    recall5 = sum(in_top5_hits) / len(in_top5_hits)
    print(f"Baseline 2 (HF Embedding Only) Exact Match Accuracy: {acc:.2%}")
    print(f"Stage 1 Retrieval Recall@5 (in-catalog): {recall5:.2%}")


if __name__ == "__main__":
    test_retriever_top_k_and_cache()
    test_embedding_only_baseline_and_recall5()
    print("All Issue #4 unit tests passed!")
