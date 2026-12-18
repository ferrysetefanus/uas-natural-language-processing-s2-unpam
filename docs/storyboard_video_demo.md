# Storyboard & Skrip Video Demo UAS NLP (Target: 7–8 Menit)

**Arahan Dosen:** Video demo proyek maksimal **5–10 menit**, menyesuaikan materi **Pertemuan 8–14**, diarahkan memilih *task* dan model dari **Hugging Face**.  
**Target Durasi Ideal:** **7 menit 30 detik** (padat, mengalir natural, aman jauh di bawah batas 10 menit).  
**Repository:** `https://github.com/ferrysetefanus/uas-natural-language-processing-s2-unpam`

---

## Pembagian Waktu, Cue Layar, & Talking Points

| Segmen | Waktu | Durasi | Cue Visual Layar | Naskah Poin Bicara (*Talking Points*) |
| :--- | :---: | :---: | :--- | :--- |
| **1. Intro & Masalah Nyata** | 00:00 – 01:15 | 1m 15s | **Slide 1 & Slide 2** | Salam & perkenalan singkat. Jelaskan latar belakang pekerjaan sehari-hari sebagai *Data Engineer* di tim komersil FMCG: menerima laporan *sell-out* distributor dengan nama SKU yang sangat kotor (singkatan konsonan seperti `FF SKM PTH KLG 370G`, bahasa campur, hingga beda satuan *1 Dus isi 40* vs *1 Pcs*). Tekankan dampak bisnis: salah mapping 1 Karton ke 1 Pcs mengacaukan volume penjualan hingga 40× lipat di *Data Warehouse*. |
| **2. Arsitektur & Hugging Face** | 01:15 – 02:30 | 1m 15s | **Slide 3 & Slide 4** *(opsional tampilkan sekilas halaman model `intfloat/multilingual-e5-small` di HF Hub)* | Jelaskan keselarasan dengan materi Pertemuan 8–14 dan 2 *task* Hugging Face yang dipilih:<br>1. **`Sentence Similarity`** (`intfloat/multilingual-e5-small`) berjalan lokal di CPU untuk mengambil **Top-5 kandidat Master SKU** (*Recall@5 = 100%*).<br>2. **`Text Generation`** (klien terpadu prioritas HF Inference API `Qwen/Qwen2.5-7B-Instruct` dengan *fallback* otomatis ke `Gemini:gemini-3.5-flash-lite`) untuk menjalankan **Agentic Normalize-and-Retry Loop** dan verifikasi ketat 4 atribut (*brand, varian, gramasi, UoM*) serta *anti-hallucination guard*. |
| **3. Live Demo — Tab 1 (Single SKU & Agent Trace)** | 02:30 – 04:45 | 2m 15s | **Gradio App — Tab 1** (`http://127.0.0.1:7860` atau HF Spaces) | Lakukan **3 skenario klik langsung** dari daftar *Examples* di Tab 1:<br>1. **Kasus Singkatan Ekstrem (`FF SKM PTH KLG 370G`)**: Jalankan dulu dengan mode *Baseline 2 (HF Embedding Only)* → tunjukkan hasilnya salah pilih `SKU-0074`. Lalu ganti ke *Proposed: Hybrid Agentic RAG* → sorot *Agentic Normalize-and-Retry = Ya* di JSON Trace dan hasil tepat **`SKU-0073` (`AUTO_MATCH`)**.<br>2. **Kasus *Hard Negative* UoM (`INDOMIE GORENG ORI 85G 1 DUS ISI 40`)**: Jalankan dengan *Hybrid Agentic RAG* → tunjukkan Verifier membaca atribut `uom_match` dan memetakan tepat ke **Karton (Isi 40)** bukan Pcs.<br>3. **Kasus *Out-of-Catalog* (`Teh Botol Sosro Tawar 1.5L`)**: Jalankan sekilas di *HF Embedding Only* (skor tinggi palsu `0.9154` → salah match!), lalu di *Hybrid Agentic RAG* → sistem menolak tegas sebagai **`NO_MATCH`** dengan *reasoning* jelas bahwa varian Tawar 1.5L tidak ada di katalog. |
| **4. Live Demo — Tab 2 (Batch Commercial ETL)** | 04:45 – 05:45 | 1m 00s | **Gradio App — Tab 2** | Jelaskan simulasi *pipeline* ETL harian: klik **Load Sample Distributor CSV (25 Baris)** → uncheck atau biarkan mode *Agentic* (tip: untuk demo super cepat < 3 detik gunakan mode cepat atau siapkan 1 kali *run* Agentic pada sampel kecil) → klik **Proses Batch Mapping** → tunjukkan kartu KPI (`% AUTO_MATCH`, `% NEED_REVIEW`, `% NO_MATCH`), tabel hasil lengkap dengan kolom `reasoning`, dan tombol **Download Hasil CSV Terstandar** yang siap masuk *Data Warehouse*. |
| **5. Evaluasi S2, Error Analysis, & Penutup** | 05:45 – 07:30 | 1m 45s | **Gradio App — Tab 3** → **Slide 6 & Slide 7** *(opsional tunjukkan sekilas `notebooks/benchmark_evaluation.ipynb`)* | Buka Tab 3 untuk memperlihatkan tabel & grafik hasil benchmark aktual **100 kasus uji berlabel**:<br>- **Fuzzy Matching:** `39,00%` Exact Match<br>- **HF Embedding Only:** `76,00%` Exact Match (OOC Rejection `0,00%`)<br>- **Hybrid Agentic RAG:** **`98,00%` Exact Match**, **`98,21%` Macro F1**, **`100,00%` OOC Rejection**, **`100,00%` UoM Mismatch**, dengan *Agentic Retry Rate* `38,0%`.<br>Pindah ke Slide 6–7: sampaikan secara objektif 2 sisa error (`EVAL-005` & `EVAL-034`) serta *trade-off latency* (`1,86s/SKU`) yang di produksi diselesaikan dengan **3-Tier Routing ETL**. Sebutkan link GitHub & HF Spaces, lalu tutup dengan salam. |

---

## Panduan Cepat Pemilihan Mode pada Tab 2 Saat Rekaman
- Jika ingin mendemonstrasikan **kecepatan *batch* tanpa jeda panjang** pada 25 baris:
  - **Opsi A (Direkomendasikan saat rekaman *one-take*):** Jalankan Tab 1 dengan **Hybrid Agentic RAG** penuh (3 kasus kunci, ~2 detik/kasus), lalu di Tab 2 centang **Hybrid Agentic RAG** bila waktu cukup (~45 detik, sambil menjelaskan arsitektur *Tiered Routing* dan *progress bar* berjalan) **atau** uncheck untuk menunjukkan kecepatan **HF Embedding Only** (< 1 detik untuk 25 baris) sambil menekankan bahwa di produksi *Agentic* hanya dipanggil pada baris ambigu.
  - **Opsi B (Edit tipis):** Rekam Tab 2 dengan *Hybrid Agentic RAG* lalu percepat 4× pada bagian *progress bar* agar penonton tetap melihat hasil *reasoning* lengkap pada 25 baris dalam 10 detik.

---

## Checklist Teknis Pra-Rekaman (Wajib Dicek 15 Menit Sebelum Record)
- [ ] **Cek `.env` / Repository Secrets:** Pastikan `GEMINI_API_KEY` (dan opsional `HF_TOKEN`) aktif dan kuota harian aman.
- [ ] **Warm-up Aplikasi:** Jalankan `.venv\Scripts\python.exe app.py` (atau buka URL Hugging Face Spaces agar *awake*), lalu tes 1 kali klik di Tab 1 agar model `intfloat/multilingual-e5-small` sudah termuat di memori.
- [ ] **Verifikasi Tab 3:** Buka Tab 3 sekali untuk memastikan `data/benchmark_results.json` dan grafik 3 metode muncul sempurna.
- [ ] **Resolusi & Zoom Layar:** Set layar ke **1920×1080 (1080p)** dengan zoom browser **110%–125%** agar teks tabel kandidat dan JSON *Agent Trace* terbaca tajam oleh dosen.
- [ ] **Audio & Lingkungan:** Tes rekaman suara 10 detik (OBS Studio / Loom / PowerPoint Screen Recording), matikan notifikasi Windows/WhatsApp (*Do Not Disturb*).
- [ ] **Timer & Tab Browser:** Siapkan timer **7 menit 30 detik** di HP, dan buka hanya 3 tab rapi: (1) Slide Presentasi, (2) Gradio App, (3) GitHub Repo / Notebook.
