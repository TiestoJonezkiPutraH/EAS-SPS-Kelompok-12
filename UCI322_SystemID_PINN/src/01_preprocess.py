import argparse
from pathlib import Path
import matplotlib.pyplot as plt
from common import read_dataset, clean_dataframe, SENSOR_COLS

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--mixture", required=True, choices=["methane", "co"])
    args = p.parse_args()
    out = Path("results"); out.mkdir(exist_ok=True)
    df = clean_dataframe(read_dataset(args.input))
    if len(df) < 3:
        raise ValueError("Data terlalu sedikit setelah pembersihan.")
    df.to_csv(out / f"{args.mixture}_preprocessed.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df.time_s, df.gas1_setpoint, label="Gas 1")
    ax.plot(df.time_s, df.ethylene_setpoint, label="Ethylene")
    ax.set(xlabel="Waktu (s)", ylabel="Konsentrasi / set point", title=f"Input gas — {args.mixture}")
    ax.legend(); fig.tight_layout()
    fig.savefig(out / f"{args.mixture}_gas_inputs.png", dpi=180); plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 5))
    for c in SENSOR_COLS: ax.plot(df.time_s, df[c], lw=.6, label=c)
    ax.set(xlabel="Waktu (s)", ylabel="Respons sensor", title=f"Respons 16 sensor — {args.mixture}")
    ax.legend(ncol=4, fontsize=7); fig.tight_layout()
    fig.savefig(out / f"{args.mixture}_sensor_responses.png", dpi=180); plt.close(fig)
    print(f"Baris tersimpan: {len(df):,}")

if __name__ == "__main__":
    main()
