"""Baseline 1: Classical Fuzzy String Matching using RapidFuzz."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import pandas as pd
from rapidfuzz import fuzz, process

from src.config import (
    FUZZY_NO_MATCH_THRESHOLD,
    MASTER_SKU_PATH,
    NO_MATCH_SKU_ID,
    STATUS_AUTO_MATCH,
    STATUS_NO_MATCH,
    TOP_K_CANDIDATES,
)


class FuzzySKUMatcher:
    """RapidFuzz baseline for SKU standardization."""

    def __init__(self, master_path: Path = MASTER_SKU_PATH) -> None:
        self.master_df = pd.read_csv(master_path)
        self.choices = self.master_df["full_name"].tolist()
        self.sku_records = self.master_df.to_dict(orient="records")

    def match_fuzzy(
        self,
        dirty_text: str,
        top_k: int = TOP_K_CANDIDATES,
        threshold: float = FUZZY_NO_MATCH_THRESHOLD,
    ) -> dict[str, Any]:
        start = time.perf_counter()
        query = (dirty_text or "").strip()
        if not query:
            return {
                "dirty_text": dirty_text,
                "matched_sku_id": NO_MATCH_SKU_ID,
                "matched_sku_name": NO_MATCH_SKU_ID,
                "score": 0.0,
                "status": STATUS_NO_MATCH,
                "top_candidates": [],
                "latency_sec": round(time.perf_counter() - start, 4),
            }

        results = process.extract(
            query,
            self.choices,
            scorer=fuzz.token_set_ratio,
            limit=top_k,
        )

        top_candidates: list[dict[str, Any]] = []
        for _, score, idx in results:
            rec = self.sku_records[idx]
            top_candidates.append(
                {
                    "sku_id": rec["sku_id"],
                    "full_name": rec["full_name"],
                    "brand": rec["brand"],
                    "variant": rec["variant"],
                    "size": rec["size"],
                    "uom": rec["uom"],
                    "score": round(float(score), 2),
                }
            )

        best = top_candidates[0]
        if best["score"] >= threshold:
            matched_id = best["sku_id"]
            matched_name = best["full_name"]
            status = STATUS_AUTO_MATCH
        else:
            matched_id = NO_MATCH_SKU_ID
            matched_name = NO_MATCH_SKU_ID
            status = STATUS_NO_MATCH

        return {
            "dirty_text": dirty_text,
            "matched_sku_id": matched_id,
            "matched_sku_name": matched_name,
            "score": best["score"],
            "status": status,
            "top_candidates": top_candidates,
            "latency_sec": round(time.perf_counter() - start, 4),
        }
