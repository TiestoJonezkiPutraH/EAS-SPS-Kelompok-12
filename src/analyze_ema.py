
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# KONFIGURASI
# ==========================================

ALPHAS = [0.001, 0.01, 0.1]

BASE_DIR = Path(__file__).resolve().parents[1]
RESULT_DIR = BASE_DIR / "results"

RESULT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# PERHITUNGAN KONSTANTA WAKTU EMA
# ==========================================

def calculate_tau(alpha):

    tau_in_samples = -1 / np.log(1 - alpha)

    return tau_in_samples


def main():

    results = []

    print("=" * 55)
    print("ANALISIS EMA - UCI 270")
    print("=" * 55)

    for alpha in ALPHAS:

        tau = calculate_tau(alpha)

        results.append({
            "alpha": alpha,
            "tau_in_samples": tau
        })

        print(f"Alpha             : {alpha}")
        print(f"Tau (sample unit) : {tau:.4f}")
        print("-" * 55)

    # Simpan tabel hasil
    df = pd.DataFrame(results)

    output = RESULT_DIR / "ema_tau_results.csv"

    df.to_csv(output, index=False)

    print("\nTABEL HASIL:")
    print(df.to_string(index=False))

    print("\nHasil disimpan:", output)


if __name__ == "__main__":
    main()
