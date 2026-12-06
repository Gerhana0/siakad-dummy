# Analisis

Jalankan berurutan dari folder proyek. Data masuk dari `docs/data/raw/` (`raw_gelombang1.csv`, `raw_gelombang2.csv`), hasil keluar ke `docs/data/processed/` (subfolder `gelombang1/`, `gelombang2/`, dan `gabungan/` untuk hasil utama) dan `analysis/figures/`.

| # | File | Isi | Keluaran utama |
|---|---|---|---|
| 1 | `01_proses_gelombang1.py` | Bersihkan gelombang 1 (26 Nov), pilih peserta, uji per set | `interactions_main15.csv`, `interactions_complete29.csv`, `results_models/tests/gini.csv` |
| 2 | `02_proses_gelombang2.py` | Bersihkan gelombang 2 (2 Des) dengan metode yang sama | `interactions_gelombang2.csv`, `results_gelombang2_*.csv` |
| 3 | `03_gabung_gelombang.py` | Gabungkan kedua gelombang, kode peserta baru P01–P39 | `interactions_gabungan25.csv` (utama), `interactions_gabungan39.csv` (pembanding) |
| 4 | `04_hasil_penelitian.ipynb` | **Hasil utama** H1–H6, korelasi fitur, konsistensi antar gelombang | `results_summary.csv`, `results_korelasi_fitur.csv`, `results_seleksi_fitur.csv`, `figures/01–09, 11` |
| 5 | `05_replikasi_gardey.ipynb` | Analisis tambahan: metode Gardey dkk. (2022) | `results_replikasi_gardey.csv`, `figures/10` |

```bash
python analysis/01_proses_gelombang1.py
python analysis/02_proses_gelombang2.py
python analysis/03_gabung_gelombang.py
# lalu buka dan jalankan 04 dan 05 di Jupyter (Run All)
```

Butuh: pandas, numpy, scipy, scikit-learn, matplotlib, jupyter. Penjelasan tiap file data ada di `docs/data/processed/README.md`.
