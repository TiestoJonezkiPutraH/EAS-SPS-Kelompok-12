
from pathlib import Path
import numpy as np
import pandas as pd

# ==========================================
# KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = BASE_DIR / "results" / "uci270_combined.csv"
RESULT_DIR = BASE_DIR / "results"

ALPHAS = [0.001, 0.01, 0.1]

RESULT_DIR.mkdir(exist_ok=True)

# ==========================================
# MEMBACA DATA
# ==========================================

def main():

    data = pd.read_csv(DATA_FILE)

    print("=" * 65)
    print("ANALISIS FITUR SENSOR UCI 270")
    print("=" * 65)

    print("Jumlah sampel:", len(data))
    print("Jumlah batch:", data["batch"].nunique())

    # ======================================
    # PEMETAAN FITUR
    # ======================================

    feature_results = []

    for sensor in range(1, 17):

        start = (sensor - 1) * 8 + 1

        feature_names = {
            "steady_delta_R": start,
            "normalized_delta_R": start + 1,
            "EMA_rise_0.001": start + 2,
            "EMA_rise_0.01": start + 3,
            "EMA_rise_0.1": start + 4,
            "EMA_fall_0.001": start + 5,
            "EMA_fall_0.01": start + 6,
            "EMA_fall_0.1": start + 7
        }

        for feature_type, index in feature_names.items():

            column = f"feature_{index:03d}"

            feature_results.append({
                "sensor": sensor,
                "feature_type": feature_type,
                "feature_index": index,
                "mean": data[column].mean(),
                "median": data[column].median(),
                "std": data[column].std(),
                "min": data[column].min(),
                "max": data[column].max()
            })

    feature_df = pd.DataFrame(feature_results)

    # ======================================
    # SIMPAN STATISTIK FITUR
    # ======================================

    output = RESULT_DIR / "feature_statistics.csv"

    feature_df.to_csv(output, index=False)

    print("\nStatistik fitur berhasil disimpan:")
    print(output)

    # ======================================
    # PERBANDINGAN EMA
    # ======================================

    print("\n" + "=" * 65)
    print("PERBANDINGAN FITUR EMA")
    print("=" * 65)

    ema_summary = (
        feature_df[
            feature_df["feature_type"].str.startswith("EMA")
        ]
        .groupby("feature_type")
        .agg({
            "mean": "mean",
            "median": "median",
            "std": "mean"
        })
    )

    print(ema_summary.to_string())

    ema_summary.to_csv(
        RESULT_DIR / "ema_feature_comparison.csv"
    )

    # ======================================
    # ANALISIS PER BATCH
    # ======================================

    batch_results = []

    for batch in sorted(data["batch"].unique()):

        subset = data[data["batch"] == batch]

        for feature_type in [
            "steady_delta_R",
            "EMA_rise_0.001",
            "EMA_rise_0.01",
            "EMA_rise_0.1",
            "EMA_fall_0.001",
            "EMA_fall_0.01",
            "EMA_fall_0.1"
        ]:

            values = feature_df[
                feature_df["feature_type"] == feature_type
            ]["feature_index"].tolist()

            columns = [
                f"feature_{index:03d}"
                for index in values
            ]

            batch_results.append({
                "batch": batch,
                "feature_type": feature_type,
                "mean_absolute": (
                    subset[columns].abs().to_numpy().mean()
                )
            })

    batch_df = pd.DataFrame(batch_results)

    batch_df.to_csv(
        RESULT_DIR / "ema_batch_analysis.csv",
        index=False
    )

    print("\nAnalisis per batch berhasil disimpan.")

    print("\nSEMUA ANALISIS SELESAI")


if __name__ == "__main__":
    main()
