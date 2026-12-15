# EAS SPS - Kelompok 12

Analisis dataset **Gas Sensor Array Under Dynamic Gas Mixtures** menggunakan Python.

## Isi repository

- `analyze_dynamic_gas.py` — membaca file ZIP secara langsung, menghitung statistik deskriptif dan EMA, lalu menghasilkan grafik.
- `requirements.txt` — dependensi Python.

## Dataset

File dataset ZIP tidak disertakan di repository ini karena ukuran unggahan sekitar 369 MB, melebihi batas ukuran file biasa GitHub (100 MB per file). Simpan file ZIP secara lokal dengan nama:

`gas+sensor+array+under+dynamic+gas+mixtures (1).zip`

Jangan ekstrak ZIP; program membaca file TXT/CSV langsung dari dalam arsip.

## Menjalankan

```bash
python -m pip install -r requirements.txt
python analyze_dynamic_gas.py "gas+sensor+array+under+dynamic+gas+mixtures (1).zip"
```

Atau berikan path ZIP sebagai argumen.

## Hasil

Program membuat folder `results_dynamic_gas/` dengan:
- `csv/`: statistik deskriptif, sampel untuk plot, konstanta waktu EMA, dan status EMA akhir.
- `figures/`: profil konsentrasi gas, respons 16 kanal sensor, detail kanal, boxplot, serta grafik alpha terhadap tau.

Catatan: analisis EMA pada script ini merangkum state EMA akhir per kanal; script tidak melatih model prediksi konsentrasi gas.
