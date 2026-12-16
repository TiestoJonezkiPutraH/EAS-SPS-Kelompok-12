# Analisis Data Sensor Gas Dinamis

## Identitas Kelompok

| Nama Anggota | NRP |
|---|---:|
| Junian Akhas Natasaleh | 2042251004 |
| Debora Etna Sari | 2042251024 |
| Tiesto Jonezki Putra Hitipeuw | 2042251100 |

Repository ini berisi program analisis untuk dataset **Gas Sensor Array Under Dynamic Gas Mixtures**. Program dikembangkan menggunakan Python untuk melakukan pengolahan data, perhitungan statistik deskriptif, analisis *Exponential Moving Average* (EMA), serta visualisasi respons sensor.

## 1. Struktur Repository

| Direktori/Berkas | Deskripsi |
|---|---|
| `data/uci270/` | Dataset UCI 270 yang terdiri atas 10 berkas batch (`batch1.dat`–`batch10.dat`). |
| `data/uci308/` | Dataset UCI 308 yang berisi data sinyal mentah (`rawdata.csv.gz`) dan data fitur (`features.csv`). |
| `src/` | Kumpulan program Python untuk pemeriksaan dataset, analisis EMA, analisis fitur, analisis steady-state, audit data, persiapan data, visualisasi, dan analisis DFT. |
| `results/` | Hasil pengolahan berupa CSV, ringkasan, audit, serta grafik. |
| `analyze_dynamic_gas.py` | Program analisis dataset gas dinamis yang digunakan pada pengerjaan sebelumnya. |
| `requirements.txt` | Daftar pustaka Python yang diperlukan. |

## 2. Dataset dan Informasi Datasheet

Repository ini menggunakan dua dataset, yaitu **UCI 270** dan **UCI 308**. Berkas dataset telah tersedia di dalam direktori `data/` pada repository.

### 2.1 Dataset UCI 270

Dataset UCI 270 tersusun atas 10 batch data dengan format `.dat`. Berdasarkan pemeriksaan struktur berkas menggunakan program `src/inspect_dataset.py`, setiap baris data memuat label gas, konsentrasi, dan 128 fitur sensor.

Informasi yang teridentifikasi:
- **Jumlah batch:** 10 batch.
- **Jumlah sampel:** 13.910 baris.
- **Jumlah fitur:** 128 fitur pada setiap sampel.
- **Label gas:** Ethanol, Ethylene, Ammonia, Acetaldehyde, Acetone, dan Toluene.
- **Informasi konsentrasi:** disimpan bersama label pada setiap baris data.

### 2.2 Dataset UCI 308

Dataset UCI 308 memiliki dua berkas utama, yaitu `rawdata.csv.gz` untuk sinyal mentah dan `features.csv` untuk fitur hasil ekstraksi. Berdasarkan pemeriksaan berkas dengan program `src/inspect_uci308.py` dan `src/inspect_uci308_features.py`, karakteristik datanya adalah:

- **Jumlah sensor:** 16 sensor.
- **Jumlah eksperimen/sampel:** 58.
- **Data sinyal mentah:** 928 baris pengukuran dengan 7.500 titik sinyal (`dR_t1`–`dR_t7500`) pada setiap baris.
- **Sampling rate:** 25 Hz, sesuai parameter yang digunakan pada program pemeriksaan.
- **Berkas fitur:** 58 baris dan 439 kolom, termasuk metadata serta fitur sensor.
- **Fitur sensor:** 416 fitur yang tersusun dari 16 sensor, 13 siklus, dan dua jenis fitur (`Alf` dan `Ahf`).
- **Gas/kondisi yang tercatat:** air, ethanol, acetone, dan campuran gas.
- **Metadata pengukuran:** antara lain batch, konsentrasi acetone (`ace_conc`), konsentrasi ethanol (`eth_conc`), gas, dan label eksperimen.

**Catatan datasheet:** informasi di atas merupakan karakteristik struktur dan isi berkas dataset yang dapat diverifikasi dari data serta kode pemeriksaan di repository. Informasi tersebut tidak dimaksudkan sebagai spesifikasi pabrikan sensor. Model sensor, rentang ukur fisik, satuan keluaran sensor, dan spesifikasi kalibrasi tidak ditetapkan apabila tidak tercantum secara eksplisit pada dokumen datasheet sumber.

## 3. Ruang Lingkup Pengolahan dan Analisis

Program dalam direktori `src/` mencakup beberapa tahapan berikut:

- Pemeriksaan struktur, kelengkapan, distribusi label, batch, dan kualitas dataset.
- Analisis *Exponential Moving Average* (EMA) dengan beberapa nilai `alpha`.
- Analisis dan perbandingan fitur sensor.
- Analisis kondisi steady-state.
- Audit ketersediaan data dan cakupan data untuk pelatihan.
- Persiapan data konsentrasi untuk analisis *power law*.
- Analisis sinyal UCI 308 menggunakan *Discrete Fourier Transform* (DFT).
- Pembuatan tabel CSV, ringkasan hasil, dan visualisasi.

## 4. Persiapan Lingkungan

Pastikan Python telah terpasang. Selanjutnya, pasang seluruh pustaka yang dibutuhkan dengan perintah berikut:

```bash
python -m pip install -r requirements.txt
```

## 5. Menjalankan Program

Jalankan program melalui terminal atau command prompt:

```bash
python analyze_dynamic_gas.py "gas+sensor+array+under+dynamic+gas+mixtures (1).zip"
```

Apabila nama atau lokasi berkas dataset berbeda, sesuaikan argumen dengan lokasi berkas ZIP yang digunakan.

## 6. Keluaran Program

Setelah proses analisis selesai, program akan membuat direktori `results_dynamic_gas/` yang terdiri atas dua subdirektori berikut.

### 6.1 Direktori `csv/`

Direktori ini berisi hasil pengolahan data dalam format CSV dan TXT, meliputi:

- Statistik deskriptif setiap variabel, berupa jumlah data, nilai rata-rata, standar deviasi, nilai minimum, dan nilai maksimum.
- Data sampel yang digunakan untuk menyusun grafik.
- Perhitungan konstanta waktu teoretis EMA untuk setiap nilai `alpha`.
- Nilai akhir EMA pada masing-masing kanal sensor.
- Informasi ringkas mengenai dataset yang diproses.

### 6.2 Direktori `figures/`

Direktori ini berisi visualisasi hasil analisis, meliputi:

- Profil konsentrasi gas terhadap waktu.
- Respons gabungan 16 kanal sensor terhadap waktu.
- Visualisasi terpisah untuk setiap kanal sensor dalam susunan 4 × 4.
- Distribusi nilai pembacaan pada setiap kanal sensor menggunakan boxplot.
- Hubungan antara nilai `alpha` dan konstanta waktu EMA.

## 7. Metode Analisis EMA

Program menghitung EMA menggunakan tiga nilai parameter `alpha`, yaitu 0,001; 0,01; dan 0,1. Perhitungan dilakukan pada seluruh data sensor dan dipertahankan secara berkelanjutan ketika data dibaca dalam beberapa bagian (*chunks*).

Nilai konstanta waktu teoretis dihitung menggunakan persamaan:

```
tau = (1 - alpha) / alpha
```

Nilai `alpha` yang lebih kecil menghasilkan pemulusan yang lebih kuat dan respons yang lebih lambat terhadap perubahan data. Sebaliknya, nilai `alpha` yang lebih besar membuat EMA lebih responsif terhadap perubahan pembacaan sensor.

## 8. Batasan Analisis

Program ini berfokus pada analisis statistik deskriptif, perhitungan EMA, dan visualisasi data sensor. Program belum mencakup pelatihan maupun evaluasi model pembelajaran mesin untuk memprediksi konsentrasi gas. Oleh karena itu, keluaran EMA yang disimpan merupakan nilai akhir hasil pemulusan pada setiap kanal sensor, bukan hasil prediksi konsentrasi gas.
