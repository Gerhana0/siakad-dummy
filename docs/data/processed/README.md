# Data terproses

## Mulai di sini

| Folder | Pakai untuk | File terpenting |
|---|---|---|
| **`gabungan/`** | **Paper dan presentasi.** Semua angka di laporan diambil dari sini | `interactions_gabungan25.csv` (data), `results_summary.csv` (ringkasan H1–H6) |
| `gelombang1/` | Pemeriksaan: data dan hasil gelombang 1 (26 Nov) saja | `interactions_main15.csv` |
| `gelombang2/` | Pemeriksaan: data dan hasil gelombang 2 (2 Des) saja | `interactions_gelombang2.csv` |

- Data mentah ada di `docs/data/raw/`. Semua file di sini dibuat ulang oleh skrip di `analysis/` (urutan di `analysis/README.md`); jangan diedit manual.
- **Kode peserta berbeda antar folder.** P01 di `gelombang1/` bukan P01 di `gabungan/`. Padanannya ada di `gabungan/participants_gabungan.csv`.

---

## `gabungan/`: data dan hasil utama

Dibuat oleh `analysis/03_gabung_gelombang.py` (data) serta `04_hasil_penelitian.ipynb` dan `05_replikasi_gardey.ipynb` (hasil).

| File | Isi |
|---|---|
| `interactions_gabungan25.csv` | **Data utama:** 15 peserta gelombang 1 (`main15`) + 10 peserta gelombang 2 = 25 peserta, 671 interaksi |
| `interactions_gabungan39.csv` | Pembanding: 29 peserta gelombang 1 (`complete29`) + 10 peserta gelombang 2 = 39 peserta, 1.064 interaksi |
| `participants_gabungan.csv` | Kode P01–P39 dan asal tiap peserta. P01–P25 = set utama, jadi kode yang sama berarti orang yang sama di kedua file |
| `results_summary.csv` | Ringkasan H1–H6 untuk kedua set |
| `results_korelasi_fitur.csv` | Spearman tiap fitur vs SEQ per widget (semua interaksi, per peserta, dalam diri peserta) + p FDR; notebook bagian 4b |
| `results_seleksi_fitur.csv` | MAE/R² model dengan seleksi fitur di dalam GroupKFold; notebook bagian 4b |
| `results_replikasi_gardey.csv` | Replikasi metode Gardey dkk. |

Kolom tambahan: `wave` (1/2) dan `source_id` (id asli di file gelombangnya). `id` dinomori ulang 1..n. Gambar ada di `analysis/figures/`.

| | Gabungan 25 | Gelombang 1 (15) | Gelombang 2 (10) |
|---|---|---|---|
| H1 Decision Tree vs tebak rata-rata (MAE) | 1,45 vs 1,41 | 1,51 vs 1,46 | 1,19 vs 1,12 |
| H3 SEQ pilih jadwal − pilih matkul | −0,69 (Holm 0,003; r −0,73) | −0,91 (Holm 0,021) | −0,36 (Holm 0,195; r −0,71) |
| H4 SEQ war − santai | +0,04 (p 0,98) | +0,10 (p 0,98) | −0,04 (p 1,00) |
| H4 Dwell+Hover war − santai | −2.420 ms (Holm 0,007) | −3.981 ms (p < 0,001) | −80 ms (p 0,92) |
| H4 Selections war − santai | −0,25 (Holm 0,031) | −0,60 (p 0,001) | +0,27 (p 0,33) |
| H5 SEQ–SUS, rata-rata per peserta | ρ 0,45 (p 0,025) | ρ 0,64 | ρ 0,13 |

- SEQ rata-rata per peserta lebih rendah di gelombang 2 (5,68 vs 4,73; Mann-Whitney p 0,007); SUS tidak berbeda (p 0,54).
  Uji H3/H4 berpasangan dalam diri peserta, jadi tidak terpengaruh; H5 (lintas peserta) bisa.
- Rincian per gelombang ada di bagian 9 `04_hasil_penelitian.ipynb`.

---

## `gelombang1/`: gelombang 1 (26 Nov 2026)

Dibuat oleh `analysis/01_proses_gelombang1.py` dari `docs/data/raw/raw_gelombang1.csv`.

| Tahap | Peserta | Interaksi |
|---|---|---|
| Baris mentah | 37 kode | 1.684 baris |
| Hapus duplikat klik SEQ (795 baris) | 37 | 889 |
| Hanya yang punya data kedua ronde (`complete29`) | 29 | 798 |
| + mulai war serentak + login awal (`main15`) | 15 | 405 |

- **Duplikat:** baris dengan peserta, ronde, widget, matkul, kelas, dan metrik mouse/keyboard yang sama. Penyebabnya
  tombol SEQ bisa diklik berkali-kali selama jawaban disimpan. SEQ yang dipakai adalah klik **pertama**.
- **Serentak:** SEQ ronde 2 pertama terkirim 02:55–02:57 UTC (waktu klik "Mulai" tidak direkam).
- **Login awal:** SEQ pertama terkirim sebelum 02:45 UTC.
- Pemilihan peserta tidak memakai SEQ, SUS, atau hasil model, tetapi kriterianya **ditetapkan setelah data terkumpul**.
  Laporkan ini sebagai keterbatasan.

| File | Isi |
|---|---|
| `interactions_main15.csv` | 15 peserta set utama gelombang 1 |
| `interactions_complete29.csv` | 29 peserta yang lengkap dua ronde |
| `participants_log.csv` | Status semua 37 kode dan alasan tidak masuk `main15`: `researcher` (anggota tim), `no_round2`, `war_not_simultaneous`, `late_login` |
| `duplicates_log.csv` | Tiap baris duplikat yang dibuang, beserta SEQ-nya dan SEQ yang dipertahankan |
| `results_models.csv` | MAE dan R² (GroupKFold 5 lipatan per peserta, 5 ulangan) |
| `results_tests.csv` | Uji H3, H4 (Wilcoxon atas rata-rata per peserta), H5 (Spearman) |
| `results_gini.csv` | Gini importance Decision Tree per jenis widget |

Kolom tambahan (kolom lain lihat PRD 8.2): `n_submit` jumlah baris mentah untuk interaksi itu, `seq_last` SEQ klik
terakhir, `seq_conflict` 1 bila nilai SEQ antar klik berbeda, `retake` 1 bila matkul yang sama dikerjakan lagi,
`long_total` 1 bila `total_ms` > 60 detik. Kolom tanda ini **tidak** dipakai membuang data di set utama.
`results_*` juga memuat varian `seq_last`, `no_conflict`, dan `no_retake` sebagai uji kepekaan.

| | main15 | complete29 |
|---|---|---|
| H1 Decision Tree: MAE / R² | 1,51 / -0,22 | 1,75 / -0,20 |
| Pembanding tebak rata-rata: MAE / R² | 1,46 / -0,04 | 1,68 / -0,04 |
| H3 SEQ pilih jadwal − pilih matkul | -0,91 (p = 0,010; Holm 0,021) | -0,45 (p = 0,029; Holm 0,059) |
| H4 SEQ war − santai | 0,10 (p = 0,98) | 0,18 (p = 0,49) |
| H4 Dwell+Hover war − santai | -3.981 ms (p < 0,001) | -2.419 ms (p = 0,011) |
| H4 Selections war − santai | -0,60 (p = 0,001) | -0,48 (p = 0,001) |
| H5 Spearman SEQ–SUS, dua ronde digabung | 0,53 | 0,58 |

**Keterbatasan data gelombang 1:**
- `hidden_ms`, `rtt_ms`, dan jeda idle tidak direkam, jadi aturan `tab_hidden`, `network`, dan `idle` di PRD 8.3 tidak
  bisa diterapkan.
- **Efek seleksi:** kriteria prosedur ikut menyingkirkan peserta dengan SEQ terendah (rata-rata < 4), jadi sebaran SEQ
  main15 lebih sempit.
- **Layar sentuh:** P07 (main15), P18, dan P25 (kode gelombang 1) punya lintasan kursor hampir nol, kemungkinan layar
  sentuh. Perangkat tidak direkam. Hasil tanpa mereka ada di notebook bagian 8.
- Enam kode login terlambat mungkin orang yang sama login ulang; belum dikonfirmasi.

---

## `gelombang2/`: gelombang 2 (2 Des 2026)

Dibuat oleh `analysis/02_proses_gelombang2.py` dari `docs/data/raw/raw_gelombang2.csv`: 10 responden tambahan dengan
aplikasi, katalog, dan alur yang sama. Metode identik dengan gelombang 1; tidak ada peserta yang dibuang (semua lengkap
dua ronde).

| Tahap | Peserta | Interaksi |
|---|---|---|
| Baris mentah | 10 | 276 |
| Hapus duplikat klik SEQ (10 baris) | 10 | 266 |

| File | Isi |
|---|---|
| `interactions_gelombang2.csv` | 10 peserta gelombang 2 |
| `results_gelombang2_models.csv`, `results_gelombang2_tests.csv`, `results_gelombang2_gini.csv` | Sama dengan `results_*` gelombang 1 (uji H3/H4 sudah memuat `p_holm`) |
