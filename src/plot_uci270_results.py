from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# KONFIGURASI
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
RESULT_DIR = ROOT / "results"
FIG_DIR = RESULT_DIR / "figures"

FIG_DIR.mkdir(parents=True, exist_ok=True)

# File input
TAU_FILE = RESULT_DIR / "ema_tau_results.csv"
FEATURE_COMP_FILE = RESULT_DIR / "ema_feature_comparison.csv"
BATCH_FILE = RESULT_DIR / "ema_batch_analysis.csv"
SENSOR_BATCH_FILE = RESULT_DIR / "ema_sensor_batch_detail.csv"
SUMMARY_FILE = RESULT_DIR / "ema_detailed_summary.csv"

# ============================================================
# BACA DATA
# ============================================================

tau_df = pd.read_csv(TAU_FILE)
feature_df = pd.read_csv(FEATURE_COMP_FILE)
batch_df = pd.read_csv(BATCH_FILE)
sensor_batch_df = pd.read_csv(SENSOR_BATCH_FILE)
summary_df = pd.read_csv(SUMMARY_FILE)

print("=" * 60)
print("PLOTTING HASIL UCI 270")
print("=" * 60)

# ============================================================
# 1. PLOT ALPHA VS TAU
# ============================================================

plt.figure(figsize=(8, 5))
plt.plot(
    tau_df["alpha"],
    tau_df["tau_in_samples"],
    marker="o",
    linewidth=2
)
plt.xscale("log")
plt.yscale("log")
plt.xlabel("Alpha")
plt.ylabel("Tau (samples)")
plt.title("Hubungan Alpha dan Konstanta Waktu Tau")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(FIG_DIR / "uci270_alpha_vs_tau.png", dpi=300)
plt.close()

print("Saved: uci270_alpha_vs_tau.png")

# ============================================================
# 2. FEATURE COMPARISON - MEAN
# ============================================================

plt.figure(figsize=(10, 5))
x = np.arange(len(feature_df))
plt.bar(x, feature_df["mean"])
plt.xticks(x, feature_df["feature_type"], rotation=45, ha="right")
plt.ylabel("Mean")
plt.title("Perbandingan Mean Fitur EMA")
plt.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(FIG_DIR / "uci270_feature_mean.png", dpi=300)
plt.close()

print("Saved: uci270_feature_mean.png")

# ============================================================
# 3. FEATURE COMPARISON - MEDIAN + ERROR STD
# ============================================================

plt.figure(figsize=(10, 5))
x = np.arange(len(feature_df))
plt.bar(x, feature_df["median"], yerr=feature_df["std"], capsize=4)
plt.xticks(x, feature_df["feature_type"], rotation=45, ha="right")
plt.ylabel("Median ± STD")
plt.title("Median dan Simpangan Baku Fitur EMA")
plt.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(FIG_DIR / "uci270_feature_median_std.png", dpi=300)
plt.close()

print("Saved: uci270_feature_median_std.png")

# ============================================================
# 4. BATCH ANALYSIS - SEMUA FITUR (LOG SCALE)
# ============================================================

plt.figure(figsize=(11, 6))

for feature_name in batch_df["feature_type"].unique():
    temp = batch_df[batch_df["feature_type"] == feature_name]
    plt.plot(
        temp["batch"],
        temp["mean_absolute"],
        marker="o",
        linewidth=1.5,
        label=feature_name
    )

plt.yscale("log")
plt.xlabel("Batch")
plt.ylabel("Mean Absolute (log scale)")
plt.title("Perubahan Mean Absolute Fitur terhadap Batch")
plt.grid(True, alpha=0.3)
plt.legend(fontsize=8, ncol=2)
plt.tight_layout()
plt.savefig(FIG_DIR / "uci270_batch_all_features_log.png", dpi=300)
plt.close()

print("Saved: uci270_batch_all_features_log.png")

# ============================================================
# 5. BATCH ANALYSIS - KHUSUS FITUR EMA
# ============================================================

ema_only = batch_df[batch_df["feature_type"] != "steady_delta_R"].copy()

plt.figure(figsize=(11, 6))

for feature_name in ema_only["feature_type"].unique():
    temp = ema_only[ema_only["feature_type"] == feature_name]
    plt.plot(
        temp["batch"],
        temp["mean_absolute"],
        marker="o",
        linewidth=1.5,
        label=feature_name
    )

plt.xlabel("Batch")
plt.ylabel("Mean Absolute")
plt.title("Perubahan Mean Absolute Fitur EMA terhadap Batch")
plt.grid(True, alpha=0.3)
plt.legend(fontsize=8, ncol=2)
plt.tight_layout()
plt.savefig(FIG_DIR / "uci270_batch_ema_only.png", dpi=300)
plt.close()

print("Saved: uci270_batch_ema_only.png")

# ============================================================
# 6. SUMMARY PHASE VS ALPHA
# ============================================================

# buat pivot mean_absolute
pivot_mean = summary_df.pivot(index="alpha", columns="phase", values="mean_absolute")

plt.figure(figsize=(8, 5))
alphas = np.arange(len(pivot_mean.index))
width = 0.35

if "rise" in pivot_mean.columns:
    rise_vals = pivot_mean["rise"].values
else:
    rise_vals = np.zeros(len(pivot_mean.index))

if "fall" in pivot_mean.columns:
    fall_vals = pivot_mean["fall"].values
else:
    fall_vals = np.zeros(len(pivot_mean.index))

plt.bar(alphas - width/2, rise_vals, width=width, label="rise")
plt.bar(alphas + width/2, fall_vals, width=width, label="fall")

plt.xticks(alphas, [str(a) for a in pivot_mean.index])
plt.xlabel("Alpha")
plt.ylabel("Mean Absolute")
plt.title("Perbandingan Mean Absolute per Phase dan Alpha")
plt.grid(True, axis="y", alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / "uci270_phase_alpha_summary.png", dpi=300)
plt.close()

print("Saved: uci270_phase_alpha_summary.png")

# ============================================================
# 7. HEATMAP SENSOR x BATCH UNTUK SETIAP PHASE-ALPHA
# ============================================================

def save_heatmap(df, phase_value, alpha_value):
    temp = df[
        (df["phase"] == phase_value) &
        (np.isclose(df["alpha"], alpha_value))
    ].copy()

    if temp.empty:
        print(f"Skip heatmap {phase_value} alpha={alpha_value} (data kosong)")
        return

    pivot = temp.pivot_table(
        index="sensor",
        columns="batch",
        values="mean_absolute",
        aggfunc="mean"
    )

    plt.figure(figsize=(10, 6))
    im = plt.imshow(pivot.values, aspect="auto")
    plt.colorbar(im, label="Mean Absolute")
    plt.xticks(
        np.arange(len(pivot.columns)),
        pivot.columns
    )
    plt.yticks(
        np.arange(len(pivot.index)),
        pivot.index
    )
    plt.xlabel("Batch")
    plt.ylabel("Sensor")
    plt.title(f"Heatmap Sensor vs Batch ({phase_value}, alpha={alpha_value})")
    plt.tight_layout()

    safe_alpha = str(alpha_value).replace(".", "p")
    filename = f"uci270_heatmap_{phase_value}_alpha_{safe_alpha}.png"
    plt.savefig(FIG_DIR / filename, dpi=300)
    plt.close()

    print(f"Saved: {filename}")

for phase_value in sorted(sensor_batch_df["phase"].dropna().unique()):
    for alpha_value in sorted(sensor_batch_df["alpha"].dropna().unique()):
        save_heatmap(sensor_batch_df, phase_value, alpha_value)

# ============================================================
# 8. RINGKASAN TEKS
# ============================================================

summary_text = []

summary_text.append("RINGKASAN UCI 270")
summary_text.append("=" * 40)

# hasil tau
summary_text.append("\nTau EMA:")
summary_text.append(tau_df.to_string(index=False))

# alpha terbaik (tau terbesar = paling lambat = paling dekat steady-state)
best_tau_row = tau_df.loc[tau_df["tau_in_samples"].idxmax()]
summary_text.append(
    f"\nAlpha dengan tau terbesar: {best_tau_row['alpha']} "
    f"(tau = {best_tau_row['tau_in_samples']:.6f} samples)"
)

# feature paling dekat ke steady-state dari summary (mean_absolute terkecil)
best_feature_row = summary_df.loc[summary_df["mean_absolute"].idxmin()]
summary_text.append(
    f"\nFitur EMA paling dekat ke nilai tunak (mean_absolute terkecil): "
    f"phase={best_feature_row['phase']}, "
    f"alpha={best_feature_row['alpha']}, "
    f"mean_absolute={best_feature_row['mean_absolute']:.6f}"
)

summary_path = FIG_DIR / "uci270_plot_summary.txt"
summary_path.write_text("\n".join(summary_text), encoding="utf-8")

print(f"Saved: {summary_path.name}")

print("\nSEMUA GRAFIK BERHASIL DIBUAT.")
print("Lokasi folder:", FIG_DIR)