---
marp: false
paginate: true
style: |
  section { font-size: 25px; }
  table { font-size: 21px; }
---

# Prediksi Interaction Effort pada Widget KRS

**Laporan progress: pengambilan data sampai hasil**

Kelompok 7, Interaksi Manusia dan Komputer
Faadhilah Hana Gustie Fatimah (L0124012) · Fadhil Rusadi (L0124013) · Firizqi Aditya Mulya (L0124016)

---

## Pertanyaan penelitian

Bisakah beban interaksi mahasiswa saat mengisi KRS **diprediksi dari perilaku mouse dan keyboard**, tanpa menanyai mereka satu per satu?

- **Yang diprediksi:** SEQ 1–7 (1 = sangat sulit, 7 = sangat mudah)
- **Prediktor:** micro-measures (lama kursor di widget, lintasan mouse, jumlah pilihan, dan lainnya)
- **Model utama:** Decision Tree, dengan acuan Gardey dkk. (2022)

<!-- SEQ rendah berarti effort tinggi. -->

---

## Yang berubah dari proposal

| | Proposal | Sekarang |
|---|---|---|
| Desain | Dua versi widget | Satu desain, meniru halaman KRS SIAKAD |
| Tekanan | Hitung mundur | Perebutan kuota antar peserta (war) |
| Pelaksanaan | Remote | Sesi serentak |
| H3 | Dropdown vs search | **Pilih matkul vs pilih jadwal** |

<!-- Desain disatukan supaya lebih mirip sistem yang dipakai mahasiswa dan fokus ke prediksi. -->

---

## Pengambilan data

26 November 2026, aktivitas terekam 09.37–10.06 WIB

1. **Ronde santai:** 6 matkul, kuota privat tiap peserta, lalu SUS
2. **Ronde war:** 6 matkul lain, kuota diperebutkan bersama, lalu SUS
3. Pertanyaan terbuka

Tiap matkul melewati dua widget: **pilih matkul** dan **pilih jadwal**. SEQ ditanyakan setelah masing-masing.

**Terkumpul:** 37 kode peserta, 1.684 baris data

---

## Masalah pada data mentah

| Masalah | Jumlah | Penanganan |
|---|---|---|
| Baris dobel karena tombol SEQ bisa diklik berulang | 795 baris (47%) | Dibuang, SEQ klik pertama dipakai |
| SEQ berbeda untuk interaksi yang sama | 47 interaksi | Ditandai, hasil diuji ulang tanpanya |
| Tidak punya data ronde 2 | 8 kode | Dikeluarkan |
| Tidak mulai war bersamaan | 9 dari 29 orang | Di luar data utama |
| Aktivitas pertama terlambat | 7 dari 29 orang | Di luar data utama |

<!-- Satu dari 8 kode tanpa ronde 2 adalah kode anggota tim. Satu orang bisa terkena lebih dari satu alasan. -->

---

## Dari 1.684 baris ke 15 peserta

| Tahap | Peserta | Data |
|---|---|---|
| Data mentah | 37 kode | 1.684 baris |
| Hapus duplikat | 37 kode | 889 interaksi |
| Punya data kedua ronde (**pembanding**) | 29 | 798 interaksi |
| War serentak dan login awal (**utama**) | 15 | 405 interaksi |

- Pemilihan **tidak** memakai nilai SEQ, SUS, atau hasil model
- Kriterianya ditetapkan **setelah** data terkumpul, jadi kedua kelompok dilaporkan

---

## Metode analisis

| Pilihan | Alasan |
|---|---|
| Decision Tree, kedalaman maks. 5, min. 10 sampel per daun | Nilai optimal dan pencegah overfitting di Gardey dkk. (2022, hlm. 9) |
| MAE dan R² | Metrik yang sama dengan acuan |
| Pembagian data per peserta (GroupKFold) | Model diuji pada orang baru (Saeb dkk., 2017) |
| Pembanding: Linear Regression, Random Forest, SVR | Sesuai rancangan proposal |
| Patokan: tebak rata-rata dan tebak median | Model harus mengalahkan tebakan sederhana |
| Wilcoxon (H3, H4) dan Spearman (H5) | Data berpasangan dan ordinal |

---

## Gambaran SEQ: menumpuk di nilai mudah

![w:850](../analysis/figures/01_distribusi_seq.png)

Nilai 7 mencapai **58%** di pilih matkul dan **35%** di pilih jadwal. Contoh interaksi sulit sedikit.

---

## H1 dan H6: prediksi belum berhasil

![w:900](../analysis/figures/03_perbandingan_model.png)

Decision Tree: **MAE 1,51 dan R² -0,22** (target MAE ≤ 0,5 dan R² ≥ 0,5). Tebak median: MAE 1,43. Semua model punya R² negatif.

<!-- Pada 29 peserta: MAE 1,75, R² -0,20, tebak median 1,51. SVR MAE 1,34 di 15 peserta, tetapi di 29 peserta 1,60, kalah dari tebak median. -->

---

## H2: fitur terpenting belum bisa disimpulkan

![w:900](../analysis/figures/06_gini.png)

`total_ms` teratas di pilih jadwal, tetapi R² uji kedua pohon negatif dan urutannya tidak stabil antar lipatan.

---

## H3 dan H4: perbandingan widget dan kondisi

![w:1000](../analysis/figures/07_h3_h4.png)

- **H3 didukung di data utama:** pilih jadwal lebih sulit (SEQ -0,91; p = 0,010; Holm 0,021)
- **H4 tidak didukung:** SEQ tetap (p = 0,98); Dwell+Hover dan Selections justru **turun** saat war

<!-- H3 pada 29 peserta: -0,45, p = 0,029, Holm 0,059: arah sama, tidak lolos koreksi.
Kompetisi nyata: kelas A sudah penuh saat dipilih naik dari 35% ke 91%, yang dapat kelas A turun dari 39% ke 5%.
War selalu ronde kedua, jadi penurunan bisa karena sudah terbiasa. -->

---

## H5: SEQ dan SUS

| Data utama (15 peserta) | ρ Spearman | Interval 95% |
|---|---|---|
| Dua ronde digabung | 0,53 | 0,10 – 0,81 |
| Ronde 1 | 0,35 | -0,32 – 0,76 |
| Ronde 2 | 0,61 | 0,07 – 0,97 |
| Rata-rata per peserta | 0,64 | 0,18 – 0,88 |

Estimasinya melewati target ρ ≥ 0,5, kecuali ronde 1, tetapi intervalnya lebar. Sebagai pembanding, Sauro & Dumas (2009) mendapat r = 0,57.

---

## Ringkasan

| Hipotesis | 15 peserta | 29 peserta |
|---|---|---|
| H1 Prediksi SEQ | Tidak didukung | Tidak didukung |
| H2 Fitur terpenting | Tidak bisa disimpulkan | Tidak diuji di notebook |
| H3 Pilih jadwal lebih berat | **Didukung** | Arah sama, tidak lolos Holm |
| H4 War menambah effort | Tidak didukung | Tidak didukung |
| H5 SEQ–SUS ρ ≥ 0,5 | Tercapai, interval lebar | Tercapai |
| H6 Decision Tree kompetitif | Tidak bermakna | Tidak bermakna |

---

## Disesuaikan dengan Gardey dkk.: hasil tetap sama

Satu model per widget, fitur sesuai jurnal, dan validasi acak seperti jurnal (Decision Tree, 15 peserta, 14 setelah pembersihan):

| Widget | Validasi | MAE | Tebak sederhana | R² |
|---|---|---|---|---|
| Pilih matkul | Acak | 1,26 | 0,95 | -0,25 |
| Pilih matkul | Per peserta | 1,36 | 0,95 | -0,42 |
| Pilih jadwal | Acak | 1,68 | 1,55 | -0,20 |
| Pilih jadwal | Per peserta | 1,76 | 1,57 | -0,31 |

Pola yang mirip jurnal: **Dwell+Hover** teratas di pilih jadwal, **Options Display Time** teratas di pilih matkul, Misclicks 0. Hanya deskriptif karena R² negatif.

<!-- Analisis tambahan, dibuat setelah hasil utama diketahui. Under-sampling juga dicoba dan tidak membantu Decision Tree. MAE di sini pada effort = 8 - SEQ. -->

---

## Mengapa berbeda dari Gardey dkk. (2022)?

| | Gardey dkk. | Kami |
|---|---|---|
| Penilai | 4 pakar UX dari rekaman | Pengguna sendiri (SEQ) |
| Data | 52 orang, 2.278 interaksi | 15 orang, 405 interaksi |
| Metrik | Lengkap per widget | Beberapa tidak terekam (misalnya Typing Pace SD) |
| R² | 0,57 – 0,82 | -0,22 |

Cara validasi **bukan** penyebabnya: validasi acak pun memberi R² negatif.

**Dugaan kami (belum diuji):** yang tampak dari luar tidak sama dengan rasa sulit yang dialami pengguna.

---

## Keterbatasan

- **Efek seleksi:** kelima peserta dengan rata-rata SEQ di bawah 4 tidak masuk data utama
- **Urutan tetap:** war selalu ronde kedua
- **Perangkat tidak direkam:** satu peserta utama kemungkinan memakai layar sentuh; tanpa dia, H3 tetap p = 0,020
- **SUS** masih terjemahan tim, belum divalidasi
- Pindah tab dan latensi jaringan tidak terekam

![w:620](../analysis/figures/09_efek_seleksi.png)

---

## Langkah berikutnya

1. Analisis jawaban terbuka untuk menjelaskan H3
2. Konfirmasi kode yang diduga login ulang dan perangkat peserta
3. Menulis paper: temuan utama H3, H1 sebagai hasil negatif
4. Bila ambil data ulang: kunci tombol SEQ, mulai serentak dari admin, wajib mouse, acak urutan ronde

**Masukan yang kami butuhkan:** apakah pelaporan hasil negatif untuk H1 sudah sesuai, atau perlu pengambilan data ulang?

---

## Referensi

- Gardey dkk. (2022). Predicting interaction effort in web interface widgets. *IJHCS, 168*, 102919.
- Saeb dkk. (2017). The need to approximate the use-case in clinical machine learning. *GigaScience, 6*(5).
- Sauro & Dumas (2009). Comparison of three one-question, post-task usability questionnaires. *CHI '09*, 1599–1608.
