# Outline Slide Presentasi Pendamping Video Demo UAS NLP

**Target:** **7 Slide ringkas & padat** (dipakai di awal ~2,5 menit dan akhir ~1,75 menit; sisanya ~3,25 menit *full live demo* di aplikasi Gradio 3-Tab).  
**Total Durasi Video Target:** **7 menit 30 detik** (aman di bawah batas maksimal 10 menit).

---

## Slide 1 — Judul & Identitas Proyek
- **Judul:** *Hybrid Agentic RAG untuk Standardisasi Otomatis Nama SKU Komersil (Entity Resolution) Berbasis Ekosistem Hugging Face*
- **Subjudul:** Proyek UAS Natural Language Processing (Pertemuan 8–14) — Magister Teknik Informatika, Universitas Pamulang (UNPAM)
- **Identitas:** Ferry Setefanus — Magister Teknik Informatika (Data Engineer — Commercial)
- **Tautan Proyek:**
  - GitHub Repository: `https://github.com/ferrysetefanus/uas-natural-language-processing-s2-unpam`
  - Live Demo App: Gradio 3-Tab (`app.py`, siap dijalankan di lokal maupun Hugging Face Spaces Gradio SDK 6.34.0)

---

## Slide 2 — Masalah Nyata (*Data Engineering* Tim Komersil)
- **Konteks Pekerjaan Sehari-hari:** Mengonsolidasikan data *sell-out* dari distributor, *modern trade*, *marketplace*, dan input manual sales ke tabel **Master SKU** internal (180 SKU FMCG/F&B).
- **5 Pola Kekotoran Data SKU di Lapangan:**
  1. **Singkatan Ekstrem & *Typo*:** `FF SKM PTH KLG 370G`, `INDMIE GRG ORI 85GR`
  2. **Urutan Acak & *Code-Mixing*:** `250ml Chocolate UHT Milk Ultra`
  3. ***Hard Negatives* Gramasi/Varian:** `Chitato Sapi Panggang 68g` vs `168g`
  4. ***UoM Mismatch* (Berisiko Tinggi):** `INDOMIE GORENG ORI 85G 1 DUS ISI 40` → salah mapping ke `Pcs` menyebabkan distorsi volume **40×** di *Data Warehouse*!
  5. ***Out-of-Catalog*:** `Teh Botol Sosro Tawar 1.5L`, `Samyang Buldak Carbonara 130g` → wajib ditolak (`NO_MATCH`).
- **Mengapa Metode Konvensional Gagal?** *Fuzzy Matching* (`RapidFuzz`) hanya melihat tumpang tindih karakter (akurasi hanya **39,00%**); *Pure Embedding* sering *false positive* pada produk *out-of-catalog* (penolakan **0,00%**).

---

## Slide 3 — Keselarasan Pertemuan 8–14 & Ekosistem Hugging Face
- **Hugging Face Task 1 — `Sentence Similarity` / `Feature Extraction` (Stage 1: Semantic Retrieval):**
  - Model: `intfloat/multilingual-e5-small` (lokal di CPU, *cache* vektor `.npy`, dukungan bahasa Indonesia–Inggris).
  - Peran: Menyaring 180 Master SKU menjadi **Top-5 kandidat** dengan **Recall@5 = 100,00%**.
- **Hugging Face Task 2 — `Text Generation` (Stage 2: Agentic LLM Verifier):**
  - Arsitektur `UnifiedLLMClient`: Prioritas **Hugging Face Inference API (`Qwen/Qwen2.5-7B-Instruct`)** dengan *automatic fallback* (`Groq` / `Gemini:gemini-3.5-flash-lite`) + *circuit-breaker*.
  - Peran: Menjalankan **Agentic Normalize-and-Retry Loop** & verifikasi ketat 4 atribut (*Brand, Varian, Gramasi, UoM*) + *Anti-Hallucination Guard*.

---

## Slide 4 — Arsitektur Sistem (2-Stage Hybrid Agentic RAG)
- **Alur Eksekusi (visualisasikan sebagai diagram panah):**
  1. `Input SKU Kotor` → **Stage 1 Retrieval (`multilingual-e5-small`)** → `Top-5 Kandidat Master SKU`.
  2. **Agentic Trigger Gate:** Jika skor Top-1 < `0,84` atau terdeteksi singkatan konsonan / kode UoM distributor → **LLM Query Normalizer** → **Re-Retrieval Top-5** (*aktif pada **38,0%** kasus uji*).
  3. **Stage 2 LLM Attribute Verifier:** Memeriksa *Brand*, *Varian*, *Gramasi*, dan *UoM* → **Anti-Hallucination Guard** (ID wajib dari Top-5) + **Confidence Gate** (`>= 0,85`).
  4. **Output Terstruktur + Explainable:** `AUTO_MATCH` (ke DWH) | `NEED_REVIEW` (ke *Data Steward*) | `NO_MATCH` (*Out-of-Catalog*) + alasan berbahasa Indonesia.

---

## Slide 5 — Transisi ke Live Demo (Aplikasi Gradio 3-Tab)
- **3 Skenario Demo Langsung (3 menit 15 detik):**
  1. **Tab 1 — Single SKU Matcher & Agent Trace:**
     - Singkatan ekstrem: `FF SKM PTH KLG 370G` (*Agentic Normalize-and-Retry* memperbaiki kesalahan Pure Embedding).
     - *UoM Mismatch*: `INDOMIE GORENG ORI 85G 1 DUS ISI 40` (tepat memilih *Karton Isi 40*, bukan *Pcs*).
     - *Out-of-Catalog*: `Teh Botol Sosro Tawar 1.5L` (ditolak sebagai `NO_MATCH` meski *cosine similarity* Embedding mencapai `0,9154`).
  2. **Tab 2 — Batch Commercial Data Pipeline:** Upload `sample_batch_distributor.csv` (25 baris) → ringkasan KPI & download CSV bersih.
  3. **Tab 3 — Benchmark Dashboard:** Tabel & grafik evaluasi aktual 100 kasus uji.

---

## Slide 6 — Hasil Benchmark Aktual (100 Kasus Uji) & Error Analysis
- **Sisipkan grafik:** `docs/benchmark_comparison.png`

| Metode | Exact Match | Macro F1 | Recall@5 | OOC Rejection | Avg Latency |
|---|---:|---:|---:|---:|---:|
| **Baseline 1: Fuzzy (`RapidFuzz`)** | 39,00% | 35,27% | 95,00% | 45,00% | 0,0006 s |
| **Baseline 2: HF Embedding (`E5-small`)** | 76,00% | 80,19% | 100,00% | 0,00% | 0,0167 s |
| **Proposed: Hybrid Agentic RAG** | **98,00%** | **98,21%** | **100,00%** | **100,00%** | 1,8557 s |

- **Error Analysis Objektif (Hanya 2/100 Sisa Error — Keduanya *Fail-Safe* `NO_MATCH`):**
  1. `EVAL-005` (`TH PCK HRM 350ML`): `PCK` ditafsirkan sebagai *Pack* alih-alih *Pucuk* → solusi: glosarium singkatan merek lokal.
  2. `EVAL-034` (`Beef BBQ Potato Chips 68g Chitato`): penolakan konservatif atas perbedaan istilah *Beef BBQ* vs *Sapi Panggang* → solusi: kamus sinonim rasa lintas bahasa.

---

## Slide 7 — Kesimpulan & Rekomendasi Produksi
- **Kesimpulan:** Hybrid Agentic RAG berbasis Hugging Face terbukti meningkatkan akurasi standardisasi SKU hingga **98,00%** (+59% vs Fuzzy, +22% vs Pure Embedding) dengan **100,00% Out-of-Catalog Rejection** dan **100,00% UoM Accuracy**.
- **Solusi Trade-off Latency untuk Produksi (*3-Tier Routing ETL*):**
  - *Tier 1 (Exact Cache < 1 ms)* → *Tier 2 (Local HF Embedding 16 ms)* → *Tier 3 (Agentic LLM hanya untuk 15–30% SKU baru/ambigu)*.
- **Pengembangan Lanjutan:** *Fine-tuning* `multilingual-e5-small` dengan data historis perusahaan, integrasi ke Apache Hop / Airflow, serta *self-hosted* LLM (`Qwen2.5-7B-Instruct` via vLLM/Ollama) untuk privasi data *on-premise*.
