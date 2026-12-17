# UCI 322 — System Identification + PINN

Folder ini menambahkan eksperimen System Identification dan Physics-Informed Neural Network (PINN) untuk dataset UCI 322, tanpa mengubah analisis gas sensor yang sudah ada di repository utama.

## Dataset
Letakkan file sumber pada folder `data/`:
- `ethylene_CO.txt`
- `ethylene_methane.txt`

File mentah tidak disertakan di GitHub karena ukurannya besar. Dataset UCI 322 umumnya berisi waktu, dua konsentrasi gas, dan 16 kanal respons sensor. **Periksa format file sumber yang diunduh sebelum menjalankan kode.** Loader di paket ini mengasumsikan 19 kolom numerik tanpa header: waktu, gas pertama, ethylene, dan 16 sensor.

## Instalasi
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Alur menjalankan
Jalankan perintah dari folder `UCI322_SystemID_PINN/`:
```bash
python src/01_preprocess.py --input data/ethylene_CO.txt --mixture co
python src/02_system_identification.py --input results/co_preprocessed.csv
python src/03_train_pinn.py --input results/co_preprocessed.csv --mixture co --epochs 100
python src/04_evaluate.py --input results/co_preprocessed.csv --model results/co_pinn.pt --mixture co
```
Untuk campuran methane, ganti input menjadi `data/ethylene_methane.txt` dan nilai mixture menjadi `methane`.

## Metode
1. Validasi kolom, pembersihan nilai tidak valid, dan visualisasi input gas serta respons sensor.
2. Identifikasi model dinamis orde satu: tau·dy/dt + y = k1·u1 + k2·u2 + b.
3. Pelatihan forward PINN dengan data loss dan physics loss.
4. Evaluasi prediksi pada bagian waktu terakhir menggunakan MAE, RMSE, dan R².

## Catatan metodologi
- Data dibagi secara kronologis, bukan diacak.
- Turunan PINN dikonversi dari waktu terstandardisasi ke satuan waktu fisik (detik); residual fisika dihitung dalam skala keluaran sensor fisik.
- Model ini adalah baseline forward untuk respons sensor, bukan model estimasi konsentrasi P2 yang sudah tervalidasi.
- Periksa pemetaan kolom dan satuan pada dokumentasi dataset sebelum interpretasi.
- Hasil eksperimen hanya sah setelah pipeline dijalankan pada dataset asli. Jangan menganggap contoh atau file keluaran sebagai hasil yang telah direplikasi.
