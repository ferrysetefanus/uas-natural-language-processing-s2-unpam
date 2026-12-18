---
title: Agentic RAG SKU Standardizer
emoji: 📦
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 4.44.1
app_file: app.py
pinned: false
---

# Agentic RAG untuk Standardisasi & Mapping SKU Komersil

Proyek UAS **Natural Language Processing (Magister Teknik Informatika)** yang mengangkat permasalahan nyata Data Engineering di tim komersil FMCG/F&B: **menstandarkan nama produk/SKU kotor** dari laporan distributor, *modern trade*, *marketplace*, atau input manual sales ke **Master SKU internal**.

## Arsitektur (Ekosistem Hugging Face)
1. **Stage 1 — Semantic Retrieval** (*Hugging Face Task: `Sentence Similarity` / `Feature Extraction`*): Menggunakan `intfloat/multilingual-e5-small` untuk mengambil Top-5 kandidat Master SKU.
2. **Stage 2 — Agentic LLM Verifier** (*Hugging Face Task: `Text Generation`*): Menggunakan LLM via **Hugging Face Inference API** (dengan *fallback* Groq/Gemini API) untuk memverifikasi atribut kritis (**brand, varian, gramasi/ukuran, satuan/UoM**), melakukan **Agentic Normalize-and-Retry Loop** saat singkatan terlalu kotor, serta menghasilkan keputusan terstruktur (`AUTO_MATCH`, `NEED_REVIEW`, `NO_MATCH`) beserta alasan (*reasoning*).

## Menjalankan Secara Lokal

```bash
# 1. Buat virtual environment (disarankan Python 3.11)
python -m venv .venv
.venv\Scripts\activate

# 2. Instal dependensi
pip install -r requirements.txt

# 3. Salin .env.example ke .env lalu isi HF_TOKEN (atau GROQ_API_KEY / GEMINI_API_KEY)
copy .env.example .env

# 4. Jalankan Gradio App
python app.py
```

## Deploy ke Hugging Face Spaces
1. Buat Space baru di [Hugging Face Spaces](https://huggingface.co/spaces) dengan SDK **Gradio**.
2. Push seluruh isi repository ini ke Space tersebut.
3. Masuk ke **Settings → Variables and secrets → New secret**, lalu tambahkan `HF_TOKEN` (dan opsional `GROQ_API_KEY` / `GEMINI_API_KEY`).

## Struktur Proyek
- `data/`: Master SKU catalog, evaluation set berlabel *ground truth*, dan sampel batch CSV.
- `src/`: Implementasi Fuzzy Baseline, HF Embedding Retriever, LLM Client, Agentic Verifier, dan Evaluator.
- `notebooks/`: Notebook eksperimen benchmark S2 (`benchmark_evaluation.ipynb`).
- `app.py`: Aplikasi Gradio 3 Tab (Single Trace, Batch CSV Pipeline, Benchmark Dashboard).
- `docs/`: Laporan/paper akademik S2, outline slide presentasi, dan storyboard video demo 5–10 menit.
