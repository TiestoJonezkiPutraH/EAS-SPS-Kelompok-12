import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from common import SENSOR_COLS
from importlib.util import spec_from_file_location, module_from_spec

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True); p.add_argument("--model",required=True)
    p.add_argument("--mixture",required=True,choices=["methane","co"]); args=p.parse_args()
    spec=spec_from_file_location("trainmod","src/03_train_pinn.py")
    mod=module_from_spec(spec); spec.loader.exec_module(mod)
    df=pd.read_csv(args.input); ckpt=torch.load(args.model,map_location="cpu",weights_only=False)
    xraw=df[["time_s","gas1_setpoint","ethylene_setpoint"]].to_numpy(float)
    yraw=df[SENSOR_COLS].to_numpy(float)
    x=(xraw-ckpt["x_mean"])/ckpt["x_scale"]
    xt=torch.tensor(x,dtype=torch.float32)
    model=mod.ForwardPINN(); model.load_state_dict(ckpt["state_dict"]); model.eval()
    with torch.no_grad(): pred_scaled=model(xt).numpy()
    pred=pred_scaled*ckpt["y_scale"]+ckpt["y_mean"]
    test_start=int(.85*len(df)); metrics=[]
    for i,s in enumerate(SENSOR_COLS):
        yt,yp=yraw[test_start:,i],pred[test_start:,i]
        metrics.append({"sensor":s,"MAE":mean_absolute_error(yt,yp),
            "RMSE":np.sqrt(mean_squared_error(yt,yp)),"R2":r2_score(yt,yp) if len(yt)>1 else np.nan})
    Path("results").mkdir(exist_ok=True)
    pd.DataFrame(metrics).to_csv(f"results/{args.mixture}_pinn_test_metrics.csv",index=False)
    fig,axes=plt.subplots(4,4,figsize=(15,10),sharex=True); t=df.time_s.to_numpy()
    for i,ax in enumerate(axes.flat):
        ax.plot(t[test_start:],yraw[test_start:,i],label="Aktual",lw=.8)
        ax.plot(t[test_start:],pred[test_start:,i],label="PINN",lw=.8)
        ax.set_title(SENSOR_COLS[i]); ax.tick_params(labelsize=7)
    axes[0,0].legend(fontsize=7); fig.supxlabel("Waktu (s)"); fig.supylabel("Respons sensor")
    fig.tight_layout(); fig.savefig(f"results/{args.mixture}_pinn_test_prediction.png",dpi=180); plt.close(fig)
    print(pd.DataFrame(metrics).to_string(index=False))

if __name__=="__main__": main()
