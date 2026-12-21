"loudness of one stem in some shots: python lvl.py FILE.wav SHOT..."
import sys,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/w/ex/snd');import loud,ev
c=loud.curve(sf.read(sys.argv[1],dtype='float32')[0],.4,.1)
for s in sys.argv[2:]:
    q=ev.S.by[s];x=c[int(q['t0']*10):int(q['t1']*10)-3];print(s,'median',round(float(np.median(x)),1),'max',round(float(x.max()),1))
