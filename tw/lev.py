import json,numpy as np
J=json.load(open('/home/user/tw/shots/rec.json'));a=np.fromfile('/home/user/tw/shots/rec.pcm',dtype='<i2').reshape(-1,2)/32768;sr=J['sr'];M=J['m']
for (n,t),(_,u) in zip(M,M[1:]):
    s=a[int(t*sr):int(u*sr)]
    if len(s)<100:continue
    w=int(.1*sr);r=[np.sqrt((s[i:i+w]**2).mean()) for i in range(0,len(s)-w,w)]
    db=lambda x:20*np.log10(max(x,1e-6))
    S=np.abs(np.fft.rfft(s.mean(1)))**2;f=np.fft.rfftfreq(len(s),1/sr);c=(S*f).sum()/max(1e-12,S.sum())
    print(f'{n:22s} {u-t:5.1f} s  mean {db(np.sqrt((s**2).mean())):6.1f} dB  loudest tenth {db(max(r)):6.1f}  peak {db(np.abs(s).max()):6.1f}  centre {c:5.0f} Hz')
