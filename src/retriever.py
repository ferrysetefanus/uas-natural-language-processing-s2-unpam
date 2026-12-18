"""Stage 1: Semantic Retrieval using Hugging Face Pretrained Embedding Model."""

from __future__ import annotations

import hashlib
import re
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from src.config import (
    CACHE_DIR,
    EMBEDDING_NO_MATCH_THRESHOLD,
    HF_EMBEDDING_MODEL,
    MASTER_SKU_PATH,
    NO_MATCH_SKU_ID,
    STATUS_AUTO_MATCH,
    STATUS_NO_MATCH,
    TOP_K_CANDIDATES,
)


class HFEmbeddingRetriever:
    """Dense semantic retriever powered by Hugging Face Sentence Transformers."""

    def __init__(
        self,
        master_path: Path = MASTER_SKU_PATH,
        model_name: str = HF_EMBEDDING_MODEL,
        cache_dir: Path = CACHE_DIR,
    ) -> None:
        self.master_path = Path(master_path)
        self.model_name = model_name
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.master_df = pd.read_csv(self.master_path)
        self.sku_records = self.master_df.to_dict(orient="records")
        self.sku_lookup = {r["sku_id"]: r for r in self.sku_records}
        self._is_e5 = "e5" in self.model_name.lower()

        self.model = SentenceTransformer(self.model_name)
        self.master_embeddings = self._load_or_build_embeddings()

    def _format_passage(self, row: dict[str, Any]) -> str:
        text = (
            f"{row['full_name']} | Brand: {row['brand']} | "
            f"Produk: {row['product_name']} | Varian: {row['variant']} | "
            f"Ukuran: {row['size']} | Satuan: {row['uom']}"
        )
        return f"passage: {text}" if self._is_e5 else text

    def _format_query(self, dirty_text: str) -> str:
        cleaned = dirty_text.strip()
        return f"query: {cleaned}" if self._is_e5 else cleaned

    def _cache_path(self) -> Path:
        content_hash = hashlib.md5(self.master_path.read_bytes()).hexdigest()[:10]
        model_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", self.model_name)
        return self.cache_dir / f"emb_{model_slug}_{content_hash}.npy"

    def _load_or_build_embeddings(self) -> np.ndarray:
        cache_file = self._cache_path()
        if cache_file.exists():
            arr = np.load(cache_file)
            if arr.shape[0] == len(self.sku_records):
                return arr

        passages = [self._format_passage(r) for r in self.sku_records]
        embeddings = self.model.encode(
            passages,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        arr = np.asarray(embeddings, dtype=np.float32)
        np.save(cache_file, arr)
        return arr

    def retrieve_top_k(
        self,
        dirty_text: str,
        k: int = TOP_K_CANDIDATES,
    ) -> list[dict[str, Any]]:
        query = (dirty_text or "").strip()
        if not query:
            return []

        q_emb = self.model.encode(
            [self._format_query(query)],
            normalize_embeddings=True,
            show_progress_bar=False,
        )[0]
        scores = np.dot(self.master_embeddings, q_emb)
        top_indices = np.argsort(scores)[::-1][:k]

        candidates: list[dict[str, Any]] = []
        for idx in top_indices:
            rec = self.sku_records[int(idx)]
            candidates.append(
                {
                    "sku_id": rec["sku_id"],
                    "full_name": rec["full_name"],
                    "brand": rec["brand"],
                    "product_name": rec["product_name"],
                    "variant": rec["variant"],
                    "size": rec["size"],
                    "uom": rec["uom"],
                    "score": round(float(scores[int(idx)]), 4),
                }
            )
        return candidates

    def match_embedding_only(
        self,
        dirty_text: str,
        top_k: int = TOP_K_CANDIDATES,
        threshold: float = EMBEDDING_NO_MATCH_THRESHOLD,
    ) -> dict[str, Any]:
        """Baseline 2: Pure Hugging Face Embedding Top-1 decision."""
        start = time.perf_counter()
        candidates = self.retrieve_top_k(dirty_text, k=top_k)
        if not candidates:
            return {
                "dirty_text": dirty_text,
                "matched_sku_id": NO_MATCH_SKU_ID,
                "matched_sku_name": NO_MATCH_SKU_ID,
                "score": 0.0,
                "status": STATUS_NO_MATCH,
                "top_candidates": [],
                "latency_sec": round(time.perf_counter() - start, 4),
            }

        best = candidates[0]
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
            "top_candidates": candidates,
            "latency_sec": round(time.perf_counter() - start, 4),
        }
