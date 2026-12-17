"""P3: time -> 16 outputs + shared latent input, differentiable residual."""
import argparse,json, numpy as np,pandas as pd,torch
from torch import nn
from torch.nn import functional as F
from uci308_signal import load,sample,OUT,ROOT
from dsp import median5,decimate5,butter3,zero_phase,dft

class FourierNet(nn.Module):
    def __init__(self,tau_min):
        super().__init__()
        self.register_buffer('freq',torch.tensor([1/300,2/300,4/300,8/300,.075,.15,.225]))
        self.net=nn.Sequential(nn.Linear(15,48),nn.Tanh(),nn.Linear(48,48),nn.Tanh(),nn.Linear(48,17))
        self.tau_min=tau_min
        self.log_tau=nn.Parameter(torch.full((16,),2.5))
        self.log_K=nn.Parameter(torch.zeros(15))
    def forward(self,t):
        a=2*torch.pi*t*self.freq
        z=self.net(torch.cat((t/150-1,torch.sin(a),torch.cos(a)),1))
        return z[:,:16],F.softplus(z[:,16:17])
    def physical(self):
        return self.tau_min+F.softplus(self.log_tau),torch.cat((self.log_K.new_ones(1),F.softplus(self.log_K)))
    def residual(self,t):
        y,u=self(t)
        # Derivatives with respect to physical time in seconds, not scaled input.
        dy=torch.cat([torch.autograd.grad(y[:,i].sum(),t,create_graph=True,retain_graph=True)[0] for i in range(16)],1)
        tau,K=self.physical()
        return tau*dy-K*u+y

def run_one(raw,exp,tau_min,epochs,tag):
    torch.manual_seed(2026); np.random.seed(2026)
    x,label=sample(raw,exp); ds,_=decimate5(median5(x)); norm=np.maximum(np.abs(ds).max(axis=0),1e-6)
    y=ds/norm; t=np.arange(len(y))/5
    tt=torch.tensor(t[:,None],dtype=torch.float32); yy=torch.tensor(y,dtype=torch.float32)
    net=FourierNet(tau_min); opt=torch.optim.Adam(net.parameters(),lr=.003)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,epochs,eta_min=.0003)
    history=[]
    for epoch in range(1,epochs+1):
        ids=torch.randint(len(t),(256,))
        pred,_=net(tt[ids]); data=(pred-yy[ids]).square().mean()
        tc=(torch.rand(192,1)*float(t[-1])).requires_grad_(True)
        phy=net.residual(tc).square().mean()
        loss=data+.4*phy
        opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if epoch==1 or epoch%10==0 or epoch==epochs:
            history.append([epoch,data.item(),phy.item(),loss.item()])
        if epoch%500==0: print(tag,epoch,loss.item(),flush=True)
    with torch.no_grad():
        pred,u=net(tt); tau,K=net.physical()
        pred=pred.numpy(); u=u.numpy().ravel(); tau=tau.numpy(); K=K.numpy()
    # No prediction labels for u exist. Validate against independently observed y.
    segment=(t>=40)&(t<170); fgrid=np.arange(1,80)/130
    hps=butter3(5,.07,'high'); yh=zero_phase(hps,y,pad=120); uh=zero_phase(hps,u,pad=120)
    ff=fgrid[(fgrid>=.05)&(fgrid<=.1)]
    amp=np.abs(dft(yh[segment],5,ff)); fb=float(ff[np.argmax((amp/np.maximum(amp.max(axis=0),1e-12)).mean(axis=1))])
    Y=dft(yh[segment],5,[fb])[0]; U=dft(uh[segment,None],5,[fb])[0,0]
    if abs(U)<1e-9: raise ValueError('Latent amplitude too small')
    measured=np.abs(Y)/(K*abs(U)); theory=1/np.sqrt(1+(2*np.pi*fb*tau)**2)
    phase=np.angle(Y/U); ph_theory=-np.arctan(2*np.pi*fb*tau)
    rmse=np.sqrt(np.mean((pred-y)**2,axis=0))
    r2=1-((pred-y)**2).sum(axis=0)/np.maximum(((y-y.mean(axis=0))**2).sum(axis=0),1e-12)
    pd.DataFrame({'sensor':np.arange(1,17),'tau_s':tau,'K_normalized':K,'rmse':rmse,'r2':r2,'ratio_measured':measured,'ratio_theory':theory,'phase_measured_rad':phase,'phase_theory_rad':ph_theory,'phase_log_tau_sensitivity':(2*np.pi*fb*tau)/(1+(2*np.pi*fb*tau)**2)}).to_csv(OUT/f'p3_parameters_{tag}.csv',index=False)
    pd.DataFrame(np.c_[t,u,y,pred],columns=['time_s','latent']+[f'y{i}' for i in range(1,17)]+[f'pred{i}' for i in range(1,17)]).to_csv(OUT/f'p3_curves_{tag}.csv',index=False)
    pd.DataFrame(history,columns=['epoch','data_loss','physics_loss','total_loss']).to_csv(OUT/f'p3_loss_{tag}.csv',index=False)
    torch.save({'state_dict':net.state_dict(),'tau_min':tau_min,'norm':norm.tolist(),'exp':exp},OUT/f'p3_model_{tag}.pt')
    result={'exp':exp,'label':label,'tau_min':tau_min,'epochs':epochs,'tau':tau.tolist(),'K':K.tolist(),'fb':fb,'ratio_measured':measured.tolist(),'ratio_theory':theory.tolist(),'r2':r2.tolist(),'rmse':rmse.tolist(),'mean_r2':float(r2.mean()),'mean_ratio_abs_error':float(abs(measured-theory).mean()),'latent_amplitude':float(abs(U))}
    print(tag,'mean R2',result['mean_r2'],'ratio MAE',result['mean_ratio_abs_error'],flush=True)
    return result

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--epochs',type=int,default=1200); a=parser.parse_args()
    torch.set_num_threads(1); raw=load()
    results={}
    for exp in [102,103,104]:
        result=run_one(raw,exp,.2,a.epochs,str(exp)); results[result['label']]=result
    vals=np.array([v['tau'] for v in results.values()]); cv=vals.std(axis=0,ddof=1)/vals.mean(axis=0)
    pd.DataFrame({'sensor':np.arange(1,17),'tau_ethanol':vals[0],'tau_acetone':vals[1],'tau_mixture':vals[2],'cv_percent':100*cv}).to_csv(OUT/'p3_tau_cv.csv',index=False)
    (ROOT/'results/part4_results.json').write_text(json.dumps(results,indent=2))
    sensitivity=run_one(raw,102,2.,a.epochs,'102_tau_min2')
    pd.DataFrame({'sensor':np.arange(1,17),'tau_min_0p2':vals[0],'tau_min_2':sensitivity['tau'],'r2_min_0p2':results['eth-1']['r2'],'r2_min_2':sensitivity['r2']}).to_csv(OUT/'p3_tau_min_sensitivity.csv',index=False)
    (OUT/'p3_sensitivity.json').write_text(json.dumps(sensitivity,indent=2))
if __name__=='__main__': main()
