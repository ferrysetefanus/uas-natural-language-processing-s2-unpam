# Dataset Dokumentasi & Sitasi

Dataset pada proyek ini diadaptasi dari nomenklatur produk FMCG/F&B retail & grosir Indonesia (mengacu pada *Comprehensive Dataset of Indonesian Wholesale Grocery E-Commerce*, Mendeley Data, serta katalog produk FMCG minimarket/supermarket Indonesia di Kaggle & Hugging Face) untuk menjaga keamanan data internal perusahaan sekaligus memastikan *reproducibility* akademik.

## File Dataset
1. **`master_sku.csv` (180 SKU)**
   - Katalog Master SKU bersih across 8 kategori: Mi Instan, Minuman RTD, Susu & Dairy, Biskuit & Wafer, Snack, Kopi & Teh, Minyak & Bahan Pokok, Saus & Bumbu.
   - Kolom: `sku_id`, `brand`, `category`, `product_name`, `variant`, `size`, `uom`, `full_name`.
   - Sengaja mencakup pasangan *hard negatives* (perbedaan gramasi, varian rasa, dan satuan `Pcs` vs `Pack` vs `Karton`).

2. **`eval_dirty_sku.csv` (100 kasus uji berlabel *ground truth*)**
   - Terdistribusi merata (20 kasus per kategori) pada 5 tantangan nyata Data Engineering komersil:
     - `typo_abbreviation`
     - `word_order_mixed_lang`
     - `hard_negative_size_variant`
     - `uom_mismatch`
     - `out_of_catalog` (`NO_MATCH`)

3. **`sample_batch_distributor.csv` (25 baris sell-out distributor)**
   - Simulasi file laporan penjualan kotor dari distributor untuk demo *batch upload* di Tab 2 Gradio App.

## Reproduksi Dataset
```bash
python data/build_dataset.py
```
