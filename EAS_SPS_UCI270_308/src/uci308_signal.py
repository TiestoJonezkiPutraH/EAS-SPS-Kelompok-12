from pathlib import Path
import os, json, numpy as np, pandas as pd
from scipy import signal
from dsp import butter3,zero_phase,median5,decimate5,response_sos,dft
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results/uci308'; DATA=Path(os.environ.get('EAS_DATA',ROOT/'data'))
def load():
    return pd.read_csv(DATA/'uci308/rawdata.csv.gz')
def sample(raw,exp):
    s=raw[raw.exp==exp].sort_values('sensor')
    assert len(s)==16 and list(s.sensor)==list(range(1,17))
    return s[[f'dR_t{i}' for i in range(1,7501)]].to_numpy(float).T, str(s.lab.iloc[0])
def run():
    OUT.mkdir(parents=True,exist_ok=True)
    x,label=sample(load(),102); fs=25; t=np.arange(len(x))/fs
    clean=median5(x); lp=butter3(fs,.01,'low'); hp=butter3(fs,.07,'high')
    low=zero_phase(lp,clean); high=zero_phase(hp,clean)
    sl=slice(1000,4250); seg=x[sl]; n=len(seg); f=np.arange(int(.6*n/fs)+1)*fs/n
    spec=dft(seg,fs,f); norm=np.abs(spec); norm/=np.maximum(norm.max(axis=0),1e-12)
    avg=norm.mean(axis=1); fb=f[np.argmax(np.where((f>=.05)&(f<=.1),avg,-1))]
    harmonics=[]
    for k in range(1,4):
        idx=np.argmax(np.where(np.abs(f-k*.075)<=.016,avg,-1))
        harmonics.append([k,k*.075,f[idx],avg[idx],abs(f[idx]-k*.075)/(k*.075)*100])
    np.savetxt(OUT/'dft.csv',np.c_[f,avg,norm],delimiter=',',header='f_hz,mean,'+','.join('S'+str(i) for i in range(1,17)),comments='')
    pd.DataFrame(harmonics,columns=['harmonic','reference_hz','detected_hz','normalized_magnitude','error_percent']).to_csv(OUT/'harmonics.csv',index=False)
    # Feature reconstruction: first 13 cycles, estimated period; HF amplitude half peak-to-peak;
    # LF at time of maximum HF. Exact phase alignment original not available.
    features=pd.read_csv(DATA/'uci308/features.csv').set_index('exp').loc[102]
    records=[]; period=1/fb
    for i in range(16):
        for k in range(13):
            a=round(k*period*fs); b=round((k+1)*period*fs)
            h=high[a:b,i]; j=a+int(np.argmax(h)); alf=abs(low[j,i]); ahf=(h.max()-h.min())/2
            records.append([i+1,k+1,t[j],alf,features[f'S{i+1}_r{k+1}_Alf'],ahf,features[f'S{i+1}_r{k+1}_Ahf']])
    df=pd.DataFrame(records,columns=['sensor','cycle','time_s','Alf_calc','Alf_ref','Ahf_calc','Ahf_ref'])
    for k in ['Alf','Ahf']: df[k+'_error']=df[k+'_calc']-df[k+'_ref']
    df.to_csv(OUT/'features_reconstructed.csv',index=False)
    df7=df[df.sensor==7]; df7.to_csv(OUT/'features_sensor7.csv',index=False)
    np.savetxt(OUT/'filtered_sensor7.csv',np.c_[t,x[:,6],clean[:,6],low[:,6],high[:,6]],delimiter=',',header='time_s,raw,median,low,high',comments='')
    ff=np.linspace(0,.3,601); h1=np.abs(response_sos(lp,ff,fs)); h2=np.abs(response_sos(hp,ff,fs))
    np.savetxt(OUT/'filter_response.csv',np.c_[ff,h1,h2,h1*h1,h2*h2],delimiter=',',header='f_hz,lp_single,hp_single,lp_zero_phase,hp_zero_phase',comments='')
    ds,h=decimate5(clean)
    np.savetxt(OUT/'decimated_sensor7.csv',np.c_[t[::5],ds[:,6]],delimiter=',',header='time_s,filtered_5hz',comments='')
    ffir=np.linspace(0,12.5,501); mag=np.abs(np.exp(-2j*np.pi*np.outer(ffir,np.arange(len(h))/fs))@h)
    np.savetxt(OUT/'antialias_response.csv',np.c_[ffir,20*np.log10(np.maximum(mag,1e-12))],delimiter=',',header='f_hz,db',comments='')
    ref_fft=np.fft.rfft(signal.detrend(seg,axis=0)*np.hanning(n)[:,None],axis=0)[:len(f)]*2/np.hanning(n).sum()
    metrics={'exp':102,'label':label,'fs_hz':fs,'df_hz':fs/n,'fb_hz':float(fb),'filter_pad_samples':600,'cycle_period_s':float(period),'feature_count':len(df),
       'dft_max_abs_error_numpy_fft':float(np.max(abs(spec-ref_fft))),
       'lp_max_error_scipy':float(np.max(abs(low-signal.sosfiltfilt(signal.butter(3,.01,fs=fs,output='sos'),clean,axis=0,padlen=600)))),
       'hp_max_error_scipy':float(np.max(abs(high-signal.sosfiltfilt(signal.butter(3,.07,btype='high',fs=fs,output='sos'),clean,axis=0,padlen=600)))),
       'fir_max_error_scipy':float(np.max(abs(h-signal.firwin(len(h),1.8,fs=25)))),
       'decimation_max_error_scipy':float(np.max(abs(ds-signal.upfirdn(h,np.pad(clean,((len(h)//2,len(h)//2),(0,0)),mode='reflect'),down=5,axis=0)[(len(h)-1)//5:(len(h)-1)//5+len(ds)]))),
       'fir_max_stopband_db_above_2_5hz':float(max(20*np.log10(np.maximum(mag[ffir>=2.5],1e-12))))}
    for k in ['Alf','Ahf']:
        metrics[k+'_rmse']=float(np.sqrt(np.mean(df[k+'_error']**2)))
        metrics[k+'_mae']=float(np.mean(abs(df[k+'_error'])))
    (OUT/'signal_metrics.json').write_text(json.dumps(metrics,indent=2)); print(metrics,flush=True)
if __name__=='__main__': run()
