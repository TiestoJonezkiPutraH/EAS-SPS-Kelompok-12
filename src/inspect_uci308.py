
from pathlib import Path
import pandas as pd

# Lokasi project
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data" / "uci308"
RESULT_DIR = ROOT_DIR / "results"

RESULT_DIR.mkdir(exist_ok=True)

# Membaca dataset
raw = pd.read_csv(
    DATA_DIR / "rawdata.csv.gz",
    compression="gzip"
)

features = pd.read_csv(
    DATA_DIR / "features.csv"
)

# Identifikasi kolom sinyal
signal_cols = [
    col for col in raw.columns
    if col.startswith("dR_t")
]

print("=" * 55)
print("AUDIT DATASET UCI 308")
print("=" * 55)

print("\n1. DIMENSI DATA")
print("Raw data:", raw.shape)
print("Features:", features.shape)

print("\n2. KARAKTERISTIK SENSOR")
print("Jumlah sensor:", raw["sensor"].nunique())
print("Identitas sensor:", sorted(raw["sensor"].unique()))

print("\n3. KARAKTERISTIK PENGUKURAN")
print("Jumlah eksperimen:", raw["sample"].nunique())
print("Jumlah titik sinyal:", len(signal_cols))
print("Sampling rate: 25 Hz")
print("Durasi nominal:", len(signal_cols) / 25, "detik")

print("\n4. DISTRIBUSI GAS")
print(raw.groupby("gas")["sample"].nunique())

print("\n5. DISTRIBUSI LABEL")
print(raw.groupby("lab")["sample"].nunique())

print("\n6. DISTRIBUSI BATCH")
print(raw.groupby("batch")["sample"].nunique())

print("\n7. PEMERIKSAAN KUALITAS")
print("Missing raw:", raw.isna().sum().sum())
print("Missing features:", features.isna().sum().sum())

print(
    "Jumlah sensor per sampel:\n",
    raw.groupby("sample")["sensor"].nunique().value_counts()
)

print("\n8. PENYIMPANAN RINGKASAN")

summary = (
    raw[
        ["sample", "exp", "batch", "gas",
         "lab", "ace_conc", "eth_conc"]
    ]
    .drop_duplicates(subset="sample")
    .copy()
)

summary.to_csv(
    RESULT_DIR / "uci308_sample_summary.csv",
    index=False
)

print("Ringkasan tersimpan.")
print("\nAUDIT UCI 308 SELESAI")
