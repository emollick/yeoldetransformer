"how close a stem comes to the voice in the band where consonants are: band.py STEMS [BAND_LO BAND_HI]. Per shot: share of the time (voice on) in which the stem is less than 12 dB / 6 dB below the voice (25 ms steps, voice taken as the loudest within 0.15 s), worst places with the word"
import sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/w/ex/snd');import ev
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import maximum_filter1d
D=sys.argv[1];lo,hi=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (1500.,6500.);SR=48000;h=int(.025*SR);S=butter(4,[lo,hi],'band',fs=SR,output='sos');X={}
for k in('nar','sfx','amb','mus'):
    x=sf.read(f'{D}/{k}.wav',dtype='float32')[0].mean(1);x=sosfiltfilt(S,x);n=len(x)//h;X[k]=10*np.log10((x[:n*h].reshape(n,h)**2).mean(1)+1e-12)
v=maximum_filter1d(X['nar'],13);on=v>-46
W=[(z[1],z[2],z[0]) for l in ev.TL['lines'] for z in l['words']]
def word(t):return next((w for a,b,w in W if a-.05<=t<b+.05),'-')
m={'sfx':10*np.log10(10**(X['sfx']/10)+10**(X['amb']/10)),'mus':X['mus']}
for k,s in m.items():
    d=v-s;print('==',k,'voice on',round(on.mean()*len(on)*.025),'s; less than 12 dB below',round(100*(d[on]<12).mean(),1),'%, less than 6 dB',round(100*(d[on]<6).mean(),1),'%');R=[]
    for q in ev.FILM:
        a,b=int(q['t0']/.025),int(q['t1']/.025);o=on[a:b]
        if o.sum()<10:continue
        e=d[a:b][o];R.append((float((e<10).mean()),q['id'],float(np.percentile(e,5)),q['t0'],a+int(np.argmin(np.where(o,d[a:b],99)))))
    for s_,i,p,t,j in sorted(R,reverse=True)[:18]:print(f'  {i:5s} {t:6.1f}  under 10 dB in {100*s_:4.0f} % of the voice; 5th percentile {p:5.1f} dB; closest at {j*.025:.2f} ({word(j*.025)})')
