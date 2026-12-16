from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

raw = pd.read_csv(
    ROOT / "data" / "uci308" / "rawdata.csv.gz",
    compression="gzip"
)

signal_cols = [
    c for c in raw.columns
    if c.startswith("dR_t")
]

print("DIMENSI RAW:", raw.shape)
print("JUMLAH KOLOM SINYAL:", len(signal_cols))
print("CONTOH KOLOM:", signal_cols[:10])

print("\nJUMLAH SENSOR:", raw["sensor"].nunique())
print("JUMLAH SAMPLE:", raw["sample"].nunique())

print("\nCONTOH DATA SINYAL:")
print(raw[signal_cols[:5]].head())