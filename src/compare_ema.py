
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = BASE_DIR / "results" / "uci270_combined.csv"
RESULT_DIR = BASE_DIR / "results"

def main():

    data = pd.read_csv(DATA_FILE)

    results = []

    # Analisis setiap sensor secara terpisah
    for sensor in range(1, 17):

        start = (sensor - 1) * 8 + 1

        for batch in range(1, 11):

            subset = data[data["batch"] == batch]

            for phase in ["rise", "fall"]:

                for alpha in ["0.001", "0.01", "0.1"]:

                    index = start + {
                        ("rise", "0.001"): 2,
                        ("rise", "0.01"): 3,
                        ("rise", "0.1"): 4,
                        ("fall", "0.001"): 5,
                        ("fall", "0.01"): 6,
                        ("fall", "0.1"): 7
                    }[(phase, alpha)]

                    column = f"feature_{index:03d}"

                    values = subset[column].dropna()

                    results.append({
                        "sensor": sensor,
                        "batch": batch,
                        "phase": phase,
                        "alpha": float(alpha),
                        "mean": values.mean(),
                        "mean_absolute": values.abs().mean(),
                        "std": values.std(),
                        "median": values.median()
                    })

    result = pd.DataFrame(results)

    # Simpan analisis lengkap
    result.to_csv(
        RESULT_DIR / "ema_sensor_batch_detail.csv",
        index=False
    )

    # Ringkasan berdasarkan alpha
    summary = (
        result.groupby(["phase", "alpha"])
        .agg(
            mean_absolute=("mean_absolute", "mean"),
            mean_std=("std", "mean")
        )
        .reset_index()
    )

    summary.to_csv(
        RESULT_DIR / "ema_detailed_summary.csv",
        index=False
    )

    print("=" * 60)
    print("ANALISIS EMA PER SENSOR DAN BATCH")
    print("=" * 60)

    print(summary.to_string(index=False))

    print("\nHasil tersimpan:")
    print("ema_sensor_batch_detail.csv")
    print("ema_detailed_summary.csv")


if __name__ == "__main__":
    main()
