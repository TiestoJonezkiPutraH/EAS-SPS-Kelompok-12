# EAS SPS PINN — Add-on UCI 308 & UCI 270

Paket tambahan untuk repository **EAS-SPS-Kelompok-12**. Tidak mengganti program lama, tidak mencakup UCI 322/P1/P2. Dataset mentah disalin dari arsip proyek yang diberikan, tanpa virtual environment. Hasil CSV, JSON, model PyTorch, serta grafik PNG dan PDF vektor dihasilkan dari data asli. File .gp dapat dijalankan kembali dengan Gnuplot.

## 1. Cara menjalankan di Windows VS Code

Ekstrak ZIP, masuk ke direktori `EAS_SPS_UCI270_308` dengan terminal PowerShell, lalu:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Jika PyTorch perlu dipasang sebagai CPU secara khusus:

```powershell
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

Pasang Gnuplot dari https://www.gnuplot.info/download.html (Windows) dan pilih opsi penambahan ke PATH jika tersedia. Verifikasi dengan `gnuplot --version`. Jika executable belum masuk PATH, set variabel `GNUPLOT` ke lokasi penuh gnuplot.exe yang benar di laptop, contoh:

```powershell
$env:GNUPLOT = "C:\Program Files\gnuplot\bin\gnuplot.exe"
```

Satu perintah seluruh bagian:

```powershell
python run_all.py
```

Atau per bagian berdasarkan modul:

```powershell
python run_all.py --part 308-signal
python run_all.py --part 308-pinn
python run_all.py --part 270
python run_all.py --part plots
python run_all.py --part check
```

Default 1.200 epoch P3 per eksperimen, 700 epoch per model bonus per gas; CPU digunakan. `--p3-epochs` dan `--bonus-epochs` tersedia untuk eksperimen ulang. Output tersimpan di `results/`. Jangan mengganti hasil dalam ZIP dengan hasil smoke test epoch rendah jika ingin menggunakan angka di ringkasan.

Untuk menggunakan folder data repo yang sudah tersedia, sebelum menjalankan, set `$env:EAS_DATA` ke path absolut direktori `data` pada repo utama. Data paket sendiri dipakai apabila variabel ini kosong/tidak diset.

## 2. Pemetaan implementasi terhadap modul

| Poin | Kode | Output |
|---|---|---|
| 1.6 DFT dan harmonik | src/uci308_signal.py, src/dsp.py | results/uci308/dft.csv, harmonics.csv |
| 1.6 Butterworth LPF/HPF orde 3, zero phase, median | src/dsp.py, src/uci308_signal.py | filter_response.csv, filtered_sensor7.csv |
| 1.6 Rekonstruksi 13 siklus Alf/Ahf | src/uci308_signal.py | features_reconstructed.csv, signal_metrics.json |
| 4.1 FIR anti-alias dan 25→5 Hz, normalisasi | src/dsp.py, src/uci308_pinn.py | antialias_response.csv, decimated_sensor7.csv |
| 4.2–4.4 P3 autograd, kolokasi, batas fisika, fitting | src/uci308_pinn.py | p3_curves_*.csv, p3_parameters_*.csv, p3_loss_*.csv, model .pt |
| 4.5 Validasi DFT komponen HP, amplitudo dan fase | src/uci308_pinn.py | p3_parameters_*.csv, grafik 308_p3_freq_* |
| 4.6 Tiga kelas, CV tau, sensitivitas batas tau | src/uci308_pinn.py | p3_tau_cv.csv, p3_tau_min_sensitivity.csv |
| B1 EMA dan perbandingan magnitudo | src/uci270_bonus.py | ema_tau.csv, ema_gap.csv |
| B2 Regressor per gas, decoder hukum pangkat, drift | src/uci270_bonus.py | calibration_gas*.csv, drift_gas*.csv, model .pt |
| B3 Baseline dan evaluasi relatif per batch | src/uci270_bonus.py | rmse_by_batch.csv, rmse_by_batch_gas.csv, predictions_heldout.csv |
| Semua grafik | src/make_plots.py dan gnuplot/*.gp | results/figures/*.png, *.pdf |

## 3. Metode dan keputusan implementasi

### UCI 308, 1.6

- DFT eksplisit berdasarkan matriks eksponensial; detrend linier, Hann, jendela 40–170 detik, 3.250 sampel. FFT NumPy hanya verifikasi. Puncak fundamental dicari di 0,05–0,1 Hz; harmonik di sekitar frekuensi acuan, sehingga bukan deteksi buta.
- Median lebar 5, disusul Butterworth digital orde 3 dengan transformasi bilinear. Pemfilteran maju-mundur menggunakan dua cascade IIR dengan kondisi awal konstan dan refleksi ganjil 600 sampel. SciPy digunakan hanya untuk verifikasi numerik. Respons zero-phase adalah kuadrat magnitudo satu lintasan.
- Rekonstruksi sampel exp 102 (eth-1), 13 interval awal dengan periode estimasi DFT 13 s. Ahf menggunakan setengah rentang puncak-ke-puncak, Alf adalah magnitudo LPF pada puncak positif komponen HPF. Metode ini pendekatan terhadap definisi fitur artikel, bukan salinan implementasi asli. Fase awal, kondisi tepi dan definisi amplitudo (fitur referensi dapat bertanda negatif) dapat menyebabkan perbedaan.
- Anti-alias FIR Hamming 161 tap, cutoff 1,8 Hz, konvolusi eksplisit dan downsampling faktor 5. Nyquist baru 2,5 Hz. Verifikasi pembentukan filter dan output dibandingkan SciPy.

### UCI 308, P3

- Tiga kelas: exp 102 ethanol, exp 103 acetone, exp 104 campuran. Setiap model dilatih pada satu pengukuran, bukan evaluasi prediksi out-of-sample. Respons dR/R0 dinormalisasi dengan maksimum absolut setiap sensor setelah desimasi.
- Neural network FourierNet dengan waktu dalam detik, keluaran 16 respons dan masukan laten bersama u(t). Softplus menjaga u(t)>0; K1=1 menghilangkan ambiguitas skala. K positif, tau=tau_min+softplus(parameter). Batas 0,2 s dan alternatif 2 s untuk exp 102. Seed 2026.
- Loss data adalah MSE respons normalisasi; loss fisika adalah MSE residual tau*dy/dt-K*u+y pada 192 titik kolokasi acak. Bobot fisika 0,4 (dipilih sebelum eksperimen). Turunan dihitung menggunakan torch.autograd.grad pada waktu dalam detik.
- Validasi amplitudo dari DFT atas data y terukur dan u hasil model, setelah HPF 0,07 Hz zero phase di rentang 40–170 s. Rasio dibandingkan dengan fungsi alih model orde pertama. Kurva fase teori -atan(2*pi*fb*tau); sensitivitas terhadap log(tau) = -x/(1+x²), menuju nol saat x besar.
- CV memakai simpangan baku sampel (ddof=1) dibagi rerata tau dari 3 kelas. CV kecil dapat dipengaruhi inisialisasi homogen/batas dan tidak membuktikan parameter benar-benar teridentifikasi.
- JSON `results/part4_results.json` memuat tiga kelas dengan tau, K, fb, ratio_measured, ratio_theory sesuai skema Lampiran A dan metrik tambahan. K berlaku pada respons ternormalisasi.

### UCI 270, bonus

- Setiap baris berisi 8 fitur x 16 sensor, total 13.910 sampel. Kode gas 1–6 mengikuti pemetaan modul: ethanol, ethylene, ammonia, acetaldehyde, acetone, toluene. Pemetaan bersandar pada catatan metadata modul dan artikel dataset; jangan mengganti urutan mengikuti tabel UCI yang disebut tertukar dalam modul.
- B1: setelah masukan selisih resistansi nol, e[k]=(1-alpha)e[k-1], dibandingkan dengan peluruhan e[k]=exp(-Ts/tau)e[k-1]. Maka tau=-Ts/ln(1-alpha). Ts tidak terkonfirmasi sehingga dilaporkan tau/Ts dalam sampel. EMA meluruh menuju nol pada kondisi tunak, bukan delta-R tunak langsung. Median gap magnitudo hanya ukuran eksplorasi.
- B2: input log(|DeltaR|) 16 sensor dengan mask ketidakvalidan. Standardisasi menggunakan batch 1–2 saja. Regresi log(c) per gas memakai MLP, decoder fisika alpha+delta(b)+beta*log(c_hat), delta(1)=0. Regresi data-only memiliki arsitektur dan seed yang sama. Loss supervised + 0,25 MSE decoder + 0,08 penalti kuadrat perubahan drift antarbatch. Koefisien decoder asli dikonversi kembali ke satuan log respons.
- Batch 1–2: 1.689 sampel berlabel; batch 3–10: 12.221 sampel, hanya fitur untuk penyesuaian decoder (transduktif). Router Random Forest dilatih dari fitur dan identitas gas batch 1–2 saja untuk memilih model per gas pada batch lanjut; label gas dan konsentrasi batch lanjut baru dipakai di fungsi evaluasi. Karena router rentan drift, hasil regresi gabungan juga bergantung pada kualitas klasifikasi. Toluena tidak memperoleh alokasi unlabeled pada eksperimen router ini.
- B3: RMSE relatif = RMSE(ppmv)/rerata konsentrasi aktual pada kelompok batch atau batch-gas; definisi sama untuk kedua model. Nilai dapat melebihi 100%. Label konsentrasi uji tidak digunakan dalam training maupun pemilihan hyperparameter. Parameter eksperimen ditetapkan sebelum pelatihan; tidak ada tuning pada hasil uji.

## 4. Integrasi repository

Ini paket tambahan mandiri, **bukan starter kit asli dosen**. File asli starter kit `eas_data.py`, `eas_physics.py`, dan `eas_pinn.py` tidak tersedia pada arsip yang diperiksa; karena itu tanda tangan fungsi penilaian otomatis belum diuji. Jika starter kit resmi tersedia, port fungsi DSP, model P3, dan model bonus ke fungsi TODO kit tanpa mengganti tanda tangan.

Untuk menghindari menimpa kode rekan, simpan direktori paket di repo utama sebagai folder baru. Karena data UCI 270 dan 308 sudah ada di repo, Anda boleh tidak menggandakan folder `data` paket (set EAS_DATA ke folder data repo utama). Jangan ikutkan .venv. Tinjau git status sebelum commit.

## 5. Referensi

- Modul EAS Sistem Pengolahan Sinyal Ganjil 2026/2027, bagian 5.1, 5.4, 5.5, 6 dan Lampiran A.
- A. Ziyatdinov et al., *Data set from gas sensor array under flow modulation*, Data in Brief, 2015. https://pmc.ncbi.nlm.nih.gov/articles/PMC4510100/
- Dataset UCI 308, DOI: 10.24432/C5BG7G.
- Dataset UCI 270, DOI: 10.24432/C5MK6M.
