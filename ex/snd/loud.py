"""Loudness after ITU-R BS.1770 (48 kHz): lufs(x) of a whole piece, curve(x) = momentary loudness every 100 ms over 400 ms (or any window)"""
import numpy as np
from scipy.signal import lfilter
SR=48000
def k(x):
    x=np.asarray(x,np.float64);x=x[:,None] if x.ndim==1 else x
    y=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0);return lfilter([1.,-2.,1.],[1,-1.99004745483398,.99007225036621],y,axis=0)
def curve(x,win=.4,hop=.1):
    y=k(x);e=(y**2).sum(1)*(2 if y.shape[1]==1 else 1);c=np.concatenate([[0],np.cumsum(e)]);n=int(win*SR);h=int(hop*SR)
    if len(e)<n:return np.array([-.691+10*np.log10(e.mean()+1e-12)])
    i=np.arange(0,len(e)-n+1,h);return -.691+10*np.log10((c[i+n]-c[i])/n+1e-12)
def lufs(x):
    c=curve(x);a=c[c>-70]
    if not len(a):return -99.
    p=10**(a/10);g=-10+10*np.log10(p.mean());a=a[a>g];return float(10*np.log10((10**(a/10)).mean()))
