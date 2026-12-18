# Hybrid Agentic RAG untuk Standardisasi Otomatis Nama SKU Komersil (*Entity Resolution*) Berbasis Ekosistem Hugging Face

**Laporan Proyek Ujian Akhir Semester (UAS)**  
**Mata Kuliah:** Natural Language Processing (Pertemuan 8–14)  
**Program Studi:** Magister Teknik Informatika (S2) — Universitas Pamulang (UNPAM)  
**Repository Kode & Notebook:** https://github.com/ferrysetefanus/uas-natural-language-processing-s2-unpam  
**Aplikasi Interaktif:** Gradio 3-Tab Web App (`app.py`, siap deploy pada Hugging Face Spaces Gradio SDK 6.34.0)

---

## Abstrak

Dalam operasional *Data Engineering* pada industri *Fast-Moving Consumer Goods* (FMCG) dan *Food & Beverage* (F&B), konsolidasi data penjualan (*sell-out*) dari distributor, *modern trade*, *marketplace*, dan input manual tim *sales* menghadapi tantangan klasik berupa inkonsistensi penamaan produk (*dirty SKU names*). Nama produk sering mengandung singkatan konsonan ekstrem (misalnya `FF SKM PTH KLG 370G`), *typo*, pencampuran bahasa Indonesia–Inggris, perbedaan satuan ukur (*Unit of Measure*/UoM seperti `Pcs` vs `Karton`), hingga produk *out-of-catalog*. Kesalahan pemetaan satuan seperti `1 Karton` menjadi `1 Pcs` dapat menyebabkan distorsi volume hingga puluhan kali lipat pada *Data Warehouse* komersil.

Penelitian ini merancang dan mengevaluasi arsitektur **Hybrid Agentic Retrieval-Augmented Generation (Agentic RAG)** dua tahap berbasis ekosistem **Hugging Face**. **Tahap 1 (*Semantic Retrieval*, Hugging Face Task: `Sentence Similarity` / `Feature Extraction`)** menggunakan model multilingual `intfloat/multilingual-e5-small` untuk mengambil Top-5 kandidat *Master SKU* secara cepat pada CPU. **Tahap 2 (*Agentic LLM Verifier*, Hugging Face Task: `Text Generation`)** mengintegrasikan mekanisme **Agentic Normalize-and-Retry Loop** yang secara adaptif menormalisasi singkatan kotor sebelum melakukan verifikasi atribut ketat (*brand*, *variant*, *size/gramasi*, dan *UoM*) dengan *anti-hallucination guard* yang menghasilkan keputusan terstruktur (`AUTO_MATCH`, `NEED_REVIEW`, atau `NO_MATCH`) beserta alasan (*reasoning*) berbahasa Indonesia.

Evaluasi kuantitatif pada 180 *Master SKU* FMCG Indonesia dan 100 kasus uji berlabel lintas 5 kategori tantangan menunjukkan bahwa metode usulan mencapai **Exact Match Accuracy 98,00%**, **Macro F1-Score 98,21%**, **Retrieval Recall@5 100,00%**, dan **Out-of-Catalog Rejection Accuracy 100,00%**—mengungguli secara signifikan **Baseline 1 Fuzzy String Matching (`RapidFuzz`: 39,00%)** dan **Baseline 2 Pure HF Embedding (`intfloat/multilingual-e5-small`: 76,00%, dengan *Out-of-Catalog Rejection* 0,00%)**. Meskipun rata-rata latensi meningkat menjadi 1,8557 detik/SKU dibanding 0,0167 detik pada *Pure Embedding*, hasil ini membuktikan bahwa kombinasi *bi-encoder retrieval* dan *agentic LLM verification* sangat efektif menyelesaikan *entity resolution* berisiko tinggi dan layak diterapkan melalui arsitektur *tiered routing* pada *pipeline* ETL produksi.

**Kata Kunci:** *Natural Language Processing*, *Entity Resolution*, *SKU Standardization*, *Hugging Face*, *Multilingual E5*, *Retrieval-Augmented Generation (RAG)*, *Agentic AI*, *Data Engineering*.

---

### Abstract

*In commercial Data Engineering for Fast-Moving Consumer Goods (FMCG) and Food & Beverage (F&B), consolidating sell-out reports from distributors, modern trade, marketplaces, and field sales routinely suffers from inconsistent product naming (dirty SKU names), including consonant-only abbreviations, typos, Indonesian–English code-mixing, Unit of Measure (UoM) discrepancies (e.g., Pcs vs. Carton), and out-of-catalog items. This study proposes and benchmarks a two-stage **Hybrid Agentic RAG** architecture built on the **Hugging Face** ecosystem: Stage 1 performs dense semantic retrieval using `intfloat/multilingual-e5-small` (Top-5 candidates), and Stage 2 applies an **Agentic Normalize-and-Retry Loop** coupled with strict attribute verification (brand, variant, size/grammage, UoM) and an anti-hallucination guard outputting structured verdicts (`AUTO_MATCH`, `NEED_REVIEW`, `NO_MATCH`) with natural-language reasoning. Evaluated against 180 Indonesian FMCG Master SKUs across 100 labeled test cases spanning 5 challenge categories, the proposed Hybrid Agentic RAG achieves **98.00% Exact Match Accuracy**, **98.21% Macro F1-Score**, **100.00% Recall@5**, and **100.00% Out-of-Catalog Rejection Accuracy**, substantially outperforming RapidFuzz string matching (39.00%) and pure Hugging Face embeddings (76.00%, 0.00% out-of-catalog rejection).*

---

## 1. Pendahuluan

### 1.1 Latar Belakang Masalah
Tim *Data Engineering* yang mendukung divisi komersil (*Commercial Analytics, Sales Operations, dan Trade Marketing*) secara rutin menerima ratusan hingga ribuan baris data transaksi penjualan dari pihak eksternal seperti distributor regional, jaringan *modern trade*, *e-commerce*, serta laporan manual tim lapangan. Setiap sumber data memiliki konvensi penamaan produk yang berbeda-beda dan tidak memiliki kunci relasional (*foreign key*) langsung ke tabel **Master SKU** internal perusahaan.

Di lapangan, pola kekotoran teks SKU terbagi ke dalam lima tantangan utama:
1. **Singkatan Ekstrem & *Typo* Distributor**: penulisan konsonan untuk menghemat karakter pada sistem ERP lama, misalnya `INDMIE GRG ORI 85GR`, `TH BTL SSR ORI 350ML`, atau `FF SKM PTH KLG 370G`.
2. **Urutan Kata Acak & *Code-Mixing* Bahasa**: percampuran istilah Inggris–Indonesia dari kanal *modern trade* dan *marketplace*, misalnya `250ml Chocolate UHT Milk Ultra` untuk `Ultra Milk UHT Cokelat 250ml Pcs`.
3. ***Hard Negative* pada Varian & Gramasi**: dua SKU berbeda hanya pada satu angka gramasi atau varian rasa (misalnya `Chitato Sapi Panggang 68g` vs `168g`, atau `Ultra Milk Full Cream 250ml` vs `1000ml`).
4. **Perbedaan Satuan Ukur (*UoM Mismatch*)**: input mencantumkan satuan grosir seperti `1 CRT 40 PCS`, `1 DUS ISI 12`, atau `1 RCG` yang harus dipetakan ke SKU *Karton/Pack* dan **tidak boleh** jatuh ke SKU satuan *Pcs*.
5. **Produk *Out-of-Catalog***: produk kompetitor, varian *limited edition*, atau ukuran baru yang belum terdaftar di *Master SKU* (misalnya `Samyang Buldak Carbonara 130g` atau `Teh Botol Sosro Tawar 1.5L`) yang wajib ditolak sebagai `NO_MATCH` agar tidak mencemari laporan omzet.

Pendekatan konvensional berbasis *rule/regex* maupun *fuzzy string matching* (Levenshtein / Token Set Ratio) rapuh terhadap singkatan semantik dan perubahan urutan kata. Di sisi lain, penggunaan *dense embedding* semata sering menghasilkan skor *cosine similarity* tinggi palsu (*false positive*) pada produk *out-of-catalog* maupun *UoM mismatch* karena kemiripan kata mereknya terlalu dominan.

### 1.2 Rumusan Masalah
1. Bagaimana merancang arsitektur NLP berbasis ekosistem **Hugging Face** yang mampu melakukan standardisasi nama SKU kotor secara akurat sekaligus dapat diaudit (*explainable*) oleh *Data Steward*?
2. Seberapa besar peningkatan kinerja **Hybrid Agentic RAG** dibandingkan metode klasik **Fuzzy String Matching** dan **Pure Hugging Face Embedding** pada 5 kategori tantangan SKU komersil?
3. Bagaimana efektivitas mekanisme **Agentic Normalize-and-Retry** dan *anti-hallucination guard* dalam menangani singkatan ekstrem, perbedaan satuan (UoM), serta penolakan produk *out-of-catalog*?

### 1.3 Keterkaitan dengan Materi Pertemuan 8–14 & Ekosistem Hugging Face
Proyek ini secara langsung mengintegrasikan topik lanjutan mata kuliah NLP (Pertemuan 8–14) dengan pemilihan *task* dan model dari **Hugging Face Hub**:

| Komponen Sistem | Materi Pertemuan 8–14 | Task Hugging Face | Implementasi Proyek |
|---|---|---|---|
| **Stage 1: Dense Retriever** | *Transformer Encoder, Pretrained Multilingual Embeddings* | `Sentence Similarity` / `Feature Extraction` | `intfloat/multilingual-e5-small` via `sentence-transformers` (CPU + `.npy` cache) |
| **Stage 2: LLM Verifier** | *Large Language Models, Structured Prompting, RAG* | `Text Generation` | `UnifiedLLMClient` (HF Inference API `Qwen/Qwen2.5-7B-Instruct` + *fallback* otomatis Groq/Gemini) |
| **Agentic Loop & Guard** | *Agentic AI Workflow (Observe → Normalize → Retry → Verify)* | *Tool-Augmented Reasoning* | Deteksi singkatan & skor rendah → Normalisasi kueri → Re-retrieval → Verifikasi atribut ketat |
| **Deployment Demo** | *Model Serving & Interactive NLP Demo* | *Hugging Face Spaces* | Aplikasi **Gradio 3-Tab** (`app.py`, `sdk_version: 6.34.0`) |

---

## 2. Tinjauan Pustaka

### 2.1 *Entity Resolution* dan *Fuzzy String Matching*
*Entity Resolution* (atau *Record Linkage*) bertujuan mencocokkan representasi teks yang merujuk pada entitas dunia nyata yang sama di antara sumber data heterogen (Christen, 2012). Pada sistem ETL komersil tradisional, pendekatan paling umum adalah *lexical string similarity* seperti *Levenshtein Distance* dan *Token Set Ratio* yang diimplementasikan secara cepat pada pustaka **RapidFuzz** (Bachmann, 2021). Meskipun sangat cepat (sub-milidetik), metode leksikal bergantung pada tumpang tindih karakter sehingga gagal ketika teks mengalami kompresi vokal (`TH BTL SSR`) atau perbedaan bahasa (*code-mixing*).

### 2.2 *Transformer* dan *Multilingual Sentence Embeddings*
Arsitektur *Transformer* (Vaswani et al., 2017) memungkinkan representasi kontekstual yang jauh lebih kaya dibanding pendekatan *bag-of-words*. Melalui kerangka *Sentence-BERT* (Reimers & Gurevych, 2019), *bi-encoder* memetakan kalimat ke ruang vektor padat (*dense vector space*) sehingga kemiripan semantik dapat dihitung menggunakan *cosine similarity* secara efisien.

Pada proyek ini dipilih **`intfloat/multilingual-e5-small`** (Wang et al., 2024), model *bi-encoder* multibahasa dari Hugging Face yang dilatih dengan teknik *contrastive learning* menggunakan prefiks asimetris (`query: ` untuk kueri input dan `passage: ` untuk dokumen katalog). Model ini berukuran ringan (~118M parameter, dimensi 384), mendukung bahasa Indonesia dan Inggris secara bersamaan, serta dapat dijalankan secara lokal di CPU tanpa GPU.

### 2.3 *Retrieval-Augmented Generation (RAG)* dan *Agentic Workflow*
*Retrieval-Augmented Generation* (Lewis et al., 2020) membatasi ruang penalaran *Large Language Model* (LLM) hanya pada dokumen relevan yang diambil oleh *retriever*, sehingga secara drastis menekan halusinasi serta menjaga skalabilitas saat katalog bertambah besar. Lebih lanjut, paradigma *Agentic AI* seperti **ReAct** (Yao et al., 2023) menambahkan kemampuan refleksi dan iterasi (*multi-step reasoning*): alih-alih langsung memaksakan jawaban dari hasil *retrieval* pertama yang buruk, agen dapat mendeteksi ketidakpastian, melakukan reformulasi/normalisasi kueri (*query rewriting*), dan menjalankan *retrieval* ulang sebelum mengambil keputusan final.

---

## 3. Metodologi & Arsitektur Sistem

### 3.1 Arsitektur 2-Stage Hybrid Agentic RAG

```mermaid
flowchart TD
    A["Input SKU Kotor<br/>(Distributor / Sales / CSV)"] --> B["Stage 1: HF Embedding Retriever<br/>intfloat/multilingual-e5-small"]
    B --> C["Top-5 Kandidat Master SKU<br/>(Cosine Similarity)"]
    C --> D{"Agentic Trigger Check:<br/>Top-1 < 0.84 atau<br/>Singkatan Ekstrem?"}
    D -- "Ya (38% kasus)" --> E["LLM Query Normalizer<br/>Ekspansi Singkatan Konsonan & UoM"]
    E --> F["Re-Retrieval Top-5 Kandidat<br/>(Skor Diperbarui)"]
    F --> G["Stage 2: Agentic LLM Verifier<br/>Cek Brand, Varian, Gramasi, UoM"]
    D -- "Tidak (62% kasus)" --> G
    G --> H{"Anti-Hallucination Guard &<br/>Confidence Gate"}
    H -- "ID Valid & Conf >= 0.85" --> I["AUTO_MATCH<br/>(Siap ke Data Warehouse)"]
    H -- "ID Valid & Conf < 0.85" --> J["NEED_REVIEW<br/>(Antrean Data Steward)"]
    H -- "NO_MATCH / ID Tidak Valid" --> K["NO_MATCH<br/>(Out-of-Catalog Ditolak)"]
```

### 3.2 Detail Implementasi Modul Inti
Seluruh kode dimodularisasi ke dalam direktori `src/`:
1. **Baseline 1 (`src/fuzzy_baseline.py`)**: Menggunakan `rapidfuzz.fuzz.token_set_ratio` terhadap katalog *Master SKU* dengan ambang penolakan `FUZZY_NO_MATCH_THRESHOLD = 65.0`.
2. **Stage 1 & Baseline 2 (`src/retriever.py`)**: Mengindeks seluruh 180 *Master SKU* dengan prefiks `passage: ` menggunakan `intfloat/multilingual-e5-small` dan menyimpannya ke *cache* biner `.npy` (`data/cache/`). Pada saat inferensi, teks kotor dikodekan dengan prefiks `query: ` untuk mengambil Top-5 kandidat via *inner product* vektor ternormalisasi L2. Untuk Baseline 2 (*Pure Embedding*), digunakan ambang batas `EMBEDDING_NO_MATCH_THRESHOLD = 0.80`.
3. **Unified LLM Client (`src/llm_client.py`)**: Klien terpadu dengan urutan prioritas **Hugging Face Inference API (`Qwen/Qwen2.5-7B-Instruct`) → Groq (`llama-3.1-8b-instant`) → Google Gemini (`gemini-3.5-flash-lite`)**. Dilengkapi *parser* ekstraksi JSON aman, *circuit-breaker* untuk error permanen (HTTP 402/404/kredit habis), serta *exponential backoff* otomatis untuk HTTP 429 (*rate limit*).
4. **Stage 2 Agentic Verifier (`src/agent_pipeline.py`)**:
   - **Detektor Singkatan Ekstrem (`looks_heavily_abbreviated`)**: Mengidentifikasi teks yang mengandung ≥2 token tanpa huruf vokal (setelah mengecualikan satuan baku seperti `ml`, `gr`, `kg`, `pcs`) atau kode satuan distributor (`CRT`, `CTN`, `DUS`, `RCG`, `BTL`, `KLG`, `SCK`).
   - **Normalize-and-Retry Loop**: Aktif apabila skor Top-1 < `0.84` atau terdeteksi singkatan ekstrem. LLM menormalisasi kueri kotor ke bentuk deskriptif standar, lalu memanggil Stage 1 kembali untuk memperkaya Top-5 kandidat.
   - **Strict Attribute Verification & Anti-Hallucination Guard**: LLM wajib mengembalikan JSON berisi `matched_sku_id`, `status`, `confidence`, `attribute_check` (`brand_match`, `variant_match`, `size_match`, `uom_match`), dan `reasoning` berbahasa Indonesia. Sistem memvalidasi secara programatik bahwa `matched_sku_id` **harus** merupakan salah satu dari Top-5 kandidat hasil *retrieval*; jika LLM menghalusinasikan ID di luar kandidat, *guard* otomatis menurunkannya menjadi `NEED_REVIEW` / `NO_MATCH`. Keputusan dengan `confidence < 0.85` otomatis diturunkan menjadi `NEED_REVIEW`.

### 3.3 Desain Dataset Eksperimen
Untuk menjaga kerahasiaan data internal perusahaan sekaligus merepresentasikan realitas pasar FMCG Indonesia secara akurat, disusun dataset kurasi terstruktur melalui `data/build_dataset.py`:
- **Master SKU Catalog (`data/master_sku.csv`)**: **180 SKU unik** pada 8 kategori FMCG Indonesia — *Minuman RTD* (30), *Mi Instan* (26), *Susu & Dairy* (24), *Biskuit & Wafer* (24), *Snack* (20), *Kopi & Teh* (20), *Minyak & Bahan Pokok* (18), dan *Saus & Bumbu* (18). Katalog dirancang sengaja memuat *hard negatives* (misalnya produk sama dalam ukuran `68g` vs `168g` serta satuan `Pcs` vs `Karton`).
- **Evaluation Set (`data/eval_dirty_sku.csv`)**: **100 kasus uji berlabel *ground truth*** yang terbagi seimbang (20 kasus per kategori) pada 5 kategori tantangan: `typo_abbreviation`, `word_order_mixed_lang`, `hard_negative_size_variant`, `uom_mismatch`, dan `out_of_catalog`.
- **Sample Batch Distributor (`data/sample_batch_distributor.csv`)**: **25 baris** simulasi data transaksi *sell-out* distributor lengkap dengan kolom `transaction_id`, `distributor_name`, `raw_sku_name`, `qty`, dan `gross_sales_idr` untuk demonstrasi ETL pada Tab 2 Gradio.

### 3.4 Metrik Evaluasi
Evaluasi kuantitatif dijalankan secara otomatis melalui `src/evaluator.py` dan direproduksi pada `notebooks/benchmark_evaluation.ipynb` menggunakan lima metrik:
1. **Exact Match Accuracy**: Persentase prediksi `matched_sku_id` yang sama persis dengan `ground_truth_sku_id` (termasuk ketepatan memprediksi `NO_MATCH` pada kasus *out-of-catalog*).
2. **Macro F1-Score**: Rata-rata harmonik presisi dan *recall* lintas seluruh kelas SKU.
3. **Retrieval Recall@5**: Persentase kasus *in-catalog* (80 kasus) di mana SKU *ground truth* berhasil masuk dalam Top-5 kandidat Stage 1.
4. **Out-of-Catalog Rejection Accuracy**: Persentase kasus `out_of_catalog` (20 kasus) yang berhasil ditolak dengan benar sebagai `NO_MATCH` (*True Negative Rate*).
5. **Average Latency (detik/SKU)**: Rata-rata waktu komputasi per baris SKU.

---

## 4. Hasil Eksperimen & Pembahasan

### 4.1 Perbandingan Metrik Keseluruhan (100 Kasus Uji)
Pengujian penuh pada 100 kasus uji (`data/benchmark_results.json`) dijalankan menggunakan `intfloat/multilingual-e5-small` lokal (CPU) untuk Stage 1 dan *fallback* otomatis `Gemini:gemini-3.5-flash-lite` untuk Stage 2 (aktif karena kuota *pre-paid credits* HF Inference Providers tidak tersedia pada akun uji).

| Metode | Exact Match Accuracy | Macro F1-Score | Retrieval Recall@5 | Out-of-Catalog Rejection Acc | Avg Latency (detik) |
|---|---:|---:|---:|---:|---:|
| **Baseline 1: Fuzzy Matching (RapidFuzz)** | 39,00% | 35,27% | 95,00% | 45,00% | 0,0006 s |
| **Baseline 2: HF Embedding Only (E5-small)** | 76,00% | 80,19% | **100,00%** | 0,00% | 0,0167 s |
| **Proposed: Hybrid Agentic RAG** | **98,00%** | **98,21%** | **100,00%** | **100,00%** | 1,8557 s |

### 4.2 Breakdown Akurasi per 5 Kategori Tantangan

| Kategori Tantangan (n = 20 / kategori) | Fuzzy Matching (RapidFuzz) | HF Embedding Only (E5-small) | Hybrid Agentic RAG (Proposed) | Agentic Retry Rate |
|---|---:|---:|---:|---:|
| `typo_abbreviation` | 0,00% | 95,00% | **95,00%** | 95,0% |
| `word_order_mixed_lang` | 65,00% | 95,00% | **95,00%** | 5,0% |
| `hard_negative_size_variant` | 85,00% | **100,00%** | **100,00%** | 0,0% |
| `uom_mismatch` | 0,00% | 90,00% | **100,00%** | 55,0% |
| `out_of_catalog` | 45,00% | 0,00% | **100,00%** | 35,0% |
| **Keseluruhan (n = 100)** | **39,00%** | **76,00%** | **98,00%** | **38,0%** |

![Perbandingan Metrik Keseluruhan dan Akurasi per Kategori Tantangan SKU](benchmark_comparison.png)

### 4.3 Analisis Temuan Kunci
1. **Lompatan Akurasi (+59% vs Fuzzy, +22% vs Pure Embedding)**: Metode usulan meningkatkan *Exact Match Accuracy* dari **39,00%** (Fuzzy) dan **76,00%** (Pure HF Embedding) menjadi **98,00%**, dengan *Macro F1* mencapai **98,21%**. Distribusi status output pada 100 kasus uji adalah **78 `AUTO_MATCH`** dan **22 `NO_MATCH`** (20 kasus *out-of-catalog* benar + 2 penolakan konservatif).
2. **Stage 1 Retrieval Mencapai Recall@5 Sempurna (100,00%)**: Model `intfloat/multilingual-e5-small` berhasil membawa SKU *ground truth* ke dalam Top-5 kandidat untuk **seluruh 80/80 kasus *in-catalog***. Ini memvalidasi pilihan arsitektur 2-tahap: *bi-encoder* ringan sudah sangat cukup untuk mempersempit ruang pencarian dari 180 SKU menjadi hanya 5 kandidat, sehingga *context window* LLM Stage 2 tetap ringkas, murah, dan minim halusinasi.
3. **Kelemahan Fatal *Pure Embedding* pada *Out-of-Catalog* (0,00%)**: Meskipun *Pure Embedding* sangat baik pada kasus *in-catalog*, skor *cosine similarity* pada ruang vektor E5 multilingual cenderung terkonsentrasi tinggi (0,85–0,92) bahkan untuk produk yang tidak ada di katalog. Sebagai contoh pada `EVAL-084` (`Teh Botol Sosro Tawar 1.5L`), *Pure Embedding* memberikan skor **0,9154** terhadap `SKU-0034` (`Teh Botol Sosro Original 1000ml Pcs`) sehingga menaikkan ambang batas *threshold* saja tidak dapat menyelesaikan masalah tanpa mengorbankan *recall*. Kehadiran **Stage 2 LLM Verifier** memecahkan masalah ini secara tuntas dengan **100,00% Out-of-Catalog Rejection Accuracy**.
4. **Dampak Bisnis pada *UoM Mismatch* (0% → 90% → 100%)**: Pada kategori `uom_mismatch`, *Fuzzy Matching* gagal total (0,00%) dan *Pure Embedding* masih salah pada 10% kasus (misalnya memetakan `1 CRT 40 PCS` dan `1 DUS 12 PCS` ke satuan `Pcs`). *Hybrid Agentic RAG* mencapai **100,00%**, mencegah kesalahan agregasi volume penjualan hingga 12×–40× di *Data Warehouse*.
5. **Efektivitas Selektif *Agentic Normalize-and-Retry* (38,0% keseluruhan)**: Mekanisme *retry* bekerja tepat sasaran—aktif pada **95,0%** kasus `typo_abbreviation` dan **55,0%** kasus `uom_mismatch`, namun **0,0%** pada kasus `hard_negative_size_variant` yang teksnya sudah bersih. Hal ini menghemat panggilan API LLM sekaligus memperbaiki kandidat pada kasus singkatan sulit seperti `EVAL-008` (`FF SKM PTH KLG 370G`).

---

## 5. Error Analysis & Keterbatasan Sistem

### 5.1 Analisis Kualitatif: Kasus Keunggulan *Hybrid Agentic RAG*
Tabel berikut memperlihatkan kasus nyata dari `data/benchmark_predictions.csv` di mana metode usulan berhasil memperbaiki kegagalan *Baseline 1* maupun *Baseline 2* (total **23 kasus** di mana Agentic mengungguli *Pure Embedding*):

| Case ID | Kategori | Input SKU Kotor | Ground Truth | Fuzzy | HF Embedding | Hybrid Agentic | Ringkasan Reasoning Agent |
|---|---|---|---|---|---|---|---|
| `EVAL-008` | `typo_abbreviation` | `FF SKM PTH KLG 370G` | `SKU-0073` | `NO_MATCH` | `SKU-0074` (0.817) | **`SKU-0073`** *(Retry)* | Menormalisasi `FF SKM PTH KLG` → Frisian Flag SKM Putih Kaleng 370g Pcs (`SKU-0073`). |
| `EVAL-064` | `uom_mismatch` | `MIE SEDAAP GORENG 90G 1 CRT 40 PCS` | `SKU-0018` | `NO_MATCH` | `SKU-0016` (0.898) | **`SKU-0018`** *(Retry)* | Mengenali `1 CRT 40 PCS` sebagai UoM Karton isi 40 (`SKU-0018`), bukan Pcs (`SKU-0016`). |
| `EVAL-073` | `uom_mismatch` | `ULTRA MILK FULL CREAM 1L 1 DUS 12 PCS` | `SKU-0061` | `NO_MATCH` | `SKU-0060` (0.887) | **`SKU-0061`** *(Retry)* | Mengenali `1L` = `1000ml` dan `1 DUS 12 PCS` = Karton isi 12 (`SKU-0061`). |
| `EVAL-082` | `out_of_catalog` | `Lemonilo Mi Instan Goreng Alami 70g` | `NO_MATCH` | `NO_MATCH` | `SKU-0007` (0.860) | **`NO_MATCH`** | Merek *Lemonilo* tidak tersedia di antara kandidat Master SKU. |
| `EVAL-084` | `out_of_catalog` | `Teh Botol Sosro Tawar 1.5L` | `NO_MATCH` | `SKU-0034` | `SKU-0034` (0.915) | **`NO_MATCH`** | Varian *Tawar* dan ukuran `1.5L` tidak tersedia di katalog Master SKU. |

### 5.2 Analisis Sisa Error (*Residual Errors*: 2 dari 100 Kasus)
Hanya terdapat **2 kasus** di mana *Hybrid Agentic RAG* tidak cocok dengan *ground truth*. Keduanya bersifat **false negative konservatif** (memilih `NO_MATCH` alih-alih memaksakan SKU yang salah—suatu sifat *fail-safe* yang secara bisnis lebih aman daripada *false positive*):

| Case ID | Kategori | Input SKU Kotor | Ground Truth | Prediksi Agent | Penyebab Kegagalan & Insight Perbaikan |
|---|---|---|---|---|---|
| `EVAL-005` | `typo_abbreviation` | `TH PCK HRM 350ML` | `SKU-0035` (*Teh Pucuk Harum 350ml Pcs*) | `NO_MATCH` | **Ambiguitas Singkatan Domain**: Tahap *Normalize* menafsirkan `PCK` sebagai satuan *Pack* alih-alih nama merek *Pucuk*, sehingga Verifier menolak karena katalog tidak memiliki UoM *Pack* untuk Teh Pucuk Harum. **Solusi**: Memperkaya *prompt* dengan glosarium singkatan merek lokal (misalnya `PCK` setelah `TH` = *Pucuk*) atau *domain lexicon* ringan sebelum normalisasi. |
| `EVAL-034` | `word_order_mixed_lang` | `Beef BBQ Potato Chips 68g Chitato` | `SKU-0105` (*Chitato Sapi Panggang 68g Pcs*) | `NO_MATCH` | **Penolakan Konservatif Sinonim Lintas Bahasa**: Verifier membedakan *Beef BBQ* dengan *Sapi Panggang* secara terlalu ketat karena pada katalog Chitato juga terdapat varian *Ayam Barbeque*. **Solusi**: Menambahkan aturan padanan sinonim rasa lintas bahasa Indonesia–Inggris (*Beef BBQ* ≈ *Sapi Panggang*) pada *system prompt* atau mengarahkan kasus ambigu semacam ini ke status `NEED_REVIEW` agar ditinjau *Data Steward*. |

### 5.3 Keterbatasan Sistem & Trade-off Produksi
1. **Trade-off Latency & Biaya API**: Rata-rata latensi *Hybrid Agentic RAG* adalah **1,8557 detik/SKU** (~111× lebih lambat dari *Pure Embedding* 0,0167 detik dan ~3.000× lebih lambat dari *Fuzzy* 0,0006 detik). Untuk *batch* puluhan ribu baris per hari di lingkungan produksi, pemanggilan LLM pada setiap baris tidak efisien secara biaya maupun waktu.
2. **Ketergantungan pada Ketersediaan API & Rate Limit**: Ketergantungan pada layanan inferensi pihak ketiga (HF Inference Providers / Gemini / Groq) memunculkan risiko *rate limit* (HTTP 429) atau kuota kredit. Hal ini telah dimitigasi pada kode melalui *multi-provider fallback*, *circuit-breaker*, dan *checkpointing*.
3. **Rekomendasi Arsitektur Produksi (*Tiered Routing*)**: Untuk implementasi ETL skala besar, disarankan menerapkan **3-tier routing**:
   - **Tier 1 (*Exact Lookup Cache*)**: Mencocokkan string yang pernah terverifikasi di tabel *mapping history* (latensi < 1 ms, menangani 70–85% baris berulang dari distributor yang sama).
   - **Tier 2 (*Fast Bi-Encoder Filter*)**: Menjalankan `intfloat/multilingual-e5-small` secara lokal untuk menghasilkan Top-5 kandidat.
   - **Tier 3 (*Agentic LLM Verifier*)**: Hanya dipanggil untuk SKU baru atau kasus ambigu/berisiko tinggi (sekitar 15–30% baris unik baru), lalu hasil `AUTO_MATCH`-nya disimpan kembali ke tabel *Tier 1 Cache*.

---

## 6. Kesimpulan & Pengembangan Lanjutan

### 6.1 Kesimpulan
1. Arsitektur **Hybrid Agentic RAG** berbasis ekosistem Hugging Face (`intfloat/multilingual-e5-small` untuk *Sentence Similarity* + Agentic LLM Verifier untuk *Text Generation*) berhasil dibangun secara modular dan didemonstrasikan melalui aplikasi interaktif **Gradio 3-Tab** (`app.py`).
2. Pada evaluasi kuantitatif 100 kasus uji berlabel lintas 5 kategori tantangan komersil, metode usulan mencapai **Exact Match Accuracy 98,00%**, **Macro F1-Score 98,21%**, **Recall@5 100,00%**, dan **Out-of-Catalog Rejection Accuracy 100,00%**, melampaui **Fuzzy Matching (39,00%)** dan **Pure HF Embedding (76,00%)**.
3. Dua sisa error yang tersisa (`EVAL-005` dan `EVAL-034`) bersifat *fail-safe* (`NO_MATCH`) dan memberikan wawasan konkret untuk penyempurnaan glosarium domain serta sinonim rasa lintas bahasa.

### 6.2 Pengembangan Lanjutan
1. **Domain-Specific Fine-Tuning Bi-Encoder**: Melakukan *fine-tuning* model `intfloat/multilingual-e5-small` menggunakan *MultipleNegativesRankingLoss* pada pasangan historis `(dirty_sku_name, master_sku_name)` perusahaan agar skor *retrieval* untuk singkatan distributor lokal semakin tajam.
2. **Integrasi ke Pipeline ETL Produksi (Apache Hop / Airflow / dbt)**: Membungkus modul `src/agent_pipeline.py` sebagai layanan REST API internal atau langkah transformasi Python dalam *orchestrator* ETL dengan mekanisme *Tiered Routing* dan *Human-in-the-Loop* untuk baris berstatus `NEED_REVIEW`.
3. **Self-Hosted Small LLM**: Mendeploy model *open-weight* terkuantisasi (seperti `Qwen2.5-7B-Instruct` via vLLM/Ollama pada server GPU internal) untuk menghilangkan ketergantungan pada kuota API publik serta menjamin privasi data komersil 100% *on-premise*.

---

## 7. Daftar Pustaka

1. Bachmann, M. (2021). *RapidFuzz: Rapid fuzzy string matching in Python and C++*. GitHub Repository. https://github.com/rapidfuzz/RapidFuzz
2. Christen, P. (2012). *Data Matching: Concepts and Techniques for Record Linkage, Entity Resolution, and Duplicate Detection*. Springer-Verlag Berlin Heidelberg.
3. Hugging Face. (2024). *Sentence Similarity & Text Generation Tasks Documentation*. Hugging Face Hub. https://huggingface.co/tasks
4. Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. *Advances in Neural Information Processing Systems (NeurIPS)*, 33, 9459–9474.
5. Qwen Team. (2024). *Qwen2.5: A Party of Foundation Models*. Alibaba Cloud / Hugging Face. https://huggingface.co/Qwen/Qwen2.5-7B-Instruct
6. Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 3982–3992.
7. Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention Is All You Need. *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
8. Wang, L., Yang, N., Huang, X., Yang, L., Majumder, R., & Wei, F. (2024). Multilingual E5 Text Embeddings: A Technical Report. *arXiv preprint arXiv:2402.05672*. https://huggingface.co/intfloat/multilingual-e5-small
9. Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *International Conference on Learning Representations (ICLR)*.
