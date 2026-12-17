"""Bonus B1-B3. True labels from batch 3-10 enter only evaluate()."""
import os, argparse,json, numpy as np,pandas as pd, torch
from pathlib import Path
from torch import nn
from sklearn.ensemble import RandomForestClassifier
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results/uci270'; DATA=Path(os.environ.get('EAS_DATA',ROOT/'data'))
GASES={1:'Ethanol',2:'Ethylene',3:'Ammonia',4:'Acetaldehyde',5:'Acetone',6:'Toluene'}
def read():
    arr=[]; meta=[]
    for b in range(1,11):
        for row,line in enumerate((DATA/f'uci270/batch{b}.dat').read_text().splitlines()):
            if not line.strip(): continue
            s,*fields=line.split(); gas,c=s.split(';'); x=np.full(128,np.nan)
            for field in fields:
                i,v=field.split(':'); x[int(i)-1]=float(v)
            meta.append((b,row+1,int(gas),float(c))); arr.append(x)
    return np.array(arr),pd.DataFrame(meta,columns=['batch','row_in_batch','gas','concentration'])
def ema(x):
    alphas=[.001,.01,.1]
    pd.DataFrame({'alpha':alphas,'tau_samples':-1/np.log1p(-np.array(alphas))}).to_csv(OUT/'ema_tau.csv',index=False)
    rows=[]
    ref=np.abs(x[:,1::8])
    for phase,start in [('rise',2),('fall',5)]:
        for i,a in enumerate(alphas):
            val=np.abs(x[:,start+i::8]); gap=np.abs(val-ref)/np.where(ref>1e-12,ref,np.nan)
            rows.append((phase,a,np.nanmedian(np.nanmedian(gap,axis=0)),np.nanmean(np.nanmean(gap,axis=0))))
    pd.DataFrame(rows,columns=['phase','alpha','median_sensor_median_gap','mean_sensor_mean_gap']).to_csv(OUT/'ema_gap.csv',index=False)

class Regressor(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Linear(32,48),nn.Tanh(),nn.Linear(48,24),nn.Tanh(),nn.Linear(24,1))
    def forward(self,x):
        return self.net(x).squeeze(1)
class PhysicsDecoder(nn.Module):
    def __init__(self,a,b,d):
        super().__init__()
        self.alpha=nn.Parameter(torch.tensor(a,dtype=torch.float32))
        self.beta=nn.Parameter(torch.tensor(b,dtype=torch.float32))
        delta=np.zeros((9,16)); delta[0]=d; delta[1:]=d
        self.offset=nn.Parameter(torch.tensor(delta,dtype=torch.float32))
    def drift(self):
        return torch.cat((self.offset.new_zeros(1,16),self.offset))
    def forward(self,c,batch):
        return self.alpha+ self.drift()[batch-1] + c[:,None]*self.beta

def fit_gas(X,Z,M,b,lab_ids,unlab_ids,logc,gas,epochs):
    # only passed targets are the labelled training values
    dev=torch.device('cpu')
    X=torch.tensor(X,dtype=torch.float32); Z=torch.tensor(Z,dtype=torch.float32); M=torch.tensor(M,dtype=torch.float32)
    b=torch.tensor(b,dtype=torch.long); lab=torch.tensor(lab_ids); unlab=torch.tensor(unlab_ids)
    target=torch.tensor(logc,dtype=torch.float32)
    ymean=float(target.mean()); ystd=max(float(target.std()),.15)
    a=np.zeros(16); beta=np.zeros(16); drift=np.zeros(16)
    for s in range(16):
        good=M[lab,s].numpy()>0
        A=np.c_[np.ones(good.sum()),logc[good],(b[lab].numpy()[good]==2).astype(float)]
        if good.sum()>=3: a[s],beta[s],drift[s]=np.linalg.lstsq(A,Z[lab,s].numpy()[good],rcond=None)[0]
    outputs={}; hist=[]
    for mode in ['baseline','physics']:
        torch.manual_seed(2026+gas); model=Regressor(); decoder=PhysicsDecoder(a,beta,drift)
        params=list(model.parameters())+(list(decoder.parameters()) if mode=='physics' else [])
        opt=torch.optim.Adam(params,lr=.004,weight_decay=1e-5)
        for epoch in range(1,epochs+1):
            ix=torch.randint(len(lab),(min(128,len(lab)),)); li=lab[ix]
            sup=((model(X[li])-(target[ix]-ymean)/ystd)**2).mean()
            rec=sup.new_zeros(()); smooth=rec
            if mode=='physics':
                # equal-labelled/unlabelled minibatch; no concentration target from later batches
                ui=unlab[torch.randint(len(unlab),(128,))] if len(unlab) else li
                ids=torch.cat((li,ui)); c=model(X[ids])*ystd+ymean
                residual=(decoder(c,b[ids])-Z[ids])*M[ids]
                rec=residual.square().sum()/M[ids].sum().clamp_min(1)
                d=decoder.drift(); smooth=(d[1:]-d[:-1]).square().mean()
            loss=sup+.25*rec+.08*smooth
            opt.zero_grad();loss.backward();opt.step()
            if epoch==1 or epoch%10==0 or epoch==epochs:
                hist.append((gas,mode,epoch,sup.item(),rec.item(),smooth.item(),loss.item()))
        with torch.no_grad():
            pred=(model(X)*ystd+ymean).numpy()
        # exponent clipping only for numerical stability, bounds fixed before test
        outputs[mode]=np.exp(np.clip(pred,-10,12))
        torch.save({'state_dict':model.state_dict(),'decoder':decoder.state_dict() if mode=='physics' else None,'target_mean':ymean,'target_std':ystd},OUT/f'model_gas{gas}_{mode}.pt')
        if mode=='physics':
            with torch.no_grad():
                d=decoder.drift().numpy(); av=decoder.alpha.numpy(); bv=decoder.beta.numpy()
            pd.DataFrame({'batch':np.repeat(range(1,11),16),'sensor':np.tile(range(1,17),10),'drift_log':d.ravel()}).to_csv(OUT/f'drift_gas{gas}.csv',index=False)
            pd.DataFrame({'sensor':range(1,17),'alpha':av,'beta':bv}).to_csv(OUT/f'calibration_gas{gas}.csv',index=False)
    return outputs,hist

def evaluate(meta,route,pred,train):
    test=~train
    ev=meta.loc[test].copy(); ev['gas_pred']=route[test]; ev['baseline_ppmv']=pred['baseline'][test]; ev['physics_ppmv']=pred['physics'][test]
    ev.to_csv(OUT/'predictions_heldout.csv',index=False)
    records=[]
    for (batch,gas),g in list(ev.groupby(['batch','gas']))+[((b,0),g) for b,g in ev.groupby('batch')]:
        c=g.concentration.to_numpy(); denom=c.mean()
        rm=[np.sqrt(np.mean((g[m+'_ppmv']-c)**2)) for m in ['baseline','physics']]
        records.append((batch,gas,len(g),denom,*rm,rm[0]/denom,rm[1]/denom,(g.gas==g.gas_pred).mean()))
    df=pd.DataFrame(records,columns=['batch','gas','n','mean_actual_ppmv','baseline_rmse','physics_rmse','baseline_relative_rmse','physics_relative_rmse','gas_route_accuracy'])
    df.to_csv(OUT/'rmse_by_batch_gas.csv',index=False); df[df.gas==0].to_csv(OUT/'rmse_by_batch.csv',index=False)
    summary={'n_total':len(meta),'n_train':int(train.sum()),'n_heldout':int(test.sum()),'routing_accuracy':float((ev.gas==ev.gas_pred).mean()),'batches_improved':df[(df.gas==0)&(df.physics_relative_rmse<df.baseline_relative_rmse)].batch.tolist(),'batches_worsened':df[(df.gas==0)&(df.physics_relative_rmse>=df.baseline_relative_rmse)].batch.tolist(),'rmse_definition':'RMSE ppmv / mean actual concentration within group','label_protocol':'Batch 1-2 only. Classifier predicts gas for later batches; no true gas/concentration used until evaluation.'}
    (OUT/'bonus_metrics.json').write_text(json.dumps(summary,indent=2)); print(summary,flush=True)

def calibration_example(x,meta):
    # Example only uses labelled batch 1-2, ethanol S7.
    m=(meta.batch<=2)&(meta.gas==1)
    q=meta.loc[m,['batch','concentration']].copy()
    response=np.abs(x[m.to_numpy(),6*8])
    q['log_c']=np.log(q.concentration)
    q['log_response']=np.log(np.where(response>0,response,np.nan))
    par=pd.read_csv(OUT/'calibration_gas1.csv').query('sensor==7').iloc[0]
    drift=pd.read_csv(OUT/'drift_gas1.csv').query('sensor==7').set_index('batch')
    q['decoder_log_response']=par.alpha_logR+par.beta_logR*q.log_c+q.batch.map(drift.drift_logR)
    q.sort_values(['batch','concentration']).to_csv(OUT/'calibration_ethanol_s7_example.csv',index=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--epochs',type=int,default=700);args=p.parse_args()
    torch.set_num_threads(1); np.random.seed(2026); OUT.mkdir(parents=True,exist_ok=True)
    x,meta=read(); ema(x)
    train=meta.batch.to_numpy()<=2; b=meta.batch.to_numpy()
    # Model sees only log magnitude of 16 steady-state features, with missingness masks.
    raw=x[:,::8]; M=np.isfinite(raw)&(np.abs(raw)>0); Z=np.log(np.where(M,np.abs(raw),1))
    mean=np.array([Z[train & M[:,s],s].mean() for s in range(16)])
    std=np.maximum(np.array([Z[train & M[:,s],s].std() for s in range(16)]),.1)
    Z=np.where(M,(Z-mean)/std,0); X=np.c_[Z,M.astype(float)]
    clf=RandomForestClassifier(n_estimators=200,min_samples_leaf=2,random_state=2026,n_jobs=1)
    clf.fit(X[train],meta.loc[train,'gas']); route=clf.predict(X)
    route[train]=meta.loc[train,'gas'].to_numpy()
    import pickle
    with open(OUT/'gas_router.pkl','wb') as f: pickle.dump({'classifier':clf,'mean':mean,'std':std},f)
    predictions={k:np.zeros(len(meta)) for k in ['baseline','physics']}; history=[]
    for gas in GASES:
        lab=np.flatnonzero(train & (route==gas)); unl=np.flatnonzero(~train & (route==gas))
        pred,hist=fit_gas(X,Z,M,b,lab,unl,np.log(meta.loc[lab,'concentration'].to_numpy()),gas,args.epochs)
        for mode in predictions: predictions[mode][route==gas]=pred[mode][route==gas]
        history.extend(hist); print('gas',GASES[gas],len(lab),len(unl),flush=True)
    pd.DataFrame(history,columns=['gas','mode','epoch','supervised','physics','smoothness','total']).to_csv(OUT/'training_loss.csv',index=False)
    # Convert decoder coefficients back to log-response units for interpretation.
    for gas in GASES:
        f=OUT/f'calibration_gas{gas}.csv'; q=pd.read_csv(f);q['alpha_logR']=q.alpha*std+mean;q['beta_logR']=q.beta*std;q.to_csv(f,index=False)
        f=OUT/f'drift_gas{gas}.csv';q=pd.read_csv(f);q['drift_logR']=q.drift_log*np.tile(std,10);q.to_csv(f,index=False)
    calibration_example(x,meta)
    evaluate(meta,route,predictions,train)
if __name__=='__main__': main()
