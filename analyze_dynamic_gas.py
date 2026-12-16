""" 
Analisis dataset Gas Sensor Array Under Dynamic Gas Mixtures.

Program membaca berkas ZIP secara langsung sehingga berkas data di dalamnya
tidak perlu diekstrak secara manual. Pengolahan dilakukan secara bertahap
(chunks) untuk mengurangi kebutuhan memori.

Cara menjalankan:
    python -m pip install -r requirements.txt
    python analyze_dynamic_gas.py "gas+sensor+array+under+dynamic+gas+mixtures (1).zip"

Direktori keluaran:
    results_dynamic_gas/
        csv/       Hasil pengolahan data dalam format CSV dan TXT.
        figures/   Grafik hasil analisis data sensor.
"""
from pathlib import Path
import sys, zipfile
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ZIP_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "gas+sensor+array+under+dynamic+gas+mixtures (1).zip"
)
OUT = Path("results_dynamic_gas")
CSV_DIR = OUT / "csv"
FIG_DIR = OUT / "figures"
CSV_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 100_000
SAMPLE_EVERY = 500  # Pengambilan sampel untuk grafik; statistik menggunakan seluruh data.
ALPHAS = [0.001, 0.01, 0.1]
SENSORS = [f"S{i}" for i in range(1, 17)]
COLS = ["time_s", "gas1_ppm", "ethylene_ppm"] + SENSORS

def clean_name(s):
    return Path(s).stem.replace(" ", "_")

def process_member(zf, member):
    tag = clean_name(member)
    print(f"\nMemproses berkas: {member}")
    stats_n = 0
    sums = np.zeros(len(COLS), dtype=np.float64)
    sums2 = np.zeros(len(COLS), dtype=np.float64)
    mins = np.full(len(COLS), np.inf)
    maxs = np.full(len(COLS), -np.inf)
    sampled = []
    ema_sum = {a: np.zeros(16) for a in ALPHAS}
    ema_abs_sum = {a: np.zeros(16) for a in ALPHAS}
    ema_count = 0
    ema_state = {a: None for a in ALPHAS}
    first_time = None
    last_time = None

    with zf.open(member) as f:
        reader = pd.read_csv(
            f, sep=r"\s+", skiprows=1, names=COLS,
            chunksize=CHUNK_SIZE, engine="c"
        )
        row_offset = 0
        for chunk in reader:
            chunk = chunk.apply(pd.to_numeric, errors="coerce").dropna()
            if chunk.empty:
                continue
            arr = chunk[COLS].to_numpy(dtype=np.float64)
            n = len(arr)
            stats_n += n
            sums += arr.sum(axis=0)
            sums2 += np.square(arr).sum(axis=0)
            mins = np.minimum(mins, arr.min(axis=0))
            maxs = np.maximum(maxs, arr.max(axis=0))
            if first_time is None:
                first_time = float(chunk["time_s"].iloc[0])
            last_time = float(chunk["time_s"].iloc[-1])

            # Ambil sebagian data untuk visualisasi agar ukuran berkas keluaran terkendali.
            indices = np.arange(n) + row_offset
            mask = (indices % SAMPLE_EVERY) == 0
            if mask.any():
                sampled.append(chunk.loc[mask].copy())

            # Hitung EMA untuk seluruh data sensor dan pertahankan status antarbagian data.
            x = arr[:, 3:19]
            for a in ALPHAS:
                state = ema_state[a]
                if state is None:
                    # Gunakan data pertama sebagai nilai awal EMA.
                    state = x[0].copy()
                    x_for_ema = x[1:]
                else:
                    x_for_ema = x
                if len(x_for_ema):
                    # Perhitungan EMA dilakukan menggunakan fungsi ewm dari pandas.
                    temp = pd.DataFrame(
                        np.vstack([state, x_for_ema])
                    ).ewm(alpha=a, adjust=False).mean()
                    state = temp.iloc[-1].to_numpy()
                ema_state[a] = state
                # Simpan ringkasan nilai EMA pada setiap bagian data yang diproses.
                ema_sum[a] += state
                ema_abs_sum[a] += np.abs(state)
            ema_count += 1
            row_offset += n
            if stats_n % 1_000_000 < n:
                print(f"  Jumlah data yang telah diproses: {stats_n:,} baris")

    if stats_n == 0:
        print("  Tidak ditemukan data numerik yang dapat diproses.")
        return

    mean = sums / stats_n
    variance = np.maximum(sums2 / stats_n - mean**2, 0)
    std = np.sqrt(variance)
    stats = pd.DataFrame({
        "column": COLS, "count": stats_n, "mean": mean, "std": std,
        "min": mins, "max": maxs
    })
    stats.to_csv(CSV_DIR / f"{tag}_descriptive_statistics.csv", index=False)

    plot_df = pd.concat(sampled, ignore_index=True)
    plot_df.to_csv(CSV_DIR / f"{tag}_sampled_for_plot.csv", index=False)

    # Hitung konstanta waktu EMA secara teoretis untuk setiap nilai alpha.
    tau = pd.DataFrame({
        "alpha": ALPHAS,
        "tau_in_samples": [(1-a)/a for a in ALPHAS]
    })
    tau.to_csv(CSV_DIR / f"{tag}_ema_tau.csv", index=False)

    # Visualisasi perubahan konsentrasi gas terhadap waktu.
    plt.figure(figsize=(12, 5))
    plt.plot(plot_df.time_s, plot_df.gas1_ppm, label=COLS[1])
    plt.plot(plot_df.time_s, plot_df.ethylene_ppm, label="ethylene_ppm")
    plt.xlabel("Waktu (detik)"); plt.ylabel("Konsentrasi (ppm)")
    plt.title(f"Profil Konsentrasi Gas - {tag}")
    plt.grid(True, alpha=.3); plt.legend(); plt.tight_layout()
    plt.savefig(FIG_DIR / f"{tag}_gas_concentration.png", dpi=200)
    plt.close()

    # Visualisasi respons seluruh 16 kanal sensor.
    plt.figure(figsize=(13, 7))
    for s in SENSORS:
        plt.plot(plot_df.time_s, plot_df[s], label=s, linewidth=.8)
    plt.xlabel("Waktu (detik)"); plt.ylabel("Nilai Pembacaan Sensor")
    plt.title(f"Respons 16 Kanal Sensor - {tag}")
    plt.grid(True, alpha=.3); plt.legend(ncol=4, fontsize=8)
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{tag}_all_sensor_channels.png", dpi=200)
    plt.close()

    # Tampilkan respons setiap kanal sensor dalam susunan grafik 4 x 4.
    fig, axes = plt.subplots(4, 4, figsize=(16, 10), sharex=True)
    for i, s in enumerate(SENSORS):
        ax = axes.flat[i]
        ax.plot(plot_df.time_s, plot_df[s], linewidth=.7)
        ax.set_title(s); ax.grid(True, alpha=.25)
    fig.suptitle(f"Detail Respons Setiap Kanal Sensor - {tag}")
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"{tag}_sensor_detail_16panel.png", dpi=200)
    plt.close(fig)

    # Sajikan distribusi nilai pembacaan untuk setiap kanal sensor.
    plt.figure(figsize=(13, 6))
    plt.boxplot([plot_df[s].dropna().values for s in SENSORS],
                labels=SENSORS, showfliers=False)
    plt.xlabel("Kanal Sensor"); plt.ylabel("Nilai Pembacaan Sensor")
    plt.title(f"Distribusi Pembacaan Sensor - {tag}")
    plt.grid(True, axis="y", alpha=.3); plt.tight_layout()
    plt.savefig(FIG_DIR / f"{tag}_sensor_boxplot.png", dpi=200)
    plt.close()

    # Simpan nilai akhir EMA untuk setiap kombinasi alpha dan kanal sensor.
    rows = []
    for a in ALPHAS:
        for i, s in enumerate(SENSORS):
            rows.append({
                "alpha": a, "sensor": s,
                "final_ema_state": float(ema_state[a][i])
            })
    pd.DataFrame(rows).to_csv(CSV_DIR / f"{tag}_ema_final_state.csv", index=False)

    # Visualisasikan hubungan nilai alpha dengan konstanta waktu EMA.
    plt.figure(figsize=(7, 5))
    plt.plot(tau.alpha, tau.tau_in_samples, marker="o")
    plt.xscale("log"); plt.yscale("log")
    plt.xlabel("Nilai EMA alpha"); plt.ylabel("Konstanta Waktu (sampel)")
    plt.title(f"Hubungan Alpha dan Konstanta Waktu EMA - {tag}")
    plt.grid(True, alpha=.3); plt.tight_layout()
    plt.savefig(FIG_DIR / f"{tag}_alpha_vs_tau.png", dpi=200)
    plt.close()

    # Simpan informasi ringkas mengenai data yang telah diproses.
    with open(CSV_DIR / f"{tag}_dataset_info.txt", "w", encoding="utf-8") as w:
        w.write(f"Berkas: {member}\nJumlah baris: {stats_n:,}\n")
        w.write(f"Rentang waktu: {first_time} hingga {last_time} detik\n")
        w.write(f"Kolom: {', '.join(COLS)}\n")
        w.write("Jumlah kanal sensor: 16\n")
        w.write("Nilai alpha EMA: 0.001, 0.01, 0.1\n")
        w.write("Catatan: konstanta waktu EMA bersifat teoretis. Program ini tidak melakukan pelatihan model prediksi konsentrasi gas.\n")

    print(f"  Proses selesai. Jumlah data: {stats_n:,} baris")
    print(f"  Direktori hasil CSV: {CSV_DIR}")
    print(f"  Direktori grafik: {FIG_DIR}")

def main():
    if not ZIP_PATH.exists():
        raise FileNotFoundError(f"Berkas ZIP tidak ditemukan: {ZIP_PATH}")
    with zipfile.ZipFile(ZIP_PATH) as zf:
        members = [n for n in zf.namelist()
                   if n.lower().endswith((".txt", ".csv"))]
        if not members:
            raise RuntimeError("Berkas TXT atau CSV tidak ditemukan di dalam ZIP.")
        print("Berkas dataset yang ditemukan:", members)
        for member in members:
            process_member(zf, member)
    print("\nSeluruh berkas dataset berhasil diproses.")
    print(f"Lokasi direktori hasil: {OUT.resolve()}")

if __name__ == "__main__":
    main()
