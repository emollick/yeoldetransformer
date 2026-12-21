"""soundsame.py FILM WAV : is the film's sound the mix, without shift? Eight windows of two seconds; prints the shift in milliseconds and the level difference"""
import sys,subprocess,numpy as np
def rd(f,t,d):
    b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',f,'-t',str(d),'-vn','-ac','1','-ar','48000','-f','f32le','-'],stdout=subprocess.PIPE).stdout;return np.frombuffer(b,np.float32)
for t in (3,61.5,150,247,333,412,505,590,640,700):
    a,b=rd(sys.argv[1],t,2.),rd(sys.argv[2],t,2.);n=min(len(a),len(b));a,b=a[:n],b[:n];A=np.fft.rfft(a,2*n);B=np.fft.rfft(b,2*n);c=np.fft.irfft(A*np.conj(B));k=int(np.argmax(c));k=k-2*n if k>n else k
    print(t,'s: shift',round(k/48,2),'ms, likeness',round(float(c.max()/np.sqrt((a*a).sum()*(b*b).sum()+1e-12)),4),'level',round(20*np.log10((a.std()+1e-9)/(b.std()+1e-9)),2),'dB')
