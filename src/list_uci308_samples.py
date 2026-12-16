
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "uci308"

raw = pd.read_csv(
    DATA_DIR / "rawdata.csv.gz",
    compression="gzip"
)

features = pd.read_csv(
    DATA_DIR / "features.csv"
)

metadata_cols = [
    "sample",
    "exp",
    "batch",
    "gas",
    "lab",
    "ace_conc",
    "eth_conc"
]

metadata_cols = [
    c for c in metadata_cols
    if c in raw.columns
]

samples = (
    raw.groupby("sample")[metadata_cols]
    .first()
    .reset_index(drop=True)
)

print("=" * 65)
print("DAFTAR SAMPEL UCI 308")
print("=" * 65)

print(samples.to_string(index=False))

print("\nJUMLAH SAMPEL RAW:", len(samples))
print("JUMLAH SAMPEL FEATURES:", len(features))

print("\nCONTOH IDENTITAS FEATURES:")
print(features.iloc[:, :23].head(5).to_string(index=False))

print("\nPEMERIKSAAN SELESAI")
