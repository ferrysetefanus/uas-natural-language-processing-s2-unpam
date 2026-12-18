"""Gradio Web Application (3 Tabs) for Agentic RAG SKU Standardization.

Ready for local demo (5-10 min UAS video) and deployment on Hugging Face Spaces.
Compatible with Gradio 6.x (and 5.x).
"""

from __future__ import annotations

import inspect
import json
import tempfile
from pathlib import Path
from typing import Any

import gradio as gr
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.agent_pipeline import AgenticSKUPipeline
from src.config import (
    BENCHMARK_RESULTS_PATH,
    HF_EMBEDDING_MODEL,
    SAMPLE_BATCH_PATH,
)
from src.fuzzy_baseline import FuzzySKUMatcher
from src.llm_client import LLMClientError, UnifiedLLMClient
from src.retriever import HFEmbeddingRetriever

# Initialize lightweight components once at startup
RETRIEVER = HFEmbeddingRetriever()
FUZZY = FuzzySKUMatcher()
LLM_CLIENT = UnifiedLLMClient()
AGENT_PIPELINE = AgenticSKUPipeline(retriever=RETRIEVER, llm_client=LLM_CLIENT)

SINGLE_EXAMPLES = [
    ["INDMIE GRG ORI 85GR"],
    ["FF SKM PTH KLG 370G"],
    ["250ml Chocolate UHT Milk Ultra"],
    ["INDOMIE GORENG ORI 85G 1 DUS ISI 40"],
    ["Chitato Sapi Panggang 168g"],
    ["Samyang Buldak Carbonara 130g"],
    ["Teh Botol Sosro Tawar 1.5L"],
]


def _status_badge(status: str) -> str:
    badges = {
        "AUTO_MATCH": "🟢 **AUTO_MATCH** (Siap masuk Data Warehouse)",
        "NEED_REVIEW": "🟡 **NEED_REVIEW** (Perlu verifikasi Data Steward)",
        "NO_MATCH": "🔴 **NO_MATCH** (Out-of-Catalog / Tidak ada di Master SKU)",
    }
    return badges.get(status, status)


def run_single_demo(dirty_text: str, mode: str) -> tuple[str, pd.DataFrame, str]:
    """Run single SKU matching and return summary markdown, candidates table, and agent trace."""
    text = (dirty_text or "").strip()
    if not text:
        return "⚠️ Masukkan nama produk/SKU kotor terlebih dahulu.", pd.DataFrame(), "{}"

    if mode == "Baseline 1: Fuzzy Matching (RapidFuzz)":
        res = FUZZY.match_fuzzy(text)
        summary = (
            f"### Hasil Mapping (Fuzzy Matching)\n"
            f"- **Status:** {_status_badge(res['status'])}\n"
            f"- **Matched SKU ID:** `{res['matched_sku_id']}`\n"
            f"- **Master SKU:** {res['matched_sku_name']}\n"
            f"- **Fuzzy Score:** `{res['score']}` / 100\n"
            f"- **Latency:** `{res['latency_sec']} detik`"
        )
        cand_df = pd.DataFrame(res["top_candidates"])
        trace_str = json.dumps(
            {"mode": mode, "note": "Classical string matching (no LLM/embedding)"},
            indent=2,
            ensure_ascii=False,
        )
        return summary, cand_df, trace_str

    if mode == "Baseline 2: HF Embedding Only":
        res = RETRIEVER.match_embedding_only(text)
        summary = (
            f"### Hasil Mapping (Hugging Face Embedding Only)\n"
            f"- **Model:** `{HF_EMBEDDING_MODEL}`\n"
            f"- **Status:** {_status_badge(res['status'])}\n"
            f"- **Matched SKU ID:** `{res['matched_sku_id']}`\n"
            f"- **Master SKU:** {res['matched_sku_name']}\n"
            f"- **Cosine Similarity:** `{res['score']}`\n"
            f"- **Latency:** `{res['latency_sec']} detik`"
        )
        cand_df = pd.DataFrame(res["top_candidates"])
        trace_str = json.dumps(
            {"mode": mode, "model": HF_EMBEDDING_MODEL},
            indent=2,
            ensure_ascii=False,
        )
        return summary, cand_df, trace_str

    # Proposed Method: Hybrid Agentic RAG
    try:
        res = AGENT_PIPELINE.run_single(text)
    except LLMClientError as exc:
        return (
            f"### ⚠️ Konfigurasi LLM Diperlukan\n{exc}\n\n"
            "Tip: Anda tetap bisa mencoba **Baseline 1 (Fuzzy)** atau **Baseline 2 (HF Embedding Only)** "
            "pada pilihan mode di atas, atau isi `HF_TOKEN` / `GROQ_API_KEY` / `GEMINI_API_KEY` di `.env` / Repository Secrets.",
            pd.DataFrame(RETRIEVER.retrieve_top_k(text)),
            json.dumps({"error": str(exc)}, indent=2, ensure_ascii=False),
        )

    retry_note = (
        f"Ya (`{res['normalized_query']}`)"
        if res["retried"]
        else "Tidak diperlukan (Skor awal tinggi)"
    )
    summary = (
        f"### Hasil Mapping (Hybrid Agentic RAG)\n"
        f"- **Status:** {_status_badge(res['status'])}\n"
        f"- **Matched SKU ID:** `{res['matched_sku_id']}`\n"
        f"- **Master SKU:** {res['matched_sku_name']}\n"
        f"- **Confidence:** `{res['confidence']}`\n"
        f"- **Agentic Normalize-and-Retry:** {retry_note}\n"
        f"- **Reasoning Agent:** {res['reasoning']}\n"
        f"- **LLM Provider:** `{res['provider_used']}` | **Latency:** `{res['latency_sec']} detik`"
    )
    cand_df = pd.DataFrame(res["top_candidates"])
    trace_payload = {
        "attribute_check": res["attribute_check"],
        "agent_trace": res["agent_trace"],
    }
    return summary, cand_df, json.dumps(trace_payload, indent=2, ensure_ascii=False)


def _read_uploaded_table(file_obj: Any) -> pd.DataFrame:
    path = Path(file_obj.name if hasattr(file_obj, "name") else str(file_obj))
    if path.suffix.lower() in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    return pd.read_csv(path)


def run_batch_demo(
    file_obj: Any,
    text_col: str,
    use_agentic: bool,
    progress: gr.Progress = gr.Progress(),
) -> tuple[str, pd.DataFrame, str | None]:
    if file_obj is None:
        return (
            "⚠️ Upload file CSV/Excel terlebih dahulu atau klik tombol **Load Sample Distributor CSV**.",
            pd.DataFrame(),
            None,
        )

    df = _read_uploaded_table(file_obj)
    if text_col not in df.columns:
        return (
            f"⚠️ Kolom `{text_col}` tidak ditemukan. Kolom tersedia: `{list(df.columns)}`",
            df.head(5),
            None,
        )

    total = len(df)
    if use_agentic:
        try:
            def _cb(i: int, n: int) -> None:
                progress(i / max(n, 1), desc=f"Agentic Mapping {i}/{n}...")

            out_df = AGENT_PIPELINE.run_batch(df, text_col, progress_callback=_cb)
        except LLMClientError as exc:
            return f"⚠️ {exc}", df.head(10), None
    else:
        rows = []
        for i, text in enumerate(df[text_col].astype(str).tolist(), start=1):
            r = RETRIEVER.match_embedding_only(text)
            rows.append(
                {
                    "matched_sku_id": r["matched_sku_id"],
                    "matched_sku_name": r["matched_sku_name"],
                    "mapping_status": r["status"],
                    "confidence": r["score"],
                    "agent_retried": False,
                    "reasoning": "HF Embedding Only (Cosine Similarity)",
                }
            )
            progress(i / max(total, 1), desc=f"Embedding Retrieval {i}/{total}...")
        out_df = pd.concat([df.reset_index(drop=True), pd.DataFrame(rows)], axis=1)

    counts = out_df["mapping_status"].value_counts().to_dict()
    auto_n = counts.get("AUTO_MATCH", 0)
    rev_n = counts.get("NEED_REVIEW", 0)
    no_n = counts.get("NO_MATCH", 0)

    kpi_md = (
        f"### Ringkasan Batch Commercial Pipeline ({total} Baris)\n"
        f"- 🟢 **AUTO_MATCH:** {auto_n} ({auto_n / total:.1%})\n"
        f"- 🟡 **NEED_REVIEW:** {rev_n} ({rev_n / total:.1%})\n"
        f"- 🔴 **NO_MATCH (Out-of-Catalog):** {no_n} ({no_n / total:.1%})"
    )

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix="_standardized_sku.csv")
    tmp.close()
    out_df.to_csv(tmp.name, index=False, encoding="utf-8")
    return kpi_md, out_df, tmp.name


def load_sample_batch_file() -> str:
    return str(SAMPLE_BATCH_PATH)


def build_benchmark_view() -> tuple[str, pd.DataFrame, Any]:
    if not BENCHMARK_RESULTS_PATH.exists():
        msg = (
            "### ℹ️ Hasil Benchmark Belum Tersedia\n"
            "Jalankan `python -m src.evaluator` atau `notebooks/benchmark_evaluation.ipynb` "
            "untuk menghasilkan `data/benchmark_results.json`."
        )
        return msg, pd.DataFrame(), None

    data = json.loads(BENCHMARK_RESULTS_PATH.read_text(encoding="utf-8"))
    models_data = data.get("models", {})

    rows = []
    for model_name, m in models_data.items():
        rows.append(
            {
                "Metode": model_name,
                "Exact Match Accuracy": f"{m['exact_match_accuracy']:.2%}",
                "Macro F1-Score": f"{m['macro_f1']:.2%}",
                "Recall@5": f"{m.get('retrieval_recall_at_5', 0.0):.2%}",
                "Out-of-Catalog Rejection": f"{m['out_of_catalog_rejection_acc']:.2%}",
                "Avg Latency (s)": m["avg_latency_sec"],
            }
        )
    summary_df = pd.DataFrame(rows)

    # Plot per-category accuracy comparison with clean top legend
    plt.close("all")
    categories = data.get("categories", [])
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    x = range(len(categories))
    n_models = max(len(models_data), 1)
    width = 0.8 / n_models

    for idx, (model_name, m) in enumerate(models_data.items()):
        vals = [m["per_category_accuracy"].get(c, 0.0) * 100 for c in categories]
        offsets = [pos + (idx - (n_models - 1) / 2) * width for pos in x]
        bars = ax.bar(offsets, vals, width=width, label=model_name)
        for b, v in zip(bars, vals):
            ax.text(
                b.get_x() + b.get_width() / 2,
                v + 1.5,
                f"{v:.0f}%",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

    ax.set_xticks(list(x))
    ax.set_xticklabels([c.replace("_", "\n") for c in categories], fontsize=9)
    ax.set_ylabel("Accuracy (%)")
    ax.set_ylim(0, 118)
    ax.set_title("Perbandingan Akurasi per Kategori Tantangan SKU (Evaluation Set)", pad=28)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=True, fontsize=8.5)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()

    info_md = (
        f"### Hasil Evaluasi Kuantitatif ({data.get('num_cases', 0)} Kasus Uji Berlabel)\n"
        f"- **Model Retrieval:** `{HF_EMBEDDING_MODEL}`\n"
        f"- **LLM Provider:** `{data.get('llm_provider_used', 'N/A')}`\n"
        f"- **Agentic Normalize-and-Retry Rate:** `{data.get('agentic_retry_rate', 0.0):.1%}`"
    )
    return info_md, summary_df, fig


def create_app() -> gr.Blocks:
    providers = LLM_CLIENT.available_providers()
    provider_banner = (
        ", ".join(providers)
        if providers
        else "Belum ada API key aktif (Mode Fuzzy & HF Embedding tetap berjalan penuh)"
    )

    blocks_kwargs: dict[str, Any] = {"title": "Agentic RAG SKU Standardizer"}
    if "theme" in inspect.signature(gr.Blocks.__init__).parameters:
        blocks_kwargs["theme"] = gr.themes.Soft()

    with gr.Blocks(**blocks_kwargs) as demo:
        gr.Markdown(
            "# 📦 Agentic RAG — Commercial SKU Standardization\n"
            "Standardisasi otomatis nama produk/SKU kotor dari laporan distributor & tim sales ke **Master SKU internal** "
            "menggunakan **Hugging Face Embedding (`Sentence Similarity`) + Agentic LLM Verifier (`Text Generation`)**.\n\n"
            f"**Master SKU Terindeks:** `{len(RETRIEVER.sku_records)} SKU` | "
            f"**Embedding Model:** `{HF_EMBEDDING_MODEL}` | **LLM Aktif:** `{provider_banner}`"
        )

        with gr.Tabs():
            # TAB 1: Single SKU Matcher & Agent Trace
            with gr.Tab("1️⃣ Single SKU Matcher & Agent Trace"):
                with gr.Row():
                    with gr.Column(scale=2):
                        dirty_input = gr.Textbox(
                            label="Input Nama Produk / SKU Kotor",
                            placeholder="Contoh: INDMIE GRG ORI 85GR atau AQUA 600ML 1 CRT ISI 24",
                        )
                        mode_radio = gr.Radio(
                            choices=[
                                "Proposed: Hybrid Agentic RAG",
                                "Baseline 2: HF Embedding Only",
                                "Baseline 1: Fuzzy Matching (RapidFuzz)",
                            ],
                            value="Proposed: Hybrid Agentic RAG",
                            label="Pilih Metode NLP",
                        )
                        run_btn = gr.Button("🔍 Jalankan Standardisasi SKU", variant="primary")
                        gr.Examples(
                            examples=SINGLE_EXAMPLES,
                            inputs=[dirty_input],
                            label="Contoh Kasus Uji Cepat (Singkatan, Hard Negative, UoM, Out-of-Catalog)",
                        )
                    with gr.Column(scale=3):
                        result_md = gr.Markdown(label="Keputusan Final")
                        candidates_tbl = gr.Dataframe(
                            label="Top-5 Kandidat Master SKU (Hasil Stage 1 Retrieval)",
                            interactive=False,
                        )
                        trace_code = gr.Code(
                            label="Agentic Execution Trace & Attribute Check (JSON)",
                            language="json",
                        )

                run_btn.click(
                    fn=run_single_demo,
                    inputs=[dirty_input, mode_radio],
                    outputs=[result_md, candidates_tbl, trace_code],
                )

            # TAB 2: Batch Commercial Data Pipeline
            with gr.Tab("2️⃣ Batch Commercial Data Pipeline (CSV/Excel)"):
                gr.Markdown(
                    "Simulasi alur **Data Engineering ETL**: unggah laporan penjualan kotor dari distributor/sales, "
                    "lalu sistem otomatis memetakan seluruh baris ke Master SKU dan menghasilkan file siap masuk Data Warehouse."
                )
                with gr.Row():
                    file_input = gr.File(
                        label="Upload CSV / Excel Data Kotor",
                        file_types=[".csv", ".xlsx", ".xls"],
                    )
                    with gr.Column():
                        load_sample_btn = gr.Button("📄 Load Sample Distributor CSV (25 Baris)")
                        text_col_input = gr.Textbox(
                            label="Nama Kolom Teks SKU Kotor",
                            value="raw_sku_name",
                        )
                        use_agentic_chk = gr.Checkbox(
                            label="Gunakan Hybrid Agentic RAG (Uncheck untuk mode cepat HF Embedding Only)",
                            value=True,
                        )
                        batch_btn = gr.Button("🚀 Proses Batch Mapping", variant="primary")

                batch_kpi_md = gr.Markdown()
                batch_out_tbl = gr.Dataframe(label="Hasil Standardisasi Batch", interactive=False)
                batch_dl_file = gr.File(label="Download Hasil CSV Terstandar")

                load_sample_btn.click(fn=load_sample_batch_file, outputs=[file_input])
                batch_btn.click(
                    fn=run_batch_demo,
                    inputs=[file_input, text_col_input, use_agentic_chk],
                    outputs=[batch_kpi_md, batch_out_tbl, batch_dl_file],
                )

            # TAB 3: Benchmark & Evaluation Dashboard
            with gr.Tab("3️⃣ Benchmark & Evaluasi S2"):
                refresh_btn = gr.Button("🔄 Muat / Segarkan Hasil Benchmark")
                bench_md = gr.Markdown()
                bench_tbl = gr.Dataframe(label="Ringkasan Metrik Evaluasi", interactive=False)
                bench_plot = gr.Plot(label="Grafik Perbandingan Akurasi per Kategori")

                refresh_btn.click(
                    fn=build_benchmark_view,
                    outputs=[bench_md, bench_tbl, bench_plot],
                )
                demo.load(
                    fn=build_benchmark_view,
                    outputs=[bench_md, bench_tbl, bench_plot],
                )

    return demo


demo = create_app()

if __name__ == "__main__":
    launch_kwargs: dict[str, Any] = {}
    if "theme" in inspect.signature(demo.launch).parameters:
        launch_kwargs["theme"] = gr.themes.Soft()
    demo.launch(**launch_kwargs)
