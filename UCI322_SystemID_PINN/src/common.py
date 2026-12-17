import numpy as np
import pandas as pd

SENSOR_COLS = [f"sensor_{i}" for i in range(1, 17)]

def read_dataset(path):
    """Read a 19-column whitespace- or comma-delimited numeric dataset."""
    df = pd.read_csv(path, sep=r"\s+", header=None, engine="python")
    if df.shape[1] == 1:
        df = pd.read_csv(path, sep=",", header=None)
    if df.shape[1] != 19:
        raise ValueError(
            f"Dataset memiliki {df.shape[1]} kolom; kode mengharapkan 19 kolom. "
            "Periksa header, delimiter, dan dokumentasi sumber."
        )
    df.columns = ["time_s", "gas1_setpoint", "ethylene_setpoint"] + SENSOR_COLS
    return df.apply(pd.to_numeric, errors="coerce")

def clean_dataframe(df):
    df = df.replace([np.inf, -np.inf], np.nan).dropna()
    df = df.sort_values("time_s").drop_duplicates("time_s", keep="first")
    return df.reset_index(drop=True)
