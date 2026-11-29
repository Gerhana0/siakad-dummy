# Data terproses

Dibuat otomatis dari `docs/data/raw/raw.csv` oleh `analysis/process.py` (file raw hanya dibaca).
Jalankan ulang: `python3 analysis/process.py` (butuh pandas, scipy, scikit-learn).

## Alur pembersihan

| Tahap | Peserta | Interaksi |
|---|---|---|
| Baris mentah | 37 kode | 1.684 baris |
| Hapus duplikat klik SEQ (795 baris) | 37 | 889 |
| Hanya yang punya data kedua ronde (`complete29`, pembanding) | 29 | 798 |
| + mulai war serentak + login awal (`main15`, analisis utama) | 15 | 405 |

- **Duplikat:** baris dengan peserta, ronde, widget, matkul, kelas, dan metrik mouse/keyboard yang sama. Penyebabnya
  tombol SEQ bisa diklik berkali-kali selama jawaban disimpan. SEQ yang dipakai adalah klik **pertama**.
- **Serentak:** SEQ ronde 2 pertama terkirim 02:55–02:57 UTC (waktu klik "Mulai" tidak direkam).
- **Login awal:** SEQ pertama terkirim sebelum 02:45 UTC.
- Pemilihan peserta tidak memakai SEQ, SUS, atau hasil model, tetapi kriterianya **ditetapkan setelah data terkumpul**.
  Laporkan ini sebagai keterbatasan, dan laporkan hasil kedua set.

## Isi folder

| File | Isi |
|---|---|
| `interactions_main15.csv` | Data analisis utama |
| `interactions_complete29.csv` | Data pembanding |
| `participants_log.csv` | Status semua 37 kode dan alasan tidak masuk `main15` |
| `duplicates_log.csv` | Tiap baris duplikat yang dibuang, beserta SEQ-nya dan SEQ yang dipertahankan |
| `results_models.csv` | MAE dan R² (GroupKFold 5 lipatan per peserta, 5 ulangan) |
| `results_tests.csv` | Uji H3, H4 (Wilcoxon atas rata-rata per peserta), H5 (Spearman) |
| `results_summary.csv` | Ringkasan H1–H6, dibuat `analysis/hasil_penelitian.ipynb` |
| `results_replikasi_gardey.csv` | Replikasi metode Gardey dkk., dibuat `analysis/replikasi_gardey.ipynb` |
| `results_gini.csv` | Gini importance Decision Tree per jenis widget |

Alasan di log: `researcher` (anggota tim), `no_round2`, `war_not_simultaneous`, `late_login`.

Kolom tambahan (kolom lain lihat PRD 8.2): `n_submit` jumlah baris mentah untuk interaksi itu, `seq_last` SEQ klik
terakhir, `seq_conflict` 1 bila nilai SEQ antar klik berbeda, `retake` 1 bila matkul yang sama dikerjakan lagi,
`long_total` 1 bila `total_ms` > 60 detik. Kolom tanda ini **tidak** dipakai membuang data di set utama.
`results_*` juga memuat varian `seq_last`, `no_conflict`, dan `no_retake` sebagai uji kepekaan.

## Hasil (SEQ klik pertama)

| | main15 | complete29 |
|---|---|---|
| H1 Decision Tree: MAE / R² | 1,51 / -0,22 | 1,75 / -0,20 |
| Pembanding tebak rata-rata: MAE / R² | 1,46 / -0,04 | 1,68 / -0,04 |
| H3 SEQ pilih jadwal − pilih matkul | -0,91 (p = 0,010; Holm 0,021) | -0,45 (p = 0,029; Holm 0,059) |
| H4 SEQ war − santai | 0,10 (p = 0,98) | 0,18 (p = 0,49) |
| H4 Dwell+Hover war − santai | -3.981 ms (p < 0,001) | -2.419 ms (p = 0,011) |
| H4 Selections war − santai | -0,60 (p = 0,001) | -0,48 (p = 0,001) |
| H5 Spearman SEQ–SUS, dua ronde digabung | 0,53 | 0,58 |

- **H1 tidak didukung:** Decision Tree tidak mengalahkan tebak rata-rata di kedua set.
- **H2 tidak dapat disimpulkan:** `total_ms` teratas di kedua widget, tetapi modelnya tidak punya daya prediksi.
- **H3 didukung di main15;** di complete29 arahnya sama tetapi tidak lolos koreksi Holm (empat uji).
- **H4 tidak didukung:** SEQ tidak berbeda, sedangkan Dwell+Hover dan Selections justru turun saat war (berlawanan
  dengan hipotesis). War selalu ronde kedua, jadi efek belajar tidak bisa dipisahkan.
- **H5:** gabungan memenuhi ρ ≥ 0,5, tetapi tiap peserta muncul dua kali sehingga nilai p-nya tidak dapat dipakai apa
  adanya. Per ronde di main15: 0,35 (ronde 1, p = 0,20) dan 0,61 (ronde 2, p = 0,015).
- **H6:** tidak ada model dengan R² positif. SVR punya MAE terkecil di main15 (1,34; tebak median 1,43), tetapi di complete29 kalah dari tebak
  median (1,60 lawan 1,51).

## Keterbatasan data

- `hidden_ms`, `rtt_ms`, dan jeda idle tidak direkam, jadi aturan `tab_hidden`, `network`, dan `idle` di PRD 8.3 tidak
  bisa diterapkan.
- SEQ timpang ke nilai 7. Perbedaan antar peserta menjelaskan 54% variasi SEQ di complete29, tetapi 19% di main15.
- **Efek seleksi:** kriteria prosedur ikut menyingkirkan peserta dengan SEQ terendah (rata-rata < 4), jadi sebaran SEQ
  main15 lebih sempit. MAE yang lebih kecil di main15 bukan tanda model lebih baik.
- **Layar sentuh:** P07 (main15), P18, dan P25 punya lintasan kursor hampir nol, kemungkinan layar sentuh. Perangkat
  tidak direkam. Hasil tanpa mereka ada di notebook bagian 8.
- Enam kode login terlambat mungkin orang yang sama login ulang; belum dikonfirmasi.
