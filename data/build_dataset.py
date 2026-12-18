"""Build curated Indonesian FMCG/F&B Master SKU catalog and Dirty Evaluation Set.

Adapted from Indonesian wholesale grocery & retail FMCG nomenclature
(cf. Comprehensive Dataset of Indonesian Wholesale Grocery E-Commerce &
Indonesian FMCG retail catalogs) for Entity Resolution / SKU Standardization
benchmarking.
"""

from __future__ import annotations

import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent


def build_master_skus() -> list[dict[str, str]]:
    """Return 180+ structured Indonesian FMCG/F&B Master SKUs with deliberate
    size, variant, and UoM (Pcs / Pack / Karton) pairs for hard-negative testing.
    """
    rows: list[dict[str, str]] = []
    idx = 1

    def add(brand: str, category: str, product: str, variant: str, size: str, uom: str) -> None:
        nonlocal idx
        sku_id = f"SKU-{idx:04d}"
        full_name = f"{brand} {product} {variant} {size} {uom}".replace("  ", " ").strip()
        rows.append(
            {
                "sku_id": sku_id,
                "brand": brand,
                "category": category,
                "product_name": product,
                "variant": variant,
                "size": size,
                "uom": uom,
                "full_name": full_name,
            }
        )
        idx += 1

    # 1. Mi Instan (26 SKUs)
    add("Indomie", "Mi Instan", "Mi Goreng", "Original", "85g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Goreng", "Original", "85g", "Pack (Isi 5)")
    add("Indomie", "Mi Instan", "Mi Goreng", "Original", "85g", "Karton (Isi 40)")
    add("Indomie", "Mi Instan", "Mi Goreng", "Jumbo", "129g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Goreng", "Jumbo", "129g", "Karton (Isi 24)")
    add("Indomie", "Mi Instan", "Mi Goreng", "Rendang", "91g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Goreng", "Rendang", "91g", "Karton (Isi 40)")
    add("Indomie", "Mi Instan", "Mi Goreng", "Aceh", "90g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Goreng", "Pedas", "79g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Kuah", "Soto Mie", "70g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Kuah", "Soto Mie", "70g", "Pack (Isi 5)")
    add("Indomie", "Mi Instan", "Mi Kuah", "Soto Mie", "70g", "Karton (Isi 40)")
    add("Indomie", "Mi Instan", "Mi Kuah", "Ayam Bawang", "69g", "Pcs")
    add("Indomie", "Mi Instan", "Mi Kuah", "Ayam Bawang", "69g", "Karton (Isi 40)")
    add("Indomie", "Mi Instan", "Mi Kuah", "Kari Ayam", "72g", "Pcs")
    add("Mie Sedaap", "Mi Instan", "Mi Goreng", "Original", "90g", "Pcs")
    add("Mie Sedaap", "Mi Instan", "Mi Goreng", "Original", "90g", "Pack (Isi 5)")
    add("Mie Sedaap", "Mi Instan", "Mi Goreng", "Original", "90g", "Karton (Isi 40)")
    add("Mie Sedaap", "Mi Instan", "Mi Goreng", "Korean Spicy Chicken", "87g", "Pcs")
    add("Mie Sedaap", "Mi Instan", "Mi Kuah", "Soto", "75g", "Pcs")
    add("Mie Sedaap", "Mi Instan", "Mi Kuah", "Soto", "75g", "Karton (Isi 40)")
    add("Mie Sedaap", "Mi Instan", "Mi Kuah", "Ayam Bawang", "70g", "Pcs")
    add("Pop Mie", "Mi Instan", "Mi Cup", "Ayam", "75g", "Pcs")
    add("Pop Mie", "Mi Instan", "Mi Cup", "Ayam", "75g", "Karton (Isi 24)")
    add("Pop Mie", "Mi Instan", "Mi Cup", "Baso", "75g", "Pcs")
    add("Pop Mie", "Mi Instan", "Mi Cup", "Pedas Dower", "75g", "Pcs")

    # 2. Minuman RTD (30 SKUs)
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Original", "250ml", "Pcs")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Original", "250ml", "Karton (Isi 24)")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Original", "350ml", "Pcs")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Original", "450ml", "Pcs")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Original", "450ml", "Karton (Isi 12)")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Original", "1L", "Pcs")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Less Sugar", "350ml", "Pcs")
    add("Teh Botol Sosro", "Minuman RTD", "Teh Melati", "Tawar", "350ml", "Pcs")
    add("Teh Pucuk Harum", "Minuman RTD", "Teh Melati", "Original", "350ml", "Pcs")
    add("Teh Pucuk Harum", "Minuman RTD", "Teh Melati", "Original", "350ml", "Karton (Isi 24)")
    add("Teh Pucuk Harum", "Minuman RTD", "Teh Melati", "Original", "500ml", "Pcs")
    add("Teh Pucuk Harum", "Minuman RTD", "Teh Melati", "Original", "1.3L", "Pcs")
    add("Teh Pucuk Harum", "Minuman RTD", "Teh Melati", "Less Sugar", "350ml", "Pcs")
    add("Aqua", "Minuman RTD", "Air Mineral", "Original", "330ml", "Pcs")
    add("Aqua", "Minuman RTD", "Air Mineral", "Original", "600ml", "Pcs")
    add("Aqua", "Minuman RTD", "Air Mineral", "Original", "600ml", "Karton (Isi 24)")
    add("Aqua", "Minuman RTD", "Air Mineral", "Original", "1500ml", "Pcs")
    add("Aqua", "Minuman RTD", "Air Mineral", "Original", "1500ml", "Karton (Isi 12)")
    add("Le Minerale", "Minuman RTD", "Air Mineral", "Original", "330ml", "Pcs")
    add("Le Minerale", "Minuman RTD", "Air Mineral", "Original", "600ml", "Pcs")
    add("Le Minerale", "Minuman RTD", "Air Mineral", "Original", "600ml", "Karton (Isi 24)")
    add("Le Minerale", "Minuman RTD", "Air Mineral", "Original", "1500ml", "Pcs")
    add("Pocari Sweat", "Minuman RTD", "Minuman Isotonik", "Original", "350ml", "Pcs")
    add("Pocari Sweat", "Minuman RTD", "Minuman Isotonik", "Original", "500ml", "Pcs")
    add("Pocari Sweat", "Minuman RTD", "Minuman Isotonik", "Original", "500ml", "Karton (Isi 24)")
    add("Pocari Sweat", "Minuman RTD", "Minuman Isotonik", "Original", "900ml", "Pcs")
    add("Pocari Sweat", "Minuman RTD", "Minuman Isotonik", "Original", "2L", "Pcs")
    add("Floridina", "Minuman RTD", "Minuman Jeruk", "Orange", "350ml", "Pcs")
    add("Floridina", "Minuman RTD", "Minuman Jeruk", "Orange", "350ml", "Karton (Isi 12)")
    add("Floridina", "Minuman RTD", "Minuman Jeruk", "Coco", "350ml", "Pcs")

    # 3. Susu & Dairy (24 SKUs)
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Full Cream", "200ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Full Cream", "250ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Full Cream", "250ml", "Karton (Isi 24)")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Full Cream", "1000ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Full Cream", "1000ml", "Karton (Isi 12)")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Cokelat", "200ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Cokelat", "250ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Cokelat", "250ml", "Pack (Isi 6)")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Cokelat", "250ml", "Karton (Isi 24)")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Cokelat", "1000ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Stroberi", "250ml", "Pcs")
    add("Ultra Milk", "Susu & Dairy", "Susu UHT", "Taro", "250ml", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Susu UHT", "Full Cream", "225ml", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Susu UHT", "Full Cream", "946ml", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Susu UHT", "Cokelat", "225ml", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Susu UHT", "Cokelat", "946ml", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Kental Manis", "Putih Kaleng", "370g", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Kental Manis", "Cokelat Kaleng", "370g", "Pcs")
    add("Frisian Flag", "Susu & Dairy", "Kental Manis", "Putih Pouch", "545g", "Pcs")
    add("Bear Brand", "Susu & Dairy", "Susu Steril", "Original Kaleng", "189ml", "Pcs")
    add("Bear Brand", "Susu & Dairy", "Susu Steril", "Original Kaleng", "189ml", "Karton (Isi 30)")
    add("Dancow", "Susu & Dairy", "Susu Bubuk", "Fortigro Full Cream", "400g", "Pcs")
    add("Dancow", "Susu & Dairy", "Susu Bubuk", "Fortigro Full Cream", "800g", "Pcs")
    add("Dancow", "Susu & Dairy", "Susu Bubuk", "Fortigro Cokelat", "400g", "Pcs")

    # 4. Biskuit & Wafer (24 SKUs)
    add("Oreo", "Biskuit & Wafer", "Biskuit Sandwich", "Vanilla", "66.5g", "Pcs")
    add("Oreo", "Biskuit & Wafer", "Biskuit Sandwich", "Vanilla", "119.6g", "Pcs")
    add("Oreo", "Biskuit & Wafer", "Biskuit Sandwich", "Vanilla", "133g", "Pcs")
    add("Oreo", "Biskuit & Wafer", "Biskuit Sandwich", "Cokelat", "119.6g", "Pcs")
    add("Oreo", "Biskuit & Wafer", "Biskuit Sandwich", "Cokelat", "133g", "Pcs")
    add("Oreo", "Biskuit & Wafer", "Biskuit Sandwich", "Stroberi", "119.6g", "Pcs")
    add("Roma", "Biskuit & Wafer", "Biskuit Kelapa", "Original", "300g", "Pcs")
    add("Roma", "Biskuit & Wafer", "Biskuit Kelapa", "Original", "300g", "Karton (Isi 12)")
    add("Roma", "Biskuit & Wafer", "Malkist", "Crackers", "105g", "Pcs")
    add("Roma", "Biskuit & Wafer", "Malkist", "Abon", "105g", "Pcs")
    add("Roma", "Biskuit & Wafer", "Malkist", "Keju Manis", "115g", "Pcs")
    add("Roma", "Biskuit & Wafer", "Sari Gandum", "Peanut Butter", "115g", "Pcs")
    add("Roma", "Biskuit & Wafer", "Sari Gandum", "Cokelat", "115g", "Pcs")
    add("Beng-Beng", "Biskuit & Wafer", "Wafer Cokelat", "Regular", "25g", "Pcs")
    add("Beng-Beng", "Biskuit & Wafer", "Wafer Cokelat", "Regular", "25g", "Box (Isi 17)")
    add("Beng-Beng", "Biskuit & Wafer", "Wafer Cokelat", "Maxx", "32g", "Pcs")
    add("Beng-Beng", "Biskuit & Wafer", "Wafer Cokelat", "Share It", "95g", "Pack (Isi 10)")
    add("Tango", "Biskuit & Wafer", "Wafer", "Cokelat", "110g", "Pcs")
    add("Tango", "Biskuit & Wafer", "Wafer", "Cokelat", "176g", "Pcs")
    add("Tango", "Biskuit & Wafer", "Wafer", "Vanilla", "110g", "Pcs")
    add("Tango", "Biskuit & Wafer", "Wafer", "Vanilla", "176g", "Pcs")
    add("Nabati", "Biskuit & Wafer", "Richeese Wafer", "Keju", "50g", "Pcs")
    add("Nabati", "Biskuit & Wafer", "Richeese Wafer", "Keju", "122g", "Pcs")
    add("Nabati", "Biskuit & Wafer", "Richoco Wafer", "Cokelat", "122g", "Pcs")

    # 5. Snack (20 SKUs)
    add("Chitato", "Snack", "Keripik Kentang", "Sapi Panggang", "68g", "Pcs")
    add("Chitato", "Snack", "Keripik Kentang", "Sapi Panggang", "168g", "Pcs")
    add("Chitato", "Snack", "Keripik Kentang", "Sapi Panggang", "68g", "Karton (Isi 30)")
    add("Chitato", "Snack", "Keripik Kentang", "Keju Supreme", "68g", "Pcs")
    add("Chitato", "Snack", "Keripik Kentang", "Ayam Barbeque", "68g", "Pcs")
    add("Chitato", "Snack", "Keripik Kentang", "Mi Goreng", "68g", "Pcs")
    add("Chitato Lite", "Snack", "Keripik Kentang", "Nori Seaweed", "68g", "Pcs")
    add("Chitato Lite", "Snack", "Keripik Kentang", "Nori Seaweed", "120g", "Pcs")
    add("Qtela", "Snack", "Keripik Singkong", "Original", "60g", "Pcs")
    add("Qtela", "Snack", "Keripik Singkong", "Original", "180g", "Pcs")
    add("Qtela", "Snack", "Keripik Singkong", "Barbeque", "60g", "Pcs")
    add("Qtela", "Snack", "Keripik Singkong", "Barbeque", "180g", "Pcs")
    add("Qtela", "Snack", "Keripik Singkong", "Balado", "180g", "Pcs")
    add("Qtela", "Snack", "Keripik Tempe", "Original", "55g", "Pcs")
    add("Taro", "Snack", "Snack Net", "Seaweed", "32g", "Pcs")
    add("Taro", "Snack", "Snack Net", "Seaweed", "65g", "Pcs")
    add("Taro", "Snack", "Snack Net", "Potato Barbeque", "65g", "Pcs")
    add("Garuda", "Snack", "Kacang Kulit", "Original", "180g", "Pcs")
    add("Garuda", "Snack", "Kacang Kulit", "Original", "375g", "Pcs")
    add("Garuda", "Snack", "Kacang Atom", "Original", "130g", "Pcs")

    # 6. Kopi & Teh Seduh (20 SKUs)
    add("Kapal Api", "Kopi & Teh", "Kopi Bubuk", "Special", "65g", "Pcs")
    add("Kapal Api", "Kopi & Teh", "Kopi Bubuk", "Special", "165g", "Pcs")
    add("Kapal Api", "Kopi & Teh", "Kopi Bubuk", "Special", "380g", "Pcs")
    add("Kapal Api", "Kopi & Teh", "Kopi Bubuk", "Special Mix", "24g", "Pack (Isi 10)")
    add("Kapal Api", "Kopi & Teh", "Kopi Bubuk", "Special Mix", "24g", "Karton (Isi 120)")
    add("Good Day", "Kopi & Teh", "Kopi Instan", "Mocacinno", "20g", "Pack (Isi 10)")
    add("Good Day", "Kopi & Teh", "Kopi Instan", "Cappuccino", "25g", "Pack (Isi 10)")
    add("Good Day", "Kopi & Teh", "Kopi Instan", "Vanilla Latte", "20g", "Pack (Isi 10)")
    add("Luwak", "Kopi & Teh", "White Koffie", "Original", "20g", "Pack (Isi 10)")
    add("Luwak", "Kopi & Teh", "White Koffie", "Less Sugar", "20g", "Pack (Isi 10)")
    add("Nescafe", "Kopi & Teh", "Kopi Instan", "Classic Jar", "100g", "Pcs")
    add("Nescafe", "Kopi & Teh", "Kopi Instan", "Classic Refill", "100g", "Pcs")
    add("Nescafe", "Kopi & Teh", "Kopi RTD", "Original Kaleng", "220ml", "Pcs")
    add("Nescafe", "Kopi & Teh", "Kopi RTD", "Latte Kaleng", "220ml", "Pcs")
    add("Nescafe", "Kopi & Teh", "Kopi RTD", "Caramel Macchiato Kaleng", "220ml", "Pcs")
    add("SariWangi", "Kopi & Teh", "Teh Celup", "Asli", "25 Kantong", "Box")
    add("SariWangi", "Kopi & Teh", "Teh Celup", "Asli", "50 Kantong", "Box")
    add("SariWangi", "Kopi & Teh", "Teh Celup", "Melati", "25 Kantong", "Box")
    add("Sosro", "Kopi & Teh", "Teh Celup", "Black Tea", "30 Kantong", "Box")
    add("Tong Tji", "Kopi & Teh", "Teh Celup", "Jasmine", "25 Kantong", "Box")

    # 7. Minyak & Bahan Pokok (18 SKUs)
    add("Bimoli", "Minyak & Bahan Pokok", "Minyak Goreng", "Klasik Pouch", "1L", "Pcs")
    add("Bimoli", "Minyak & Bahan Pokok", "Minyak Goreng", "Klasik Pouch", "2L", "Pcs")
    add("Bimoli", "Minyak & Bahan Pokok", "Minyak Goreng", "Klasik Pouch", "2L", "Karton (Isi 6)")
    add("Bimoli", "Minyak & Bahan Pokok", "Minyak Goreng", "Spesial Pouch", "2L", "Pcs")
    add("Tropical", "Minyak & Bahan Pokok", "Minyak Goreng", "Botol", "1L", "Pcs")
    add("Tropical", "Minyak & Bahan Pokok", "Minyak Goreng", "Botol", "2L", "Pcs")
    add("Tropical", "Minyak & Bahan Pokok", "Minyak Goreng", "Pouch", "2L", "Pcs")
    add("SunCo", "Minyak & Bahan Pokok", "Minyak Goreng", "Pouch", "1L", "Pcs")
    add("SunCo", "Minyak & Bahan Pokok", "Minyak Goreng", "Pouch", "2L", "Pcs")
    add("Gulaku", "Minyak & Bahan Pokok", "Gula Pasir", "Putih Premium", "1kg", "Pcs")
    add("Gulaku", "Minyak & Bahan Pokok", "Gula Pasir", "Tebu Kuning", "1kg", "Pcs")
    add("Gulaku", "Minyak & Bahan Pokok", "Gula Pasir", "Putih Premium", "500g", "Pcs")
    add("Segitiga Biru", "Minyak & Bahan Pokok", "Tepung Terigu", "Serbaguna", "500g", "Pcs")
    add("Segitiga Biru", "Minyak & Bahan Pokok", "Tepung Terigu", "Serbaguna", "1kg", "Pcs")
    add("Segitiga Biru", "Minyak & Bahan Pokok", "Tepung Terigu", "Serbaguna", "1kg", "Karton (Isi 12)")
    add("Cakra Kembar", "Minyak & Bahan Pokok", "Tepung Terigu", "Protein Tinggi", "1kg", "Pcs")
    add("Blue Band", "Minyak & Bahan Pokok", "Margarin", "Serbaguna Sachet", "200g", "Pcs")
    add("Blue Band", "Minyak & Bahan Pokok", "Margarin", "Cake & Cookie Sachet", "200g", "Pcs")

    # 8. Saus, Kecap & Bumbu (18 SKUs)
    add("Bango", "Saus & Bumbu", "Kecap Manis", "Refill Pouch", "210ml", "Pcs")
    add("Bango", "Saus & Bumbu", "Kecap Manis", "Refill Pouch", "520ml", "Pcs")
    add("Bango", "Saus & Bumbu", "Kecap Manis", "Refill Pouch", "520ml", "Karton (Isi 12)")
    add("Bango", "Saus & Bumbu", "Kecap Manis", "Refill Pouch", "735ml", "Pcs")
    add("Bango", "Saus & Bumbu", "Kecap Manis", "Botol", "275ml", "Pcs")
    add("Bango", "Saus & Bumbu", "Kecap Manis", "Light Pouch", "520ml", "Pcs")
    add("ABC", "Saus & Bumbu", "Kecap Manis", "Refill Pouch", "520ml", "Pcs")
    add("ABC", "Saus & Bumbu", "Saus Sambal", "Asli Botol", "135ml", "Pcs")
    add("ABC", "Saus & Bumbu", "Saus Sambal", "Asli Botol", "335ml", "Pcs")
    add("ABC", "Saus & Bumbu", "Saus Sambal", "Extra Pedas Botol", "135ml", "Pcs")
    add("ABC", "Saus & Bumbu", "Saus Sambal", "Extra Pedas Botol", "335ml", "Pcs")
    add("ABC", "Saus & Bumbu", "Saus Tomat", "Botol", "335ml", "Pcs")
    add("Royco", "Saus & Bumbu", "Kaldu Bubuk", "Rasa Ayam", "100g", "Pcs")
    add("Royco", "Saus & Bumbu", "Kaldu Bubuk", "Rasa Ayam", "230g", "Pcs")
    add("Royco", "Saus & Bumbu", "Kaldu Bubuk", "Rasa Sapi", "100g", "Pcs")
    add("Royco", "Saus & Bumbu", "Kaldu Bubuk", "Rasa Sapi", "230g", "Pcs")
    add("Masako", "Saus & Bumbu", "Kaldu Bubuk", "Rasa Ayam", "100g", "Pcs")
    add("Masako", "Saus & Bumbu", "Kaldu Bubuk", "Rasa Sapi", "100g", "Pcs")

    return rows


def find_sku(master: list[dict[str, str]], **criteria: str) -> str:
    matches = [
        row["sku_id"]
        for row in master
        if all(row[k].lower() == v.lower() for k, v in criteria.items())
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected 1 match for {criteria}, got {len(matches)}: {matches}")
    return matches[0]


def build_eval_set(master: list[dict[str, str]]) -> list[dict[str, str]]:
    """Build 100 labeled dirty SKU evaluation cases (20 per category)."""
    f = lambda **kw: find_sku(master, **kw)
    cases: list[tuple[str, str, str, str]] = [
        # --- 1. typo_abbreviation (20 cases) ---
        ("INDMIE GRG ORI 85GR", f(brand="Indomie", product_name="Mi Goreng", variant="Original", size="85g", uom="Pcs"), "typo_abbreviation", "Singkatan nama & gramasi"),
        ("INDMIE STO MIE 70G", f(brand="Indomie", product_name="Mi Kuah", variant="Soto Mie", size="70g", uom="Pcs"), "typo_abbreviation", "Singkatan soto mie"),
        ("MIE SDP GRG ORI 90GR", f(brand="Mie Sedaap", product_name="Mi Goreng", variant="Original", size="90g", uom="Pcs"), "typo_abbreviation", "Singkatan Mie Sedaap"),
        ("TH BTL SSR ORI 350ML", f(brand="Teh Botol Sosro", variant="Original", size="350ml", uom="Pcs"), "typo_abbreviation", "Singkatan konsonan distributor"),
        ("TH PCK HRM 350ML", f(brand="Teh Pucuk Harum", variant="Original", size="350ml", uom="Pcs"), "typo_abbreviation", "Singkatan Teh Pucuk Harum"),
        ("PCR SWT 500ML BTL", f(brand="Pocari Sweat", size="500ml", uom="Pcs"), "typo_abbreviation", "Singkatan Pocari Sweat"),
        ("ULT MLK CKL 250ML", f(brand="Ultra Milk", variant="Cokelat", size="250ml", uom="Pcs"), "typo_abbreviation", "Singkatan Ultra Milk Cokelat"),
        ("FF SKM PTH KLG 370G", f(brand="Frisian Flag", product_name="Kental Manis", variant="Putih Kaleng", size="370g"), "typo_abbreviation", "Singkatan FF SKM"),
        ("BR BRND 189ML KLG", f(brand="Bear Brand", size="189ml", uom="Pcs"), "typo_abbreviation", "Singkatan Bear Brand"),
        ("RM BSK KLP 300GR", f(brand="Roma", product_name="Biskuit Kelapa", size="300g", uom="Pcs"), "typo_abbreviation", "Singkatan Roma Biskuit Kelapa"),
        ("BNGBNG REG 25G", f(brand="Beng-Beng", variant="Regular", size="25g", uom="Pcs"), "typo_abbreviation", "Typo tanpa spasi Beng-Beng"),
        ("TNG WFR CKL 110G", f(brand="Tango", variant="Cokelat", size="110g"), "typo_abbreviation", "Singkatan Tango Wafer"),
        ("CHTT SP PNGG 68GR", f(brand="Chitato", variant="Sapi Panggang", size="68g", uom="Pcs"), "typo_abbreviation", "Singkatan Chitato Sapi Panggang"),
        ("QTL SNGK BBQ 180G", f(brand="Qtela", variant="Barbeque", size="180g"), "typo_abbreviation", "Singkatan Qtela Barbeque"),
        ("KPL API SPC 165GR", f(brand="Kapal Api", variant="Special", size="165g"), "typo_abbreviation", "Singkatan Kapal Api"),
        ("BML MNYK GRG KLSK 2L PCH", f(brand="Bimoli", variant="Klasik Pouch", size="2L", uom="Pcs"), "typo_abbreviation", "Singkatan Bimoli 2L"),
        ("SGTGA BRU TRG 1KG", f(brand="Segitiga Biru", size="1kg", uom="Pcs"), "typo_abbreviation", "Typo Segitiga Biru"),
        ("KCP BNG RFL 520ML", f(brand="Bango", variant="Refill Pouch", size="520ml", uom="Pcs"), "typo_abbreviation", "Singkatan Kecap Bango"),
        ("ABC SMBL XTRA PDS 335ML", f(brand="ABC", product_name="Saus Sambal", variant="Extra Pedas Botol", size="335ml"), "typo_abbreviation", "Singkatan ABC Extra Pedas"),
        ("RYC KLD AYM 230GR", f(brand="Royco", variant="Rasa Ayam", size="230g"), "typo_abbreviation", "Singkatan Royco Ayam"),

        # --- 2. word_order_mixed_lang (20 cases) ---
        ("Original Fried Noodle Indomie 85gr", f(brand="Indomie", product_name="Mi Goreng", variant="Original", size="85g", uom="Pcs"), "word_order_mixed_lang", "Bahasa Inggris + urutan acak"),
        ("85g Indomie Goreng Rendang -> wait 91g Rendang Fried Noodle Indomie", f(brand="Indomie", product_name="Mi Goreng", variant="Rendang", size="91g", uom="Pcs"), "word_order_mixed_lang", "Urutan acak bahasa Inggris"),
        ("Chicken Onion Soup Noodle Indomie 69g", f(brand="Indomie", product_name="Mi Kuah", variant="Ayam Bawang", size="69g", uom="Pcs"), "word_order_mixed_lang", "Terjemahan Ayam Bawang"),
        ("450ml Jasmine Tea Sosro Original Bottle", f(brand="Teh Botol Sosro", variant="Original", size="450ml", uom="Pcs"), "word_order_mixed_lang", "Urutan ukuran di depan + EN"),
        ("Less Sugar 350ml Teh Pucuk Harum", f(brand="Teh Pucuk Harum", variant="Less Sugar", size="350ml", uom="Pcs"), "word_order_mixed_lang", "Varian di depan"),
        ("Mineral Water 600ml Aqua", f(brand="Aqua", size="600ml", uom="Pcs"), "word_order_mixed_lang", "EN Mineral Water"),
        ("Isotonic Drink 900ml Pocari Sweat", f(brand="Pocari Sweat", size="900ml"), "word_order_mixed_lang", "EN Isotonic Drink"),
        ("250ml Chocolate UHT Milk Ultra", f(brand="Ultra Milk", variant="Cokelat", size="250ml", uom="Pcs"), "word_order_mixed_lang", "EN Chocolate Milk urutan terbalik"),
        ("1000ml Full Cream Ultra Milk UHT", f(brand="Ultra Milk", variant="Full Cream", size="1000ml", uom="Pcs"), "word_order_mixed_lang", "Ukuran di depan"),
        ("Sweetened Condensed Milk Chocolate 370g Can Frisian Flag", f(brand="Frisian Flag", product_name="Kental Manis", variant="Cokelat Kaleng", size="370g"), "word_order_mixed_lang", "EN Condensed Milk"),
        ("133g Vanilla Sandwich Biscuit Oreo", f(brand="Oreo", variant="Vanilla", size="133g"), "word_order_mixed_lang", "Urutan terbalik + EN"),
        ("Coconut Biscuit 300gr Roma", f(brand="Roma", product_name="Biskuit Kelapa", size="300g", uom="Pcs"), "word_order_mixed_lang", "EN Coconut Biscuit"),
        ("Cheese Wafer Richeese Nabati 122g", f(brand="Nabati", product_name="Richeese Wafer", variant="Keju", size="122g"), "word_order_mixed_lang", "EN Cheese Wafer"),
        ("Beef BBQ Potato Chips 68g Chitato", f(brand="Chitato", variant="Sapi Panggang", size="68g", uom="Pcs"), "word_order_mixed_lang", "EN Potato Chips"),
        ("Seaweed Potato Chips 120g Chitato Lite", f(brand="Chitato Lite", variant="Nori Seaweed", size="120g"), "word_order_mixed_lang", "EN + ukuran di depan"),
        ("Classic Instant Coffee Jar 100gr Nescafe", f(brand="Nescafe", variant="Classic Jar", size="100g"), "word_order_mixed_lang", "EN Instant Coffee"),
        ("Cooking Oil 2L Bottle Tropical", f(brand="Tropical", variant="Botol", size="2L"), "word_order_mixed_lang", "EN Cooking Oil Bottle"),
        ("White Sugar Premium 1kg Gulaku", f(brand="Gulaku", variant="Putih Premium", size="1kg"), "word_order_mixed_lang", "EN White Sugar"),
        ("Sweet Soy Sauce 275ml Bottle Bango", f(brand="Bango", variant="Botol", size="275ml"), "word_order_mixed_lang", "EN Sweet Soy Sauce"),
        ("Beef Seasoning Powder 100g Royco", f(brand="Royco", variant="Rasa Sapi", size="100g"), "word_order_mixed_lang", "EN Beef Seasoning"),

        # --- 3. hard_negative_size_variant (20 cases) ---
        ("Indomie Goreng Jumbo 129g", f(brand="Indomie", product_name="Mi Goreng", variant="Jumbo", size="129g", uom="Pcs"), "hard_negative_size_variant", "Bedakan Jumbo 129g vs Ori 85g"),
        ("Teh Botol Sosro Original 250ml Kotak", f(brand="Teh Botol Sosro", variant="Original", size="250ml", uom="Pcs"), "hard_negative_size_variant", "Bedakan 250ml vs 350ml/450ml/1L"),
        ("Teh Botol Sosro Tawar 350ml", f(brand="Teh Botol Sosro", variant="Tawar", size="350ml", uom="Pcs"), "hard_negative_size_variant", "Bedakan Tawar vs Less Sugar vs Original"),
        ("Teh Pucuk Harum 1.3 Liter", f(brand="Teh Pucuk Harum", variant="Original", size="1.3L", uom="Pcs"), "hard_negative_size_variant", "Bedakan 1.3L vs 350ml/500ml"),
        ("Aqua Botol 1500ml Satuan", f(brand="Aqua", size="1500ml", uom="Pcs"), "hard_negative_size_variant", "Bedakan 1500ml vs 600ml/330ml"),
        ("Le Minerale 330ml Botol", f(brand="Le Minerale", size="330ml", uom="Pcs"), "hard_negative_size_variant", "Bedakan 330ml vs 600ml/1500ml"),
        ("Pocari Sweat 2000ml / 2L", f(brand="Pocari Sweat", size="2L", uom="Pcs"), "hard_negative_size_variant", "Bedakan 2L vs 900ml/500ml"),
        ("Floridina Coco 350ml", f(brand="Floridina", variant="Coco", size="350ml", uom="Pcs"), "hard_negative_size_variant", "Bedakan Coco vs Orange"),
        ("Ultra Milk Full Cream 200ml", f(brand="Ultra Milk", variant="Full Cream", size="200ml", uom="Pcs"), "hard_negative_size_variant", "Bedakan 200ml vs 250ml"),
        ("Dancow Fortigro Full Cream 800gr", f(brand="Dancow", variant="Fortigro Full Cream", size="800g"), "hard_negative_size_variant", "Bedakan 800g vs 400g"),
        ("Oreo Cokelat 119.6g", f(brand="Oreo", variant="Cokelat", size="119.6g"), "hard_negative_size_variant", "Bedakan 119.6g vs 133g & Cokelat vs Vanilla"),
        ("Tango Wafer Vanilla 176g", f(brand="Tango", variant="Vanilla", size="176g"), "hard_negative_size_variant", "Bedakan 176g vs 110g & Vanilla vs Cokelat"),
        ("Chitato Sapi Panggang 168g", f(brand="Chitato", variant="Sapi Panggang", size="168g", uom="Pcs"), "hard_negative_size_variant", "Bedakan 168g vs 68g"),
        ("Qtela Singkong Original 60g", f(brand="Qtela", product_name="Keripik Singkong", variant="Original", size="60g"), "hard_negative_size_variant", "Bedakan 60g vs 180g & Singkong vs Tempe"),
        ("Kapal Api Special 380g", f(brand="Kapal Api", variant="Special", size="380g"), "hard_negative_size_variant", "Bedakan 380g vs 165g/65g"),
        ("Nescafe Classic Refill 100g", f(brand="Nescafe", variant="Classic Refill", size="100g"), "hard_negative_size_variant", "Bedakan Refill vs Jar pada berat sama"),
        ("SariWangi Teh Celup Asli Isi 50", f(brand="SariWangi", variant="Asli", size="50 Kantong"), "hard_negative_size_variant", "Bedakan 50 Kantong vs 25 Kantong"),
        ("Bimoli Spesial 2L Pouch", f(brand="Bimoli", variant="Spesial Pouch", size="2L"), "hard_negative_size_variant", "Bedakan Spesial vs Klasik pada 2L"),
        ("Gulaku Tebu Kuning 1kg", f(brand="Gulaku", variant="Tebu Kuning", size="1kg"), "hard_negative_size_variant", "Bedakan Tebu Kuning vs Putih Premium"),
        ("Bango Kecap Manis Light 520ml Pouch", f(brand="Bango", variant="Light Pouch", size="520ml"), "hard_negative_size_variant", "Bedakan Light vs Reguler pada 520ml"),

        # --- 4. uom_mismatch (20 cases) ---
        ("INDOMIE GORENG ORI 85G 1 DUS ISI 40", f(brand="Indomie", product_name="Mi Goreng", variant="Original", size="85g", uom="Karton (Isi 40)"), "uom_mismatch", "Dus/Karton isi 40 vs Pcs"),
        ("INDOMIE GRG ORI 85GR BANDED PACK 5 PCS", f(brand="Indomie", product_name="Mi Goreng", variant="Original", size="85g", uom="Pack (Isi 5)"), "uom_mismatch", "Pack isi 5 vs Pcs"),
        ("INDOMIE SOTO MIE 70G 1 KARTON (40 PCS)", f(brand="Indomie", product_name="Mi Kuah", variant="Soto Mie", size="70g", uom="Karton (Isi 40)"), "uom_mismatch", "Karton isi 40"),
        ("MIE SEDAAP GORENG 90G 1 CRT 40 PCS", f(brand="Mie Sedaap", product_name="Mi Goreng", variant="Original", size="90g", uom="Karton (Isi 40)"), "uom_mismatch", "CRT = Karton"),
        ("POP MIE AYAM 75G 1 DUS (24 CUP)", f(brand="Pop Mie", variant="Ayam", size="75g", uom="Karton (Isi 24)"), "uom_mismatch", "Dus isi 24"),
        ("TEH BOTOL SOSRO 450ML 1 KARTON ISI 12", f(brand="Teh Botol Sosro", variant="Original", size="450ml", uom="Karton (Isi 12)"), "uom_mismatch", "Karton isi 12"),
        ("TEH PUCUK HARUM 350ML 1 DUS 24 BTL", f(brand="Teh Pucuk Harum", variant="Original", size="350ml", uom="Karton (Isi 24)"), "uom_mismatch", "Dus 24 botol"),
        ("AQUA 600ML 1 CRT ISI 24", f(brand="Aqua", size="600ml", uom="Karton (Isi 24)"), "uom_mismatch", "CRT isi 24"),
        ("AQUA 1500ML 1 DUS (12 BOTOL)", f(brand="Aqua", size="1500ml", uom="Karton (Isi 12)"), "uom_mismatch", "Dus isi 12"),
        ("LE MINERALE 600ML KARTON 24 PCS", f(brand="Le Minerale", size="600ml", uom="Karton (Isi 24)"), "uom_mismatch", "Karton 24"),
        ("POCARI SWEAT 500ML 1 KARTON 24 BTL", f(brand="Pocari Sweat", size="500ml", uom="Karton (Isi 24)"), "uom_mismatch", "Karton 24"),
        ("ULTRA MILK COKLAT 250ML 1 PACK ISI 6", f(brand="Ultra Milk", variant="Cokelat", size="250ml", uom="Pack (Isi 6)"), "uom_mismatch", "Pack isi 6 vs Pcs/Karton"),
        ("ULTRA MILK FULL CREAM 1L 1 DUS 12 PCS", f(brand="Ultra Milk", variant="Full Cream", size="1000ml", uom="Karton (Isi 12)"), "uom_mismatch", "1L = 1000ml Karton 12"),
        ("BEAR BRAND 189ML 1 KARTON (30 KALENG)", f(brand="Bear Brand", size="189ml", uom="Karton (Isi 30)"), "uom_mismatch", "Karton 30 kaleng"),
        ("ROMA BISKUIT KELAPA 300G 1 CRT ISI 12", f(brand="Roma", product_name="Biskuit Kelapa", size="300g", uom="Karton (Isi 12)"), "uom_mismatch", "Karton 12"),
        ("BENG-BENG REGULAR 25G 1 BOX ISI 17", f(brand="Beng-Beng", variant="Regular", size="25g", uom="Box (Isi 17)"), "uom_mismatch", "Box isi 17 vs Pcs"),
        ("CHITATO SAPI PANGGANG 68G 1 KARTON 30 PCS", f(brand="Chitato", variant="Sapi Panggang", size="68g", uom="Karton (Isi 30)"), "uom_mismatch", "Karton 30"),
        ("KAPAL API SPECIAL MIX 24G 1 DUS 120 SACHET", f(brand="Kapal Api", variant="Special Mix", size="24g", uom="Karton (Isi 120)"), "uom_mismatch", "Karton 120 vs Pack 10"),
        ("BIMOLI KLASIK 2L POUCH 1 KARTON ISI 6", f(brand="Bimoli", variant="Klasik Pouch", size="2L", uom="Karton (Isi 6)"), "uom_mismatch", "Karton 6"),
        ("KECAP BANGO REFILL 520ML 1 DUS ISI 12", f(brand="Bango", variant="Refill Pouch", size="520ml", uom="Karton (Isi 12)"), "uom_mismatch", "Dus 12"),

        # --- 5. out_of_catalog (20 cases -> NO_MATCH) ---
        ("Samyang Buldak Carbonara 130g", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Lemonilo Mi Instan Goreng Alami 70g", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Indomie Goreng Salted Egg 100g", "NO_MATCH", "out_of_catalog", "Varian tidak ada di master"),
        ("Teh Botol Sosro Tawar 1.5L", "NO_MATCH", "out_of_catalog", "Ukuran 1.5L tidak ada di master"),
        ("Coca Cola Original 1.5L Botol", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Sprite Lemon Lime 390ml", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Ultra Milk Matcha 250ml", "NO_MATCH", "out_of_catalog", "Varian Matcha tidak ada di master"),
        ("Greenfields UHT Full Cream 1L", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Oreo Red Velvet 119.6g", "NO_MATCH", "out_of_catalog", "Varian Red Velvet tidak ada di master"),
        ("SilverQueen Chunky Bar Cashew 95g", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Pringles Original 107g", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Lays Rumput Laut 68g", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Chitato Sapi Panggang 35g Mini", "NO_MATCH", "out_of_catalog", "Ukuran 35g tidak ada di master"),
        ("Torabika Creamy Latte 25g Pack 10", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Filma Minyak Goreng Pouch 2L", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Sania Minyak Goreng 1L", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Bango Kecap Manis Pedas 275ml", "NO_MATCH", "out_of_catalog", "Varian Pedas tidak ada di master"),
        ("Sasa MSG Penyedap Rasa 250g", "NO_MATCH", "out_of_catalog", "Brand tidak ada di master"),
        ("Aqua Galon 19L", "NO_MATCH", "out_of_catalog", "Ukuran 19L Galon tidak ada di master"),
        ("Indomie Goreng Original 85g Pack Isi 10", "NO_MATCH", "out_of_catalog", "Pack Isi 10 tidak ada (hanya Isi 5 / Karton 40)"),
    ]

    # Clean up the 2nd word_order_mixed_lang string
    cleaned: list[dict[str, str]] = []
    for i, (raw_text, gt_id, cat, note) in enumerate(cases, start=1):
        if raw_text.startswith("85g Indomie Goreng Rendang ->"):
            raw_text = "91g Rendang Fried Noodle Indomie"
        cleaned.append(
            {
                "case_id": f"EVAL-{i:03d}",
                "dirty_sku_name": raw_text,
                "ground_truth_sku_id": gt_id,
                "category": cat,
                "notes": note,
            }
        )
    return cleaned


def build_sample_batch() -> list[dict[str, str]]:
    """Build 25 realistic raw distributor sell-out rows for Tab 2 Gradio demo."""
    samples = [
        ("INV-2026-001", "PT Distribusi Nusantara", "2026-11-01", "INDMIE GRG ORI 85GR", "120", "372000"),
        ("INV-2026-001", "PT Distribusi Nusantara", "2026-11-01", "INDOMIE GORENG ORI 85G 1 DUS ISI 40", "15", "1815000"),
        ("INV-2026-002", "CV Sumber Makmur Jaya", "2026-11-01", "TH BTL SSR ORI 350ML", "240", "1080000"),
        ("INV-2026-002", "CV Sumber Makmur Jaya", "2026-11-02", "AQUA 600ML 1 CRT ISI 24", "40", "2200000"),
        ("INV-2026-003", "PT Retail Modern Indo", "2026-11-02", "250ml Chocolate UHT Milk Ultra", "96", "672000"),
        ("INV-2026-003", "PT Retail Modern Indo", "2026-11-02", "ULTRA MILK COKLAT 250ML 1 PACK ISI 6", "30", "1230000"),
        ("INV-2026-004", "UD Berkah Grosir", "2026-11-03", "BML MNYK GRG KLSK 2L PCH", "50", "1850000"),
        ("INV-2026-004", "UD Berkah Grosir", "2026-11-03", "KCP BNG RFL 520ML", "60", "1380000"),
        ("INV-2026-005", "PT Distribusi Nusantara", "2026-11-03", "CHTT SP PNGG 68GR", "85", "935000"),
        ("INV-2026-005", "PT Distribusi Nusantara", "2026-11-04", "Chitato Sapi Panggang 168g", "40", "960000"),
        ("INV-2026-006", "CV Sumber Makmur Jaya", "2026-11-04", "BENG-BENG REGULAR 25G 1 BOX ISI 17", "25", "1000000"),
        ("INV-2026-006", "CV Sumber Makmur Jaya", "2026-11-04", "Samyang Buldak Carbonara 130g", "30", "690000"),
        ("INV-2026-007", "PT Retail Modern Indo", "2026-11-05", "133g Vanilla Sandwich Biscuit Oreo", "72", "684000"),
        ("INV-2026-007", "PT Retail Modern Indo", "2026-11-05", "Oreo Red Velvet 119.6g", "24", "240000"),
        ("INV-2026-008", "UD Berkah Grosir", "2026-11-05", "BEAR BRAND 189ML 1 KARTON (30 KALENG)", "18", "5400000"),
        ("INV-2026-008", "UD Berkah Grosir", "2026-11-06", "SGTGA BRU TRG 1KG", "100", "1350000"),
        ("INV-2026-009", "PT Distribusi Nusantara", "2026-11-06", "ABC SMBL XTRA PDS 335ML", "48", "768000"),
        ("INV-2026-009", "PT Distribusi Nusantara", "2026-11-06", "RYC KLD AYM 230GR", "60", "660000"),
        ("INV-2026-010", "CV Sumber Makmur Jaya", "2026-11-07", "TEH PUCUK HARUM 350ML 1 DUS 24 BTL", "35", "2450000"),
        ("INV-2026-010", "CV Sumber Makmur Jaya", "2026-11-07", "Teh Botol Sosro Tawar 1.5L", "20", "320000"),
        ("INV-2026-011", "PT Retail Modern Indo", "2026-11-07", "Nescafe Classic Refill 100g", "36", "1440000"),
        ("INV-2026-011", "PT Retail Modern Indo", "2026-11-08", "Bango Kecap Manis Light 520ml Pouch", "28", "672000"),
        ("INV-2026-012", "UD Berkah Grosir", "2026-11-08", "MIE SEDAAP GORENG 90G 1 CRT 40 PCS", "22", "2596000"),
        ("INV-2026-012", "UD Berkah Grosir", "2026-11-08", "Aqua Galon 19L", "50", "1050000"),
        ("INV-2026-012", "UD Berkah Grosir", "2026-11-08", "White Sugar Premium 1kg Gulaku", "90", "1620000"),
    ]
    return [
        {
            "invoice_no": inv,
            "distributor_name": dist,
            "transaction_date": dt,
            "raw_sku_name": raw,
            "qty": qty,
            "sales_amount_idr": amt,
        }
        for inv, dist, dt, raw, qty, amt in samples
    ]


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    master = build_master_skus()
    eval_set = build_eval_set(master)
    sample_batch = build_sample_batch()

    # Validate Issue #2 acceptance criteria
    master_ids = {r["sku_id"] for r in master}
    assert len(master) >= 150, f"Expected >= 150 SKUs, got {len(master)}"
    assert len(master_ids) == len(master), "Duplicate sku_id found!"
    assert len(eval_set) == 100, f"Expected 100 eval cases, got {len(eval_set)}"
    for row in eval_set:
        gt = row["ground_truth_sku_id"]
        assert gt == "NO_MATCH" or gt in master_ids, f"Invalid ground truth SKU: {gt}"

    write_csv(DATA_DIR / "master_sku.csv", master)
    write_csv(DATA_DIR / "eval_dirty_sku.csv", eval_set)
    write_csv(DATA_DIR / "sample_batch_distributor.csv", sample_batch)
    print(f"Generated master_sku.csv: {len(master)} SKUs")
    print(f"Generated eval_dirty_sku.csv: {len(eval_set)} labeled cases")
    print(f"Generated sample_batch_distributor.csv: {len(sample_batch)} distributor rows")


if __name__ == "__main__":
    main()
