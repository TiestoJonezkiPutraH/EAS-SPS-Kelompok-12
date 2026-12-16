
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_FILE = BASE_DIR / "results" / "uci270_combined.csv"
RESULT_DIR = BASE_DIR / "results"

GAS_NAMES = {
    1: "Ethanol",
    2: "Ethylene",
    3: "Ammonia",
    4: "Acetaldehyde",
    5: "Acetone",
    6: "Toluene"
}

def main():

    data = pd.read_csv(DATA_FILE)

    # Fitur pertama dari setiap sensor adalah Delta R
    delta_columns = [
        f"feature_{(sensor - 1) * 8 + 1:03d}"
        for sensor in range(1, 17)
    ]

    print("=" * 65)
    print("AUDIT DATA REGRESI HUKUM PANGKAT UCI 270")
    print("=" * 65)

    # 1. Distribusi konsentrasi per gas dan batch
    concentration = (
        data.groupby(["batch", "gas_name"])
        ["concentration_ppmv"]
        .agg(["count", "min", "median", "max"])
        .reset_index()
    )

    print("\nDISTRIBUSI KONSENTRASI")
    print(concentration.to_string(index=False))

    concentration.to_csv(
        RESULT_DIR / "power_law_concentration_audit.csv",
        index=False
    )

    # 2. Pemeriksaan Delta R
    X = data[delta_columns].to_numpy()

    print("\nPEMERIKSAAN DELTA R")
    print("Total nilai       :", X.size)
    print("Nilai positif     :", np.sum(X > 0))
    print("Nilai nol         :", np.sum(X == 0))
    print("Nilai negatif     :", np.sum(X < 0))
    print("Nilai tidak valid :", np.sum(~np.isfinite(X)))

    # 3. Pemeriksaan konsentrasi
    c = data["concentration_ppmv"].to_numpy()

    print("\nPEMERIKSAAN KONSENTRASI")
    print("Minimum :", c.min())
    print("Maksimum:", c.max())
    print("Nilai <= 0:", np.sum(c <= 0))

    # 4. Pemeriksaan ketersediaan label
    print("\nPEMBAGIAN DATA")
    print("Batch 1-2  :", len(data[data.batch <= 2]))
    print("Batch 3-10 :", len(data[data.batch >= 3]))

    print("\nJUMLAH SAMPEL PER GAS")
    print(data.groupby("gas_name").size())

    print("\nAudit selesai.")
    print("File tersimpan: power_law_concentration_audit.csv")


if __name__ == "__main__":
    main()
