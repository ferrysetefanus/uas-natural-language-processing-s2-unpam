"""Quantitative benchmark evaluator for Fuzzy vs HF Embedding vs Hybrid Agentic RAG."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from src.agent_pipeline import AgenticSKUPipeline
from src.config import (
    BENCHMARK_PREDICTIONS_PATH,
    BENCHMARK_RESULTS_PATH,
    EVAL_DIRTY_SKU_PATH,
    NO_MATCH_SKU_ID,
)
from src.fuzzy_baseline import FuzzySKUMatcher
from src.llm_client import UnifiedLLMClient
from src.retriever import HFEmbeddingRetriever


def compute_metrics(
    df: pd.DataFrame,
    pred_col: str,
    latency_col: str,
    recall5_col: str | None = None,
) -> dict[str, Any]:
    y_true = df["ground_truth_sku_id"].tolist()
    y_pred = df[pred_col].tolist()

    overall_acc = float(accuracy_score(y_true, y_pred))
    macro_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))

    # Out-of-catalog rejection accuracy (True Negative Rate on NO_MATCH cases)
    ooc_df = df[df["category"] == "out_of_catalog"]
    ooc_rejection_acc = (
        float((ooc_df[pred_col] == NO_MATCH_SKU_ID).mean()) if len(ooc_df) > 0 else 0.0
    )

    # Accuracy breakdown per category
    per_category: dict[str, float] = {}
    for cat, group in df.groupby("category"):
        per_category[str(cat)] = round(
            float((group["ground_truth_sku_id"] == group[pred_col]).mean()), 4
        )

    metrics: dict[str, Any] = {
        "exact_match_accuracy": round(overall_acc, 4),
        "macro_f1": round(macro_f1, 4),
        "out_of_catalog_rejection_acc": round(ooc_rejection_acc, 4),
        "avg_latency_sec": round(float(df[latency_col].mean()), 4),
        "per_category_accuracy": per_category,
    }
    if recall5_col and recall5_col in df.columns:
        in_cat = df[df["ground_truth_sku_id"] != NO_MATCH_SKU_ID]
        metrics["retrieval_recall_at_5"] = round(float(in_cat[recall5_col].mean()), 4)
    return metrics


def run_benchmark(
    eval_path: Path = EVAL_DIRTY_SKU_PATH,
    run_agentic: bool = True,
    limit: int | None = None,
    delay_sec: float = 3.0,
) -> dict[str, Any]:
    eval_df = pd.read_csv(eval_path)
    if limit is not None:
        eval_df = eval_df.head(limit).copy()

    fuzzy = FuzzySKUMatcher()
    retriever = HFEmbeddingRetriever()
    llm = UnifiedLLMClient()
    agent = AgenticSKUPipeline(retriever=retriever, llm_client=llm) if run_agentic else None

    records: list[dict[str, Any]] = []
    done_ids: set[str] = set()
    if run_agentic and BENCHMARK_PREDICTIONS_PATH.exists():
        prev_df = pd.read_csv(BENCHMARK_PREDICTIONS_PATH)
        if "agent_pred" in prev_df.columns and len(prev_df) < len(eval_df):
            records = prev_df.to_dict(orient="records")
            done_ids = {str(r["case_id"]) for r in records}
            print(f"Resuming benchmark from checkpoint: {len(done_ids)}/{len(eval_df)} done", flush=True)

    total = len(eval_df)

    for idx, row in eval_df.iterrows():
        if str(row["case_id"]) in done_ids:
            continue
        text = str(row["dirty_sku_name"])
        gt = str(row["ground_truth_sku_id"])

        f_res = fuzzy.match_fuzzy(text)
        e_res = retriever.match_embedding_only(text)

        f_top5 = [c["sku_id"] for c in f_res["top_candidates"]]
        e_top5 = [c["sku_id"] for c in e_res["top_candidates"]]

        rec: dict[str, Any] = {
            "case_id": row["case_id"],
            "dirty_sku_name": text,
            "ground_truth_sku_id": gt,
            "category": row["category"],
            "notes": row["notes"],
            "fuzzy_pred": f_res["matched_sku_id"],
            "fuzzy_score": f_res["score"],
            "fuzzy_latency": f_res["latency_sec"],
            "fuzzy_in_top5": gt in f_top5,
            "emb_pred": e_res["matched_sku_id"],
            "emb_score": e_res["score"],
            "emb_latency": e_res["latency_sec"],
            "emb_in_top5": gt in e_top5,
        }

        if agent is not None:
            a_res = agent.run_single(text)
            a_top5 = [c["sku_id"] for c in a_res["top_candidates"]]
            rec.update(
                {
                    "agent_pred": a_res["matched_sku_id"],
                    "agent_status": a_res["status"],
                    "agent_confidence": a_res["confidence"],
                    "agent_retried": a_res["retried"],
                    "agent_reasoning": a_res["reasoning"],
                    "agent_latency": a_res["latency_sec"],
                    "agent_in_top5": gt in a_top5,
                }
            )
            if delay_sec > 0:
                time.sleep(delay_sec)

        records.append(rec)
        if (len(records) % 5 == 0) or (len(records) == total):
            pd.DataFrame(records).to_csv(BENCHMARK_PREDICTIONS_PATH, index=False, encoding="utf-8")
            print(f"Evaluated {len(records)}/{total} cases...", flush=True)

    pred_df = pd.DataFrame(records)
    pred_df.to_csv(BENCHMARK_PREDICTIONS_PATH, index=False, encoding="utf-8")

    summary: dict[str, Any] = {
        "num_cases": len(pred_df),
        "categories": sorted(pred_df["category"].unique().tolist()),
        "models": {
            "Fuzzy Matching (RapidFuzz)": compute_metrics(
                pred_df, "fuzzy_pred", "fuzzy_latency", "fuzzy_in_top5"
            ),
            "HF Embedding Only (E5-small)": compute_metrics(
                pred_df, "emb_pred", "emb_latency", "emb_in_top5"
            ),
        },
    }

    if agent is not None:
        summary["models"]["Hybrid Agentic RAG (Proposed)"] = compute_metrics(
            pred_df, "agent_pred", "agent_latency", "agent_in_top5"
        )
        summary["agentic_retry_rate"] = round(float(pred_df["agent_retried"].mean()), 4)
        summary["llm_provider_used"] = llm.last_provider_used

    BENCHMARK_RESULTS_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved benchmark summary to {BENCHMARK_RESULTS_PATH}")
    print(f"Saved detailed predictions to {BENCHMARK_PREDICTIONS_PATH}")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run SKU Standardization Benchmark")
    parser.add_argument("--skip-llm", action="store_true", help="Run only Fuzzy + HF Embedding")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on number of cases")
    args = parser.parse_args()

    summary = run_benchmark(run_agentic=not args.skip_llm, limit=args.limit)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
