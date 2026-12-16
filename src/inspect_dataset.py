
from pathlib import Path
import numpy as np
import pandas as pd

# ==========================================
# KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "uci270"
RESULT_DIR = BASE_DIR / "results"

RESULT_DIR.mkdir(parents=True, exist_ok=True)

GAS_LABELS = {
    1: "Ethanol",
    2: "Ethylene",
    3: "Ammonia",
    4: "Acetaldehyde",
    5: "Acetone",
    6: "Toluene"
}

# ==========================================
# FUNGSI MEMBACA DATASET
# ==========================================

def read_batch(file_path):

    records = []

    with open(file_path, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            line = line.strip()

            if not line:
                continue

            # Format: label;concentration 1:value 2:value ...
            label_text, remaining = line.split(";", 1)

            label = int(label_text)
            parts = remaining.split()

            concentration = float(parts[0])

            features = {}

            for item in parts[1:]:
                index, value = item.split(":")
                features[int(index)] = float(value)

            if len(features) != 128:
                raise ValueError(
                    f"{file_path.name}, baris {line_number}: "
                    f"ditemukan {len(features)} fitur, seharusnya 128"
                )

            # Pastikan indeks fitur lengkap 1 sampai 128
            if set(features.keys()) != set(range(1, 129)):
                raise ValueError(
                    f"Indeks fitur tidak lengkap pada "
                    f"{file_path.name}, baris {line_number}"
                )

            record = {
                "gas_label": label,
                "gas_name": GAS_LABELS.get(label, "Unknown"),
                "concentration_ppmv": concentration,
                **{
                    f"feature_{i:03d}": features[i]
                    for i in range(1, 129)
                }
            }

            records.append(record)

    df = pd.DataFrame(records)

    return df


# ==========================================
# MEMBACA SELURUH BATCH
# ==========================================

def main():

    all_batches = []

    print("=" * 60)
    print("PEMERIKSAAN DATASET UCI 270")
    print("=" * 60)

    for batch_number in range(1, 11):

        file_path = DATA_DIR / f"batch{batch_number}.dat"

        if not file_path.exists():
            raise FileNotFoundError(
                f"File tidak ditemukan: {file_path}"
            )

        df = read_batch(file_path)

        df.insert(0, "batch", batch_number)

        all_batches.append(df)

        print(
            f"Batch {batch_number:02d}: "
            f"{len(df):5d} sampel | "
            f"{df.shape[1] - 4:3d} fitur"
        )

    # Gabungkan seluruh batch
    data = pd.concat(all_batches, ignore_index=True)

    print("\n" + "=" * 60)
    print("RINGKASAN DATASET")
    print("=" * 60)

    print("Total sampel :", len(data))
    print("Total fitur  :", 128)
    print("Jumlah batch :", data["batch"].nunique())
    print("Missing value:", data.isna().sum().sum())

    print("\nDistribusi kelas gas:")
    print(data["gas_name"].value_counts())

    print("\nDistribusi sampel per batch:")
    print(data.groupby("batch").size())

    print("\nRentang konsentrasi:")
    print(data["concentration_ppmv"].describe())

    # Simpan hasil pemeriksaan
    output_file = RESULT_DIR / "uci270_combined.csv"

    data.to_csv(output_file, index=False)

    print("\nDataset berhasil disimpan:")
    print(output_file)

    print("\nPEMERIKSAAN SELESAI")


if __name__ == "__main__":
    main()
