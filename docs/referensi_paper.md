# Referensi dan alasan parameter

Status: **[isi]** = isi dibaca dari PDF/halaman artikel · **[abstrak]** = hanya abstrak/kutipan sekunder ·
**[metadata]** = data bibliografi dicek di Crossref, isi belum dibaca · **[cek]** = belum diverifikasi.

## 1. Decision Tree

| Pilihan kami | Alasan | Sumber |
|---|---|---|
| Decision Tree regresi | Mengungguli Linear Regression, SVM, dan MLP di keenam widget mereka; white-box sehingga bobot metrik bisa ditafsirkan | Gardey dkk. 2022, bag. 6.2 dan pembahasan [isi] |
| `max_depth=5`, `min_samples_leaf=10` | Dibatasi untuk mencegah overfitting; nilai ini memberi performa optimal pada data mereka | Gardey dkk. 2022, bag. 6.2 [isi] |
| Tidak dicari ulang (tuning) | Sampel kami kecil; mengikuti nilai terbitan menghindari penyesuaian berlebih ke data sendiri. Batasnya: CART membaik dengan tuning pada 62 dari 94 dataset klasifikasi | Mantovani dkk. 2024 [isi] untuk batasnya; alasan sampel kecil adalah pertimbangan kami |
| MAE dan R² | Metrik yang sama dengan acuan | Gardey dkk. 2022 [isi] |
| Validasi silang berulang | Mengurangi bias pembagian acak | Gardey dkk. 2022 [isi] |
| GroupKFold per peserta | "CV must be subject-wise, meaning that the training and test sets contain records from different subjects"; pembagian per baris terlalu optimistis | Saeb dkk. 2017 [isi] |
| Gini importance | Dipakai acuan untuk menafsirkan pohon | Gardey dkk. 2022, bag. 6.3 [isi] |
| Kehati-hatian atas Gini | Bias bila skala ukur atau jumlah titik potong fitur berbeda. Relevan karena `total_ms` kontinu, `misclicks` hitungan kecil | Strobl dkk. 2007 [isi abstrak] |
| Pembanding Random Forest, SVR | Metode standar; Gardey dkk. memakai SVM dan LR, **tidak** memakai RF | Breiman 2001, Smola & Schölkopf 2004 [metadata] |

Kutipan langsung Gardey dkk.: "a predefined max depth and minimum samples per leaf was used so as to avoid the
over-fitting. ... we found an optimal performance with a minimum of 10 samples per leaf and a max depth of 5."
Dicek pada versi terbitan (`docs/referensi-HCI.pdf`): parameter di hlm. 9, definisi metrik di hlm. 6, peserta di hlm. 7, Tabel 6 di hlm. 11.

**Tanpa sumber, jangan diberi sitasi:** RF 200 pohon dan `min_samples_leaf=5`, SVR bawaan scikit-learn, 5 lipatan ×
5 ulangan, transformasi log1p. Ini pilihan kami.

**Target H1 (MAE ≤ 0,5):** Gardey dkk. menganggap MAE 0,27 pada skala 1–4 dapat diterima, yaitu 9% rentang skala.
Pada SEQ 1–7, 9% sama dengan 0,54, jadi 0,5 setara. Perhitungan kesetaraan ini dari kami.

## 2. Micro-measures dan instrumen

| Pilihan kami | Alasan | Sumber |
|---|---|---|
| Dwell+Hover, Mouse Trace Length, Selections, Options Display Time, Typing Latency, Misclicks | Definisi per widget di bagian 4.2 | Gardey dkk. 2022 [isi] |
| H2 (Dwell+Hover tinggi, Misclicks rendah) | Dwell+Hover penting lintas widget; Misclicks tidak relevan untuk radio button dan link. Selections teratas untuk **datepicker**, bukan untuk select | Gardey dkk. 2022, bag. 6.3 [isi] |
| Satu pertanyaan kemudahan 7 poin | Item Likert 7 poin sensitif pada sampel kecil; nama SEQ baru muncul sesudah makalah ini | Sauro & Dumas 2009 [isi] |
| H5, SEQ dengan SUS | Korelasi item Likert dengan SUS 0,568 (tanda negatif di tabel mereka; n = 52 pasangan dari 26 orang) | Sauro & Dumas 2009 [isi] |
| SUS | Instrumen baku | Brooke 1996, Bangor dkk. 2008 [metadata] |
| Mouse dan kesulitan | Gerakan mouse memprediksi kesulitan survei: akurasi terbaik 65,9% untuk satu pertanyaan dan 59,1% untuk pertanyaan lain; koreksi perilaku dasar tiap orang membantu (61,0% → 65,9%) | Fernández-Fontelo dkk. 2023 [isi] |
| Wilcoxon, rank-biserial, Holm | Uji berpasangan non-parametrik, ukuran efek, koreksi uji berganda | Wilcoxon 1945, Kerby 2014 [metadata]; Holm 1979 [cek] |

**SUS:** aplikasi memakai terjemahan sementara buatan tim (lihat komentar di `src/lib/sus.ts`). Tulis "terjemahan
peneliti, belum divalidasi". Sharfina & Santoso 2016 (Cronbach's alpha 0,841 [abstrak]) boleh disebut sebagai versi
tervalidasi yang sebaiknya dipakai, **bukan** sebagai versi yang kami pakai.

## 3. Mengapa hasil kami berbeda dari Gardey dkk. (bahan diskusi)

| | Gardey dkk. 2022 | Kami |
|---|---|---|
| Label | 4 pakar UX menonton rekaman, skala 1–4, lalu disepakati | Pengguna sendiri, SEQ 1–7 |
| Data | 52 orang, 2.278 interaksi terpakai, 6 widget | 15 orang (405) / 29 orang (798), 2 widget |
| Model | Satu per widget | Satu gabungan (per widget untuk Gini) |
| Validasi | Validasi silang berulang; bagian 6.2 tidak menyebut pemisahan per peserta | GroupKFold per peserta (versi acak juga dicoba di bagian 5) |
| Data timpang | Random under-sampling untuk text input, link, select | Tidak |
| Hasil | MAE 0,16–0,27; R² 0,57–0,82 | MAE 1,51; R² -0,22 |

Dugaan (belum diuji): label pakar dibuat dari perilaku yang terlihat di rekaman, sehingga lebih dekat dengan
micro-measures daripada rasa sulit yang dilaporkan pengguna. Gardey dkk. sendiri menyebut subjektivitas penilai dan
sedikitnya sampel berusaha tinggi (3–4) sebagai keterbatasan.

Perbedaan validasi **bukan** penjelasannya: replikasi dengan validasi acak juga memberi R² negatif (bagian 5).

## 4. Daftar pustaka

- Bangor, A., Kortum, P. T., & Miller, J. T. (2008). An empirical evaluation of the System Usability Scale. *International Journal of Human–Computer Interaction, 24*(6), 574–594. https://doi.org/10.1080/10447310802205776
- Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- Brooke, J. (1996). SUS: A "quick and dirty" usability scale. Dalam *Usability Evaluation in Industry* (hlm. 207–212). https://doi.org/10.1201/9781498710411-35
- Fernández-Fontelo, A., Kieslich, P. J., Henninger, F., Kreuter, F., & Greven, S. (2023). Predicting question difficulty in web surveys: A machine learning approach based on mouse movement features. *Social Science Computer Review, 41*(1), 141–162. https://doi.org/10.1177/08944393211032950
- Gardey, J. C., Grigera, J., Rodríguez, A., Rossi, G., & Garrido, A. (2022). Predicting interaction effort in web interface widgets. *International Journal of Human-Computer Studies, 168*, 102919. https://doi.org/10.1016/j.ijhcs.2022.102919
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70. **[cek]**
- Horwitz, R., Kreuter, F., & Conrad, F. (2017). Using mouse movements to predict web survey response difficulty. *Social Science Computer Review, 35*(3), 388–405. https://doi.org/10.1177/0894439315626360 [abstrak]
- Kerby, D. S. (2014). The simple difference formula: An approach to teaching nonparametric correlation. *Comprehensive Psychology, 3*, 11.IT.3.1. https://doi.org/10.2466/11.IT.3.1
- Kumar, B. A., & Chand, S. S. (2024). Design and validation of a usability evaluation questionnaire (UEQ) for mobile learning applications. *Interactive Technology and Smart Education, 21*(3), 426–441. https://doi.org/10.1108/ITSE-07-2023-0122 [metadata; kemungkinan yang dimaksud proposal]
- Mantovani, R. G., Horváth, T., Rossi, A. L. D., Cerri, R., Barbon Junior, S., Vanschoren, J., & de Carvalho, A. C. P. L. F. (2024). Better trees: An empirical study on hyperparameter tuning of classification decision tree induction algorithms. *Data Mining and Knowledge Discovery, 38*(3), 1364–1416. https://doi.org/10.1007/s10618-024-01002-5
- Saeb, S., Lonini, L., Jayaraman, A., Mohr, D. C., & Kording, K. P. (2017). The need to approximate the use-case in clinical machine learning. *GigaScience, 6*(5), gix019. https://doi.org/10.1093/gigascience/gix019
- Sauro, J., & Dumas, J. S. (2009). Comparison of three one-question, post-task usability questionnaires. *Proceedings of CHI '09*, 1599–1608. https://doi.org/10.1145/1518701.1518946
- Sharfina, Z., & Santoso, H. B. (2016). An Indonesian adaptation of the System Usability Scale (SUS). *ICACSIS 2016*, 145–148. https://doi.org/10.1109/ICACSIS.2016.7872776
- Smola, A. J., & Schölkopf, B. (2004). A tutorial on support vector regression. *Statistics and Computing, 14*(3), 199–222. https://doi.org/10.1023/B:STCO.0000035301.49549.88
- Strobl, C., Boulesteix, A.-L., Zeileis, A., & Hothorn, T. (2007). Bias in random forest variable importance measures: Illustrations, sources and a solution. *BMC Bioinformatics, 8*, 25. https://doi.org/10.1186/1471-2105-8-25
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin, 1*(6), 80–83. https://doi.org/10.2307/3001968 (Crossref hanya mencatat hlm. 80; akhir halaman perlu dicek)

## 5. Penyesuaian dengan Gardey dkk. (`analysis/05_replikasi_gardey.ipynb`)

Dibuat setelah hasil utama diketahui, jadi statusnya analisis tambahan.

| Aspek | Gardey dkk. | Penyesuaian kami |
|---|---|---|
| Model per widget | Ya | Ya: pilih matkul, pilih jadwal |
| Padanan widget | Select + text input; radio button set | Pilih matkul; pilih jadwal |
| Fitur | Micro-measures widget | Hanya yang didefinisikan jurnal dan terekam di aplikasi |
| Pembanding | LR, SVM, MLP | LR, SVM, MLP |
| Under-sampling | Text input, link, select | Dengan dan tanpa, hanya data latih |
| Validasi | Berulang | Berulang, acak dan per peserta |
| Pembersihan | Lewat rekaman layar | Aturan kami: layar sentuh, kursor tidak terekam, outlier 3×IQR |
| Label | Pakar, 1–4 | 8 − SEQ, 1–7 (tidak bisa disamakan) |

**Tidak terekam:** Typing Speed, Typing Pace SD, Focus Time, Corrections, Input Switches, Interactions, Hover to First
Selection. Typing Pace SD adalah metrik terpenting model text input (Gini 0,78).

**Hasil (main15, Decision Tree, tanpa under-sampling):**

| Widget | Validasi | MAE | Patokan terbaik | R² |
|---|---|---|---|---|
| Pilih matkul (n = 188) | Acak | 1,26 | 0,95 | -0,25 |
| Pilih matkul | Per peserta | 1,36 | 0,95 | -0,42 |
| Pilih jadwal (n = 161) | Acak | 1,68 | 1,55 | -0,20 |
| Pilih jadwal | Per peserta | 1,76 | 1,57 | -0,31 |

- R² negatif untuk semua model, widget, validasi, dan kedua set data; under-sampling tidak membantu Decision Tree.
- H1 tetap tidak didukung, dan H6 tidak mengikuti jurnal: Decision Tree tidak mengungguli model lain.
- Sebagian pola cocok dengan jurnal. Pilih jadwal: Dwell+Hover teratas (0,53 ± 0,22; jurnal 0,908) dan Misclicks 0
  (jurnal 0). Pilih matkul: Options Display Time teratas (0,39 ± 0,17; jurnal 0,801). Karena R² negatif, ini hanya
  deskriptif, bukan bukti untuk H2.
- Median Dwell+Hover naik seiring effort pada pilih jadwal (gambar 10), tetapi tidak pada pilih matkul.
- H2 proposal menyebut Selections dominan. Di jurnal itu hanya untuk datepicker; pada radio button set Selections 0,037.

Catatan proposal: klaim bahwa Kumar & Chand memakai EFA dan CFA pada sampel yang sama **belum terbukti** dari abstrak
(yang disebut hanya CFA). Cek teks lengkap sebelum ditulis di paper.
