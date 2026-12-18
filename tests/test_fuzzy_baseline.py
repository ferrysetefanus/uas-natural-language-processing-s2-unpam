"""Unit tests for Baseline 1 — Fuzzy String Matching (RapidFuzz)."""

from __future__ import annotations

import time
import pandas as pd

from src.config import EVAL_DIRTY_SKU_PATH, NO_MATCH_SKU_ID, STATUS_AUTO_MATCH, STATUS_NO_MATCH
from src.fuzzy_baseline import FuzzySKUMatcher


def test_exact_match_and_schema() -> None:
    matcher = FuzzySKUMatcher()
    res = matcher.match_fuzzy("Indomie Mi Goreng Original 85g Pcs")
    assert res["matched_sku_id"] == "SKU-0001"
    assert res["status"] == STATUS_AUTO_MATCH
    assert 0.0 <= res["score"] <= 100.0
    assert len(res["top_candidates"]) == 5
    assert res["latency_sec"] >= 0.0


def test_empty_and_no_match_threshold() -> None:
    matcher = FuzzySKUMatcher()
    empty_res = matcher.match_fuzzy("   ")
    assert empty_res["matched_sku_id"] == NO_MATCH_SKU_ID
    assert empty_res["status"] == STATUS_NO_MATCH

    no_match_res = matcher.match_fuzzy("XYZ Produk Tidak Dikenal 999kg", threshold=90.0)
    assert no_match_res["matched_sku_id"] == NO_MATCH_SKU_ID
    assert no_match_res["status"] == STATUS_NO_MATCH


def test_batch_eval_speed() -> None:
    matcher = FuzzySKUMatcher()
    eval_df = pd.read_csv(EVAL_DIRTY_SKU_PATH)
    start = time.perf_counter()
    preds = [matcher.match_fuzzy(str(t))["matched_sku_id"] for t in eval_df["dirty_sku_name"]]
    elapsed = time.perf_counter() - start

    acc = (pd.Series(preds) == eval_df["ground_truth_sku_id"]).mean()
    assert elapsed < 5.0, f"Batch fuzzy took too long: {elapsed:.2f}s"
    print(f"Batch 100 cases completed in {elapsed:.3f}s | Baseline 1 Fuzzy Accuracy: {acc:.2%}")


if __name__ == "__main__":
    test_exact_match_and_schema()
    test_empty_and_no_match_threshold()
    test_batch_eval_speed()
    print("All Issue #3 unit tests passed!")
