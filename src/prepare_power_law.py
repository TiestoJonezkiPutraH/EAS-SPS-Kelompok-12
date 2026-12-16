
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "results" / "uci270_combined.csv"
RESULT_DIR = BASE_DIR / "results"

def main():

    data = pd.read_csv(DATA_FILE)

    # Ambil Delta R dari 16 sensor
    delta_columns = [
        f"feature_{(s - 1) * 8 + 1:03d}"
        for s in range(1, 17)
    ]

    X = data[delta_columns].to_numpy(dtype=float)
    concentration = data["concentration_ppmv"].to_numpy()

    # Pertahankan sampel dengan konsentrasi valid
    valid_rows = (
        np.isfinite(concentration)
        & (concentration > 0)
    )

    prepared = data.loc[valid_rows].copy()
    X = X[valid_rows]

    # Transformasi log secara terpisah untuk setiap sensor
    # Nilai nol/tidak valid menjadi NaN, bukan menghapus seluruh sampel
    for sensor in range(16):

        response = np.abs(X[:, sensor])

        valid_sensor = (
            np.isfinite(response)
            & (response > 0)
        )

        log_response = np.full(len(response), np.nan)

        log_response[valid_sensor] = np.log(
            response[valid_sensor]
        )

        prepared[f"log_response_{sensor + 1:02d}"] = (
            log_response
        )

    prepared["log_concentration"] = np.log(
        prepared["concentration_ppmv"]
    )

    # Training hanya batch 1 dan 2
    train = prepared[
        prepared["batch"].isin([1, 2])
    ].copy()

    # Batch 3-10: fitur saja
    unlabeled = prepared[
        prepared["batch"] >= 3
    ].copy()

    evaluation = unlabeled[
        ["batch", "gas_label", "gas_name", "concentration_ppmv"]
    ].copy()

    unlabeled = unlabeled.drop(
        columns=[
            "gas_label",
            "gas_name",
            "concentration_ppmv",
            "log_concentration"
        ]
    )

    # Simpan hasil
    train.to_csv(
        RESULT_DIR / "power_law_train.csv",
        index=False
    )

    unlabeled.to_csv(
        RESULT_DIR / "power_law_unlabeled.csv",
        index=False
    )

    evaluation.to_csv(
        RESULT_DIR / "power_law_evaluation_reference.csv",
        index=False
    )

    print("=" * 60)
    print("VALIDASI PREPARASI POWER LAW")
    print("=" * 60)

    print("Total sampel valid:", len(prepared))
    print("Training batch 1-2:", len(train))
    print("Unlabeled batch 3-10:", len(unlabeled))

    print("\nDistribusi gas pada training:")
    print(
        train.groupby(
            ["batch", "gas_name"]
        ).size().to_string()
    )

    print("\nJumlah respons valid per sensor:")

    for sensor in range(1, 17):
        col = f"log_response_{sensor:02d}"
        print(
            f"Sensor {sensor:02d}: "
            f"{train[col].notna().sum()} / {len(train)}"
        )

    print("\nPersiapan data selesai.")

if __name__ == "__main__":
    main()
