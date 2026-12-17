# Panduan pembahasan laporan UCI 322

1. Deskripsi dataset, sumber data, campuran gas, dan konfigurasi eksperimen.
2. Preprocessing: validasi jumlah kolom, missing value, duplikasi waktu, dan pembagian data.
3. Karakteristik sinyal: input konsentrasi gas dan 16 respons sensor.
4. Identifikasi sistem: model orde satu, estimasi konstanta waktu (tau), gain, baseline, dan residual.
5. PINN: arsitektur jaringan, data loss, physics loss, serta persamaan fisika yang digunakan.
6. Evaluasi: MAE, RMSE, R², grafik aktual vs prediksi, dan residual fisika.
7. Diskusi: validitas model, keterbatasan asumsi orde satu, pengaruh preprocessing, serta generalisasi antar campuran.

## Batasan
Paket ini menyediakan baseline kode. Validasi eksperimen, pemilihan sensor, pemilihan cutoff filter, pengujian beberapa seed, ablation, dan evaluasi generalisasi tetap perlu dilakukan. Jangan mengklaim keberhasilan sebelum pipeline dijalankan dan hasil aktual diperiksa.
