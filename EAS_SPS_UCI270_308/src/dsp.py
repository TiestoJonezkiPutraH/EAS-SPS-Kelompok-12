"""DSP mandiri; SciPy digunakan hanya oleh fungsi verifikasi."""
import numpy as np

def butter3(fs, fc, kind):
    """Bilinear transform, Butterworth analog orde 3; cascade first/second order."""
    w = np.tan(np.pi*fc/fs)
    a1 = np.array([1., (w-1)/(w+1), 0.])
    a2 = np.array([1., 2*(w*w-1)/(1+w+w*w), (1-w+w*w)/(1+w+w*w)])
    if kind == 'low':
        b1 = w/(1+w)*np.array([1.,1.,0.])
        b2 = w*w/(1+w+w*w)*np.array([1.,2.,1.])
    elif kind == 'high':
        b1 = np.array([1.,-1.,0.])/(1+w)
        b2 = np.array([1.,-2.,1.])/(1+w+w*w)
    else: raise ValueError(kind)
    return np.array([np.r_[b1,a1], np.r_[b2,a2]])

def cascade(sos, x):
    z = np.asarray(x, float).copy()
    if z.ndim == 1: z = z[:,None]
    for b0,b1,b2,_,a1,a2 in sos:
        # direct form II transposed, state initialized for constant input
        dc=(b0+b1+b2)/(1+a1+a2)
        w1=(dc-b0)*z[0]; w2=(b2-a2*dc)*z[0]
        y=np.empty_like(z)
        for i,v in enumerate(z):
            y[i]=b0*v+w1
            w1=b1*v-a1*y[i]+w2
            w2=b2*v-a2*y[i]
        z=y
    return z

def zero_phase(sos, x, pad=600):
    x=np.asarray(x,float); flat=x.ndim==1
    if flat: x=x[:,None]
    pad=min(pad,len(x)-1)
    p=np.concatenate((2*x[:1]-x[1:pad+1][::-1],x,2*x[-1:]-x[-pad-1:-1][::-1]))
    y=cascade(sos,cascade(sos,p)[::-1])[::-1][pad:pad+len(x)]
    return y[:,0] if flat else y

def median5(x):
    p=np.pad(x,((2,2),(0,0)),mode='edge')
    return np.median(np.stack([p[i:i+len(x)] for i in range(5)]),axis=0)

def fir_lowpass(fs, fc, taps=161):
    n=np.arange(taps)-(taps-1)/2
    h=2*fc/fs*np.sinc(2*fc*n/fs)*np.hamming(taps)
    return h/h.sum()

def decimate5(x):
    h=fir_lowpass(25,1.8)
    p=np.pad(x,((len(h)//2,len(h)//2),(0,0)),mode='reflect')
    y=np.stack([np.convolve(p[:,i],h,mode='valid') for i in range(x.shape[1])],axis=1)
    return y[::5],h

def response_sos(sos,f,fs):
    z=np.exp(-2j*np.pi*np.asarray(f)/fs)
    h=np.ones_like(z)
    for b0,b1,b2,_,a1,a2 in sos:
        h*= (b0+b1*z+b2*z*z)/(1+a1*z+a2*z*z)
    return h

def dft(x,fs,f):
    x=np.asarray(x); n=len(x); t=np.arange(n)
    # least-squares linear detrend and periodic analysis window
    x=x-np.column_stack((np.ones(n),t))@np.linalg.lstsq(np.column_stack((np.ones(n),t)),x,rcond=None)[0]
    w=np.hanning(n)
    return np.exp(-2j*np.pi*np.outer(np.atleast_1d(f),t/fs))@(x*w[:,None]) * (2/w.sum())
