# Analisis Data Sensor Gas Dinamis

## Informasi Kelompok

- **Kelompok:** 12
- **Kelas:** 3C
- **Dosen Pengampu:** Ahmad Radhy, S.Si., M.Si.

## Identitas Kelompok

| Nama Anggota | NRP |
|---|---:|
| Junian Akhas Natasaleh | 2042251004 |
| Debora Etna Sari | 2042251024 |
| Tiesto Jonezki Putra Hitipeuw | 2042251100 |

Repository ini berisi program analisis untuk tiga dataset, yaitu **UCI 270**, **UCI 308**, dan **UCI 322 (Gas Sensor Array Under Dynamic Gas Mixtures)**. Program dikembangkan menggunakan Python untuk melakukan pengolahan data, perhitungan statistik deskriptif, analisis *Exponential Moving Average* (EMA), serta visualisasi respons sensor.

## 1. Struktur Repository

| Direktori/Berkas | Deskripsi |
|---|---|
| `data/uci270/` | Dataset UCI 270 yang terdiri atas 10 berkas batch (`batch1.dat`–`batch10.dat`). |
| `data/uci308/` | Dataset UCI 308 yang berisi data sinyal mentah (`rawdata.csv.gz`) dan data fitur (`features.csv`). |
| `data/uci322/` atau arsip ZIP sumber | Dataset UCI 322, yaitu Gas Sensor Array Under Dynamic Gas Mixtures. |
| `src/` | Kumpulan program Python untuk pemeriksaan dataset, analisis EMA, analisis fitur, analisis steady-state, audit data, persiapan data, visualisasi, dan analisis DFT. |
| `results/` | Hasil pengolahan berupa CSV, ringkasan, audit, serta grafik. |
| `analyze_dynamic_gas.py` | Program analisis dataset gas dinamis yang digunakan pada pengerjaan sebelumnya. |
| `requirements.txt` | Daftar pustaka Python yang diperlukan. |

## 2. Dataset dan Informasi Datasheet

Repository ini menggunakan tiga dataset, yaitu **UCI 270**, **UCI 308**, dan **UCI 322**. Dataset UCI 322 merupakan dataset Gas Sensor Array Under Dynamic Gas Mixtures.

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

### 2.3 Dataset UCI 322 — Gas Sensor Array Under Dynamic Gas Mixtures

Dataset **UCI 322 (Gas Sensor Array Under Dynamic Gas Mixtures)** disediakan dalam berkas ZIP `gas+sensor+array+under+dynamic+gas+mixtures (1).zip`. Setelah diperiksa, arsip tersebut berisi dua berkas data teks:

| Berkas | Campuran gas yang direkam | Kolom konsentrasi |
|---|---|---|
| `ethylene_CO.txt` | Karbon monoksida (CO) dan etilena (ethylene) | CO (ppm) dan ethylene (ppm) |
| `ethylene_methane.txt` | Metana (methane) dan etilena (ethylene) | Methane (ppm) dan ethylene (ppm) |

Karakteristik struktur data yang dapat diidentifikasi dari kedua berkas:
- **Jumlah kanal sensor:** 16 kanal pembacaan pada setiap titik waktu.
- **Variabel utama:** waktu dalam detik, konsentrasi masing-masing gas dalam ppm, dan pembacaan 16 kanal sensor.
- **Format data:** berkas teks dengan satu baris header dan data numerik yang dipisahkan oleh spasi/whitespace.
- **Ukuran arsip ZIP:** sekitar 369 MB; ukuran masing-masing berkas teks setelah diekstrak sekitar 640 MB.
- **Contoh berkas:** `ethylene_CO.txt` dan `ethylene_methane.txt`.

**Catatan datasheet:** informasi di atas menjelaskan susunan dan isi dataset, bukan spesifikasi perangkat keras sensor. Nama/model sensor, identitas material sensor untuk setiap kanal, satuan fisik keluaran kanal, rentang ukur, dan detail kalibrasi tidak dapat dipastikan hanya dari header dan isi dua berkas tersebut. Karena itu, spesifikasi pabrikan tidak diasumsikan.

### 2.4 Preprocessing Dataset UCI 322

Dataset UCI 322 diproses terlebih dahulu menggunakan Python sebelum hasilnya digunakan pada tahap pengolahan lanjutan dengan Rust. Berkas sumber menggunakan satu baris deskripsi di bagian awal, kemudian diikuti baris pengukuran dengan 19 nilai numerik yang dipisahkan whitespace: waktu, dua konsentrasi gas, dan 16 kanal sensor.

Program preprocessing tersedia pada `scripts/preprocess_uci322.py`. Program membaca arsip ZIP secara streaming (tanpa memuat seluruh dataset ke RAM), memvalidasi jumlah kolom dan nilai numerik, lalu membagi data valid menjadi beberapa CSV dengan ukuran bagian yang dapat ditentukan. Baris yang malformed, tidak lengkap, atau memiliki nilai non-numerik dilewati dan dihitung dalam manifest.

**Catatan:** preprocessing awal ini tidak menghapus outlier, tidak melakukan normalisasi, filtering, atau resampling. Seluruh pengukuran numerik yang valid dipertahankan agar transformasi lanjutan dapat ditentukan dan didokumentasikan pada tahap analisis berikutnya.

Jalankan dari direktori utama repository:

```bash
python scripts/preprocess_uci322.py --input "gas+sensor+array+under+dynamic+gas+mixtures (1).zip" --output data/uci322_preprocessed --chunk-rows 100000
```

Struktur keluaran:

```text
data/uci322_preprocessed/
├── ethylene_CO/
│   ├── ethylene_CO_part_001.csv
│   └── ...
├── ethylene_methane/
│   ├── ethylene_methane_part_001.csv
│   └── ...
└── preprocessing_manifest.json
```

Setiap CSV memiliki header yang konsisten: `time_seconds`, kolom konsentrasi gas, dan `sensor_01` sampai `sensor_16`. File CSV hasil preprocessing disiapkan sebagai input untuk tahap Rust. Karena ukuran total hasil pecahan dapat sangat besar, file hasil generasi tidak dimasukkan ke GitHub; program, instruksi, dan manifest hasil eksekusi dapat disimpan di repository, sedangkan dataset dan hasil CSV dikelola secara lokal atau melalui penyimpanan data khusus.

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

Jalankan perintah dari direktori utama repository. Pastikan pustaka pada `requirements.txt` sudah terpasang.

### Pemeriksaan Dataset

Untuk memeriksa dataset UCI 270:

```bash
python src/inspect_dataset.py
```

Untuk memeriksa dataset UCI 308:

```bash
python src/inspect_uci308.py
python src/inspect_uci308_features.py
```

### Analisis

Program analisis dijalankan sesuai kebutuhan tahapan yang ingin dilakukan. Beberapa berkas utama yang tersedia di direktori `src/` antara lain:

- `analyze_ema.py` dan `compare_ema.py`: analisis serta perbandingan EMA.
- `analyze_features.py`: analisis fitur sensor.
- `analyze_steady_state.py`: analisis kondisi steady-state.
- `prepare_power_law.py` dan `audit_power_law.py`: persiapan serta audit data untuk analisis power law.
- `analyze_uci308_dft.py`: analisis frekuensi sinyal UCI 308 menggunakan DFT.
- `plot_uci270_results.py`: visualisasi hasil UCI 270.

Contoh menjalankan salah satu program:

```bash
python src/analyze_ema.py
```

## 6. Hasil Pengolahan

Hasil analisis disimpan pada direktori `results/`. Berkas keluaran yang tersedia mencakup:

- Tabel statistik dan ringkasan dataset.
- Hasil perhitungan EMA dan perbandingan nilai `alpha`.
- Hasil analisis fitur dan kondisi steady-state.
- Hasil audit serta persiapan data untuk analisis power law.
- Hasil analisis spektrum DFT untuk dataset UCI 308.
- Grafik dan visualisasi hasil pengolahan pada subdirektori `results/figures/`.

Nama berkas keluaran mengikuti tahapan analisis yang dijalankan.

## 7. Catatan

- Dataset UCI 270, UCI 308, dan UCI 322 digunakan dalam repository. Arsip sumber UCI 322 dapat disimpan secara lokal karena ukurannya besar.
- Jalankan program dari direktori utama repository agar lokasi data dan hasil dapat ditemukan sesuai konfigurasi path pada kode.
- Informasi jumlah data, sensor, fitur, dan sampling rate pada README ini merujuk pada hasil pemeriksaan struktur dataset dan konfigurasi program. Informasi tersebut bukan pengganti spesifikasi pabrikan sensor.


## 8. Pengembangan Tambahan: System Identification + PINN pada UCI 322

Sebagai pengembangan terpisah dari analisis gas sensor yang sudah ada, repository ini juga menyediakan baseline **System Identification dan Physics-Informed Neural Network (PINN)** pada folder [`UCI322_SystemID_PINN/`](UCI322_SystemID_PINN/). Folder ini berisi preprocessing, estimasi parameter model dinamis orde satu, pelatihan PINN, evaluasi prediksi, serta panduan laporan.

Dataset mentah tidak disimpan ulang di folder tambahan karena ukuran file UCI 322 besar. Ikuti instruksi pada README folder tersebut untuk menyiapkan dataset dan menjalankan pipeline. Kode PINN juga memuat konversi turunan dari waktu terstandardisasi ke satuan waktu fisik. Hasil eksperimen tetap harus diperoleh dengan menjalankan kode pada dataset asli; folder ini tidak menyatakan hasil pelatihan telah tervalidasi.
