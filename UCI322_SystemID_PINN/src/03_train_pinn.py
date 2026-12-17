import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from torch import nn
from sklearn.preprocessing import StandardScaler
from common import SENSOR_COLS

class ForwardPINN(nn.Module):
    def __init__(self, in_dim=3, out_dim=16, width=64):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(in_dim,width),nn.Tanh(),
            nn.Linear(width,width),nn.Tanh(),nn.Linear(width,width),nn.Tanh(),
            nn.Linear(width,out_dim))
        self.raw_tau = nn.Parameter(torch.zeros(out_dim))
        self.k1 = nn.Parameter(torch.zeros(out_dim))
        self.k2 = nn.Parameter(torch.zeros(out_dim))
        self.bias = nn.Parameter(torch.zeros(out_dim))
    def forward(self,x): return self.net(x)
    def physical_residual(self,x,yhat,x_scale,x_mean,y_scale,y_mean):
        grads=[]
        for i in range(yhat.shape[1]):
            g=torch.autograd.grad(yhat[:,i].sum(),x,create_graph=True,retain_graph=True)[0][:,0:1]
            grads.append(g)
        # Convert normalized-output / normalized-time derivative to physical units.
        dydt_norm=torch.cat(grads,dim=1)
        dydt_phys=dydt_norm * y_scale / x_scale[0]
        y_phys=yhat*y_scale+y_mean
        x_phys=x*x_scale+x_mean
        tau=torch.nn.functional.softplus(self.raw_tau)+1e-5
        rhs=x_phys[:,1:2]*self.k1+x_phys[:,2:3]*self.k2+self.bias
        residual=tau*dydt_phys+y_phys-rhs
        return residual / y_scale

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True); p.add_argument("--mixture",required=True,choices=["methane","co"])
    p.add_argument("--epochs",type=int,default=100); p.add_argument("--lambda-physics",type=float,default=.1)
    p.add_argument("--max-rows",type=int,default=50000); args=p.parse_args()
    torch.manual_seed(7); df=pd.read_csv(args.input)
    if len(df)>args.max_rows:
        idx=np.linspace(0,len(df)-1,args.max_rows).astype(int); df=df.iloc[idx].reset_index(drop=True)
    xraw=df[["time_s","gas1_setpoint","ethylene_setpoint"]].to_numpy(float)
    yraw=df[SENSOR_COLS].to_numpy(float)
    n=len(df); ntr=int(.70*n)
    xs,ys=StandardScaler(),StandardScaler()
    x_train=xs.fit_transform(xraw[:ntr]); y_train=ys.fit_transform(yraw[:ntr])
    device="cuda" if torch.cuda.is_available() else "cpu"
    model=ForwardPINN().to(device); opt=torch.optim.Adam(model.parameters(),lr=1e-3)
    X=torch.tensor(x_train,dtype=torch.float32,device=device); Y=torch.tensor(y_train,dtype=torch.float32,device=device)
    x_scale=torch.tensor(xs.scale_,dtype=torch.float32,device=device)
    x_mean=torch.tensor(xs.mean_,dtype=torch.float32,device=device)
    y_scale=torch.tensor(ys.scale_,dtype=torch.float32,device=device)
    y_mean=torch.tensor(ys.mean_,dtype=torch.float32,device=device)
    batch=min(1024,len(X))
    for epoch in range(args.epochs):
        perm=torch.randperm(len(X),device=device); losses=[]
        for ids in perm.split(batch):
            xb=X[ids].detach().clone().requires_grad_(True); yb=Y[ids]
            pred=model(xb); data_loss=torch.mean((pred-yb)**2)
            residual=model.physical_residual(xb,pred,x_scale,x_mean,y_scale,y_mean)
            physics_loss=torch.mean(residual**2); loss=data_loss+args.lambda_physics*physics_loss
            opt.zero_grad(); loss.backward(); opt.step(); losses.append(loss.item())
        if (epoch+1)%10==0 or epoch==0: print(f"Epoch {epoch+1}/{args.epochs} loss={np.mean(losses):.6g}")
    Path("results").mkdir(exist_ok=True)
    torch.save({"state_dict":model.state_dict(),"x_mean":xs.mean_,"x_scale":xs.scale_,
        "y_mean":ys.mean_,"y_scale":ys.scale_,"mixture":args.mixture},
        f"results/{args.mixture}_pinn.pt")
    print("Model tersimpan.")

if __name__=="__main__": main()
