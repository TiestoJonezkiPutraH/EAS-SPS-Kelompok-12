# Analisis Data Sensor Gas Dinamis

Repository ini berisi program analisis untuk dataset **Gas Sensor Array Under Dynamic Gas Mixtures**. Program dikembangkan menggunakan Python untuk melakukan pengolahan data, perhitungan statistik deskriptif, analisis *Exponential Moving Average* (EMA), serta visualisasi respons sensor.

## 1. Struktur Berkas

| Berkas | Deskripsi |
|---|---|
| `analyze_dynamic_gas.py` | Program utama untuk membaca dan menganalisis data sensor, menghitung statistik deskriptif dan EMA, serta menghasilkan visualisasi. |
| `requirements.txt` | Daftar pustaka Python yang diperlukan untuk menjalankan program. |

## 2. Dataset

Dataset disimpan dalam format ZIP dan dibaca secara langsung oleh program. Dengan demikian, pengguna tidak perlu mengekstrak berkas data berukuran besar secara manual.

Berkas dataset yang digunakan pada konfigurasi awal program adalah:

`gas+sensor+array+under+dynamic+gas+mixtures (1).zip`

**Catatan:** Berkas dataset tidak disertakan dalam repository karena ukurannya sekitar 369 MB, sedangkan batas ukuran satu berkas pada GitHub untuk unggahan biasa adalah 100 MB. Letakkan berkas ZIP pada direktori kerja program atau masukkan lokasi berkas sebagai argumen saat menjalankan program.

## 3. Persiapan Lingkungan

Pastikan Python telah terpasang. Selanjutnya, pasang seluruh pustaka yang dibutuhkan dengan perintah berikut:

```bash
python -m pip install -r requirements.txt
```

## 4. Menjalankan Program

Jalankan program melalui terminal atau command prompt:

```bash
python analyze_dynamic_gas.py "gas+sensor+array+under+dynamic+gas+mixtures (1).zip"
```

Apabila nama atau lokasi berkas dataset berbeda, sesuaikan argumen dengan lokasi berkas ZIP yang digunakan.

## 5. Keluaran Program

Setelah proses analisis selesai, program akan membuat direktori `results_dynamic_gas/` yang terdiri atas dua subdirektori berikut.

### 5.1 Direktori `csv/`

Direktori ini berisi hasil pengolahan data dalam format CSV dan TXT, meliputi:

- Statistik deskriptif setiap variabel, berupa jumlah data, nilai rata-rata, standar deviasi, nilai minimum, dan nilai maksimum.
- Data sampel yang digunakan untuk menyusun grafik.
- Perhitungan konstanta waktu teoretis EMA untuk setiap nilai `alpha`.
- Nilai akhir EMA pada masing-masing kanal sensor.
- Informasi ringkas mengenai dataset yang diproses.

### 5.2 Direktori `figures/`

Direktori ini berisi visualisasi hasil analisis, meliputi:

- Profil konsentrasi gas terhadap waktu.
- Respons gabungan 16 kanal sensor terhadap waktu.
- Visualisasi terpisah untuk setiap kanal sensor dalam susunan 4 × 4.
- Distribusi nilai pembacaan pada setiap kanal sensor menggunakan boxplot.
- Hubungan antara nilai `alpha` dan konstanta waktu EMA.

## 6. Metode Analisis EMA

Program menghitung EMA menggunakan tiga nilai parameter `alpha`, yaitu 0,001; 0,01; dan 0,1. Perhitungan dilakukan pada seluruh data sensor dan dipertahankan secara berkelanjutan ketika data dibaca dalam beberapa bagian (*chunks*).

Nilai konstanta waktu teoretis dihitung menggunakan persamaan:

```
tau = (1 - alpha) / alpha
```

Nilai `alpha` yang lebih kecil menghasilkan pemulusan yang lebih kuat dan respons yang lebih lambat terhadap perubahan data. Sebaliknya, nilai `alpha` yang lebih besar membuat EMA lebih responsif terhadap perubahan pembacaan sensor.

## 7. Batasan Analisis

Program ini berfokus pada analisis statistik deskriptif, perhitungan EMA, dan visualisasi data sensor. Program belum mencakup pelatihan maupun evaluasi model pembelajaran mesin untuk memprediksi konsentrasi gas. Oleh karena itu, keluaran EMA yang disimpan merupakan nilai akhir hasil pemulusan pada setiap kanal sensor, bukan hasil prediksi konsentrasi gas.
