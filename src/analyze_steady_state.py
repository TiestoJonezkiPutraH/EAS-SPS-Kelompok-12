
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "results" / "uci270_combined.csv"
RESULT_DIR = BASE_DIR / "results"

def main():

    data = pd.read_csv(DATA_FILE)
    results = []

    for sensor in range(1, 17):

        start = (sensor - 1) * 8 + 1

        # Fitur kedua: normalized |Delta R|
        reference_col = f"feature_{start + 1:03d}"

        for phase in ["rise", "fall"]:

            offsets = (
                [2, 3, 4] if phase == "rise"
                else [5, 6, 7]
            )

            for alpha, offset in zip(
                [0.001, 0.01, 0.1], offsets
            ):

                ema_col = f"feature_{start + offset:03d}"

                reference = data[reference_col].abs()
                ema = data[ema_col].abs()

                valid = reference > 1e-12

                gap = (
                    (ema[valid] - reference[valid]).abs()
                    / reference[valid]
                )

                results.append({
                    "sensor": sensor,
                    "phase": phase,
                    "alpha": alpha,
                    "median_gap": gap.median(),
                    "mean_gap": gap.mean()
                })

    detail = pd.DataFrame(results)

    summary = (
        detail.groupby(["phase", "alpha"])
        .agg(
            median_gap=("median_gap", "median"),
            mean_gap=("mean_gap", "mean")
        )
        .reset_index()
    )

    detail.to_csv(
        RESULT_DIR / "steady_state_detail_corrected.csv",
        index=False
    )

    summary.to_csv(
        RESULT_DIR / "steady_state_summary_corrected.csv",
        index=False
    )

    print("\nPERBANDINGAN EMA DENGAN FITUR NORMALIZED DELTA R")
    print(summary.to_string(index=False))

    print("\nSemakin kecil gap, semakin dekat magnitudo fiturnya.")

if __name__ == "__main__":
    main()
