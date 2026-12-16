
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "results" / "power_law_train.csv"
RESULT_DIR = BASE_DIR / "results"

def main():

    data = pd.read_csv(DATA_FILE)

    print("=" * 65)
    print("AUDIT CAKUPAN TRAINING PER GAS")
    print("=" * 65)

    # Distribusi sampel dan konsentrasi
    summary = (
        data.groupby(["batch", "gas_name"])
        .agg(
            samples=("concentration_ppmv", "count"),
            min_concentration=("concentration_ppmv", "min"),
            max_concentration=("concentration_ppmv", "max"),
            median_concentration=("concentration_ppmv", "median"),
            unique_concentrations=("concentration_ppmv", "nunique")
        )
        .reset_index()
    )

    print("\nDISTRIBUSI GAS DAN KONSENTRASI:")
    print(summary.to_string(index=False))

    summary.to_csv(
        RESULT_DIR / "training_coverage.csv",
        index=False
    )

    # Variasi respons setiap sensor
    response_columns = [
        f"log_response_{s:02d}"
        for s in range(1, 17)
    ]

    sensor_summary = (
        data.groupby("gas_name")[response_columns]
        .agg(["mean", "std"])
    )

    sensor_summary.to_csv(
        RESULT_DIR / "sensor_training_coverage.csv"
    )

    print("\nJUMLAH SAMPEL PER GAS:")
    print(data.groupby("gas_name").size())

    print("\nAudit cakupan training selesai.")

if __name__ == "__main__":
    main()
