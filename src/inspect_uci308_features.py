
from pathlib import Path
import pandas as pd
import re

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "uci308"

raw = pd.read_csv(
    DATA_DIR / "rawdata.csv.gz",
    compression="gzip"
)

features = pd.read_csv(
    DATA_DIR / "features.csv"
)

# Identifikasi fitur berdasarkan pola nama
pattern = re.compile(r"^S(\d+)_r(\d+)_(Alf|Ahf)$")

feature_cols = [
    col for col in features.columns
    if pattern.match(col)
]

metadata_cols = [
    col for col in features.columns
    if not pattern.match(col)
]

parsed = []

for col in feature_cols:
    match = pattern.match(col)

    parsed.append({
        "sensor": int(match.group(1)),
        "cycle": int(match.group(2)),
        "type": match.group(3)
    })

parsed = pd.DataFrame(parsed)

print("=" * 60)
print("VERIFIKASI FITUR UCI 308")
print("=" * 60)

print("\nDIMENSI DATA")
print("Raw:", raw.shape)
print("Features:", features.shape)

print("\nPEMBAGIAN KOLOM")
print("Metadata:", len(metadata_cols))
print("Fitur sensor:", len(feature_cols))

print("\nJUMLAH SENSOR")
print(sorted(parsed["sensor"].unique()))

print("\nJUMLAH SIKLUS")
print(sorted(parsed["cycle"].unique()))

print("\nJENIS FITUR")
print(parsed["type"].value_counts())

print("\nJUMLAH FITUR PER SENSOR")
print(parsed.groupby("sensor").size())

print("\nJUMLAH FITUR PER JENIS DAN SENSOR")
print(
    parsed.groupby(["sensor", "type"])
    .size()
    .unstack(fill_value=0)
)

print("\nMETADATA FEATURES.CSV")
print(metadata_cols)

print("\nKOLOM IDENTITAS YANG SAMA")
common = [
    col for col in raw.columns
    if col in features.columns
]

print(common)

print("\nPEMERIKSAAN DUPLIKAT")
print("Sample raw:", raw["sample"].nunique())

if "sample" in features.columns:
    print("Sample features:", features["sample"].nunique())
    print("Sample duplikat features:",
          features["sample"].duplicated().sum())

print("\nCONTOH FITUR")
print(feature_cols[:10])
print(feature_cols[-10:])

print("\nVERIFIKASI SELESAI")
