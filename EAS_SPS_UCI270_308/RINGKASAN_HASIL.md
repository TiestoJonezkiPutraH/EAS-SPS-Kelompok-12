# Ringkasan hasil aktual — UCI 308 dan UCI 270

Pengujian: Python 3.12, PyTorch 2.16.0+cpu, NumPy 2.3.5, SciPy 1.17.0, Pandas 2.2.3, scikit-learn 1.8.0, Gnuplot 6.0.2.

## UCI 308 — 1.6

- DFT: fb = 0.07692308 Hz, resolusi 0.00769231 Hz. Galat terhadap FFT: 3.941e-15.
- Galat maksimum LPF/HPF terhadap SciPy: 1.103e-11 / 2.263e-14.
- Redaman stopband FIR maksimum dari grid frekuensi di atas Nyquist baru: -56.47 dB.
- Galat maksimum desimasi: 3.997e-15.
- Rekonstruksi 208 pasang fitur (16 sensor × 13 siklus): RMSE Alf = 0.151593, Ahf = 0.007216. Rekonstruksi belum identik dengan referensi.

## UCI 308 — P3

| Sampel | R² rerata kecocokan | MAE rasio amplitudo |
|---|---:|---:|
| eth-1 | 0.99166 | 1.52813 |
| ace-0.3 | 0.99066 | 0.85573 |
| ace-0.3-eth-0.1 | 0.99182 | 1.26432 |

CV tau rerata 2.26% (min 0.28%, maks 5.87%). R² tinggi adalah kecocokan pada satu pengukuran yang digunakan untuk training, bukan bukti generalisasi. Validasi amplitudo menunjukkan ketidakcocokan yang cukup besar; sinyal osilasi kecil dapat tertutup oleh komponen lambat dalam loss. P3 telah diimplementasikan dan dievaluasi tetapi belum dapat dinyatakan tervalidasi secara fisik. Sensitivitas batas tau menunjukkan bahwa estimasi tau bergantung pada batas fisik yang dipilih.

## UCI 270 — B1–B3

- 13910 sampel; 1689 berlabel (batch 1–2); 12221 hanya fitur pada training (batch 3–10).
- Akurasi router gas di batch 3–10: 43.79%.
- Model pandu fisika memperbaiki batch [9, 10], memburuk pada batch [3, 4, 5, 6, 7, 8].

| Batch | RMSE relatif data-only (%) | RMSE relatif pandu fisika (%) |
|---:|---:|---:|
| 3 | 33.79 | 61.42 |
| 4 | 50.92 | 101.44 |
| 5 | 28.58 | 52.29 |
| 6 | 82.23 | 180.88 |
| 7 | 68.27 | 86.64 |
| 8 | 86.97 | 126.62 |
| 9 | 53.74 | 49.15 |
| 10 | 105.21 | 98.57 |

Drift dan konsentrasi memiliki ambiguitas: perubahan log(c) dapat diimbangi oleh pergeseran delta, khususnya pada batch tanpa label. Batasan kelicinan saja tidak menjamin identifiabilitas. Router yang salah juga memasukkan fitur ke model gas yang keliru. Karena itu hasil negatif pada sebagian batch merupakan hasil eksperimen yang harus dilaporkan, bukan disembunyikan.

## Gambar

26 grafik PNG dan jumlah yang sama PDF vektor. Semua dibuat menggunakan Gnuplot, dan skrip .gp disertakan.

## Kekurangan yang masih perlu perhatian

- Rekonstruksi Alf/Ahf perlu penyelarasan fase asli jika tersedia, bukan klaim cocok sempurna.
- Validasi frekuensi P3 belum menunjukkan estimasi fisik yang akurat; perlu perbaikan loss berbasis komponen osilasi atau model fisika yang lebih kaya serta pengujian sensitivitas tambahan.
- B2/B3 dijalankan dengan router yang prediksinya masih lemah; perlu peningkatan klasifikasi/drift dan identifikasi constraint.
- Starter kit asli belum tersedia, sehingga import otomatis dosen belum diuji. UCI 322 tidak termasuk paket ini.
