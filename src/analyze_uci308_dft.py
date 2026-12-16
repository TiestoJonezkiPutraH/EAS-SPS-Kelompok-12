
from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# 1. KONFIGURASI PROJECT
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "uci308"
RESULT_DIR = ROOT / "results"

RESULT_DIR.mkdir(parents=True, exist_ok=True)

# Pilih berdasarkan Experiment ID, bukan Sample ID
TARGET_EXP = 102

# Parameter sampling
FS = 25.0

# Jendela analisis
START_TIME = 40.0
END_TIME = 170.0

# Batas frekuensi spektrum
F_MAX = 0.6

# Frekuensi respirasi teoritis
EXPECTED_FB = 0.075


# ============================================================
# 2. MEMBACA DATASET UCI 308
# ============================================================

print("=" * 65)
print("ANALISIS DFT DATASET UCI 308")
print("=" * 65)

raw_file = DATA_DIR / "rawdata.csv.gz"

if not raw_file.exists():
    raise FileNotFoundError(
        f"Dataset tidak ditemukan: {raw_file}"
    )

raw = pd.read_csv(
    raw_file,
    compression="gzip"
)

print("\nDataset berhasil dibaca.")
print("Dimensi raw data:", raw.shape)


# ============================================================
# 3. MEMILIH SAMPLE BERDASARKAN EXPERIMENT ID
# ============================================================

exp_values = pd.to_numeric(
    raw["exp"],
    errors="coerce"
)

matched = raw.loc[
    exp_values == TARGET_EXP,
    "sample"
].dropna().unique()

if len(matched) != 1:
    raise ValueError(
        f"Experiment ID {TARGET_EXP} tidak ditemukan "
        f"atau memiliki lebih dari satu Sample ID. "
        f"Hasil: {matched}"
    )

SAMPLE_ID = matched[0]

data = raw[
    raw["sample"] == SAMPLE_ID
].copy()

if data.empty:
    raise ValueError(
        f"Sample ID {SAMPLE_ID} tidak ditemukan."
    )

data = data.sort_values(
    "sensor"
).reset_index(drop=True)


# ============================================================
# 4. IDENTIFIKASI KOLOM SINYAL
# ============================================================

signal_cols = []

for col in raw.columns:

    match = re.fullmatch(r"dR_t(\d+)", str(col))

    if match:
        signal_cols.append(col)

# Urutkan berdasarkan nomor waktu
signal_cols.sort(
    key=lambda col: int(
        re.fullmatch(r"dR_t(\d+)", col).group(1)
    )
)

if len(data) != 16:
    raise ValueError(
        f"Jumlah sensor seharusnya 16, "
        f"ditemukan {len(data)}."
    )

if len(signal_cols) != 7500:
    raise ValueError(
        f"Jumlah titik sinyal seharusnya 7500, "
        f"ditemukan {len(signal_cols)}."
    )

print("\nIDENTITAS SAMPEL")
print("Experiment ID:", TARGET_EXP)
print("Sample ID:", SAMPLE_ID)
print("Batch:", data["batch"].iloc[0])
print("Lab:", data["lab"].iloc[0])
print("Gas:", data["gas"].iloc[0])
print("Jumlah sensor:", len(data))
print("Jumlah titik sinyal:", len(signal_cols))


# ============================================================
# 5. MENGAMBIL SINYAL 40-170 DETIK
# ============================================================

start_idx = int(START_TIME * FS)
end_idx = int(END_TIME * FS)

signals = data[signal_cols].to_numpy(
    dtype=float
).T

if not np.isfinite(signals).all():
    raise ValueError(
        "Terdapat nilai NaN atau infinite pada sinyal."
    )

signals = signals[start_idx:end_idx, :]

N = signals.shape[0]

time = np.arange(N) / FS

if N < 2:
    raise ValueError("Jumlah titik analisis tidak mencukupi.")

print("\nJENDELA ANALISIS")
print("Waktu awal:", START_TIME, "detik")
print("Waktu akhir:", END_TIME, "detik")
print("Durasi:", END_TIME - START_TIME, "detik")
print("Jumlah titik:", N)

frequency_resolution = FS / N

print(
    "Resolusi frekuensi:",
    round(frequency_resolution, 6),
    "Hz"
)


# ============================================================
# 6. DETRENDING LINEAR
# ============================================================

print("\nMelakukan detrending linear...")

detrended = np.zeros_like(signals)

for i in range(signals.shape[1]):

    coefficients = np.polyfit(
        time,
        signals[:, i],
        1
    )

    trend = np.polyval(
        coefficients,
        time
    )

    detrended[:, i] = (
        signals[:, i] - trend
    )


# ============================================================
# 7. WINDOWING HANN
# ============================================================

print("Menerapkan jendela Hann...")

n = np.arange(N)

hann = (
    0.5 -
    0.5 * np.cos(
        2 * np.pi * n / (N - 1)
    )
)

windowed = (
    detrended * hann[:, None]
)


# ============================================================
# 8. PERHITUNGAN DFT LANGSUNG
# ============================================================

print("Menghitung DFT...")

k_max = int(
    np.floor(F_MAX * N / FS)
)

k = np.arange(k_max + 1)

frequencies = k * FS / N

# Matriks basis DFT
basis = np.exp(
    -2j * np.pi *
    np.outer(k, n) / N
)

# DFT untuk seluruh 16 sensor
dft = basis @ windowed

# Magnitudo spektrum satu sisi
magnitude = (
    np.abs(dft) * 2 / np.sum(hann)
)

# Koreksi komponen DC dan Nyquist jika tersedia
magnitude[0, :] /= 2

if N % 2 == 0 and k_max == N // 2:
    magnitude[-1, :] /= 2

print("DFT selesai.")
print("Jumlah frekuensi:", len(frequencies))


# ============================================================
# 9. NORMALISASI SPEKTRUM PER SENSOR
# ============================================================

print("Melakukan normalisasi spektrum...")

valid_band = (
    (frequencies >= 0.02) &
    (frequencies <= F_MAX)
)

normalized = magnitude.copy()

for i in range(normalized.shape[1]):

    maximum = np.max(
        magnitude[valid_band, i]
    )

    if maximum > 0:

        normalized[:, i] /= maximum

# Rata-rata spektrum 16 sensor
mean_spectrum = np.mean(
    normalized,
    axis=1
)


# ============================================================
# 10. IDENTIFIKASI FREKUENSI FUNDAMENTAL DAN HARMONIK
# ============================================================

print("\nMENGIDENTIFIKASI FREKUENSI...")

harmonic_results = []

for harmonic in range(1, 4):

    expected_frequency = (
        harmonic * EXPECTED_FB
    )

    band = (
        (frequencies >= expected_frequency - 0.025) &
        (frequencies <= expected_frequency + 0.025)
    )

    indices = np.where(band)[0]

    if len(indices) == 0:
        continue

    peak_index = indices[
        np.argmax(mean_spectrum[indices])
    ]

    detected_frequency = frequencies[
        peak_index
    ]

    harmonic_results.append({

        "harmonic": harmonic,

        "expected_frequency_hz":
            expected_frequency,

        "detected_frequency_hz":
            detected_frequency,

        "normalized_magnitude":
            mean_spectrum[peak_index]

    })

frequency_table = pd.DataFrame(
    harmonic_results
)

print("\nHASIL FREKUENSI FUNDAMENTAL DAN HARMONIK")

print(
    frequency_table.to_string(
        index=False
    )
)


# ============================================================
# 11. FREKUENSI DOMINAN SETIAP SENSOR
# ============================================================

print("\nMENGANALISIS 16 SENSOR...")

sensor_results = []

fundamental_band = (
    (frequencies >= 0.05) &
    (frequencies <= 0.10)
)

indices = np.where(
    fundamental_band
)[0]

if len(indices) == 0:
    raise ValueError(
        "Tidak ditemukan bin frekuensi fundamental."
    )

for i in range(normalized.shape[1]):

    peak_index = indices[
        np.argmax(
            normalized[indices, i]
        )
    ]

    sensor_results.append({

        "sensor": data["sensor"].iloc[i],

        "fundamental_frequency_hz":
            frequencies[peak_index],

        "normalized_magnitude":
            normalized[peak_index, i]

    })

sensor_table = pd.DataFrame(
    sensor_results
)

print("\nFREKUENSI FUNDAMENTAL PER SENSOR")

print(
    sensor_table.to_string(
        index=False
    )
)


# ============================================================
# 12. MENYIMPAN HASIL CSV
# ============================================================

print("\nMENYIMPAN HASIL...")

frequency_table.to_csv(
    RESULT_DIR / "uci308_dft_harmonics.csv",
    index=False
)

sensor_table.to_csv(
    RESULT_DIR / "uci308_dft_per_sensor.csv",
    index=False
)

spectrum_df = pd.DataFrame({

    "frequency_hz": frequencies,

    "mean_normalized_magnitude":
        mean_spectrum

})

spectrum_df.to_csv(
    RESULT_DIR / "uci308_dft_spectrum.csv",
    index=False
)


# ============================================================
# 13. GRAFIK SPEKTRUM RATA-RATA 16 SENSOR
# ============================================================

print("Membuat grafik spektrum...")

plt.figure(figsize=(12, 6))

plt.plot(
    frequencies,
    mean_spectrum,
    linewidth=1.5,
    label="Mean normalized spectrum"
)

# Frekuensi teoritis
for harmonic in range(1, 4):

    expected = (
        harmonic * EXPECTED_FB
    )

    plt.axvline(
        expected,
        linestyle=":",
        alpha=0.6,
        label=f"Expected H{harmonic}: {expected:.3f} Hz"
    )

# Frekuensi hasil deteksi
for result in harmonic_results:

    detected = result[
        "detected_frequency_hz"
    ]

    plt.axvline(
        detected,
        linestyle="--",
        alpha=0.8,
        label=(
            f"Detected H{result['harmonic']}: "
            f"{detected:.4f} Hz"
        )
    )

plt.xlabel("Frequency (Hz)")
plt.ylabel("Normalized magnitude")

plt.title(
    f"UCI 308 DFT Spectrum - Experiment {TARGET_EXP}"
)

plt.xlim(0, F_MAX)

plt.grid(
    True,
    alpha=0.3
)

plt.legend()

plt.tight_layout()

plt.savefig(
    RESULT_DIR / "uci308_dft_eth1.png",
    dpi=300
)

plt.show()


# ============================================================
# 14. GRAFIK SPEKTRUM SETIAP SENSOR
# ============================================================

plt.figure(figsize=(13, 7))

for i in range(normalized.shape[1]):

    plt.plot(
        frequencies,
        normalized[:, i],
        linewidth=0.8,
        alpha=0.7,
        label=f"Sensor {data['sensor'].iloc[i]}"
    )

plt.xlabel("Frequency (Hz)")
plt.ylabel("Normalized magnitude")

plt.title(
    "DFT Spectrum - 16 Individual Sensors"
)

plt.xlim(0, F_MAX)

plt.grid(
    True,
    alpha=0.3
)

plt.legend(
    ncol=4,
    fontsize=8
)

plt.tight_layout()

plt.savefig(
    RESULT_DIR / "uci308_dft_16_sensors.png",
    dpi=300
)

plt.show()


# ============================================================
# 15. RINGKASAN AKHIR
# ============================================================

print("\n" + "=" * 65)

print("RINGKASAN ANALISIS DFT UCI 308")

print("=" * 65)

print("Experiment ID:", TARGET_EXP)
print("Sample ID:", SAMPLE_ID)
print("Gas:", data["gas"].iloc[0])

print("Jumlah sensor:", len(data))
print("Sampling rate:", FS, "Hz")

print("Durasi analisis:", END_TIME - START_TIME, "detik")

print(
    "Resolusi frekuensi:",
    round(frequency_resolution, 6),
    "Hz"
)

print("\nFILE HASIL:")

output_files = [
    "uci308_dft_harmonics.csv",
    "uci308_dft_per_sensor.csv",
    "uci308_dft_spectrum.csv",
    "uci308_dft_eth1.png",
    "uci308_dft_16_sensors.png"
]

for filename in output_files:

    print(
        "-",
        RESULT_DIR / filename
    )

print("\nANALISIS DFT SELESAI")
print("=" * 65)
