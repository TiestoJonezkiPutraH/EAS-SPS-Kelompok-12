import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from common import SENSOR_COLS

def estimate_sensor(t, u1, u2, y):
    dt = np.diff(t)
    dydt = np.diff(y) / np.maximum(dt, 1e-9)
    ym = .5 * (y[1:] + y[:-1])
    u1m = .5 * (u1[1:] + u1[:-1])
    u2m = .5 * (u2[1:] + u2[:-1])
    def residual(p):
        tau, k1, k2, b = p
        return tau*dydt + ym - (k1*u1m + k2*u2m + b)
    fit = least_squares(residual, [1., .01, .01, float(np.nanmedian(y))],
        bounds=([1e-5, -np.inf, -np.inf, -np.inf], [1e5, np.inf, np.inf, np.inf]),
        loss="soft_l1", f_scale=max(np.nanstd(y), 1e-6))
    r = residual(fit.x)
    return (*fit.x, float(np.sqrt(np.mean(r**2))))

def main():
    p = argparse.ArgumentParser(); p.add_argument("--input", required=True); args = p.parse_args()
    df = pd.read_csv(args.input)
    t = df.time_s.to_numpy(float); u1 = df.gas1_setpoint.to_numpy(float); u2 = df.ethylene_setpoint.to_numpy(float)
    rows = []
    for sensor in SENSOR_COLS:
        tau,k1,k2,b,rmse = estimate_sensor(t,u1,u2,df[sensor].to_numpy(float))
        rows.append(dict(sensor=sensor,tau_s=tau,gain_gas1=k1,gain_ethylene=k2,baseline=b,residual_rmse=rmse))
    result = pd.DataFrame(rows); Path("results").mkdir(exist_ok=True)
    stem = Path(args.input).stem.replace("_preprocessed","")
    result.to_csv(f"results/{stem}_system_parameters.csv",index=False)
    print(result.to_string(index=False))

if __name__ == "__main__":
    main()
