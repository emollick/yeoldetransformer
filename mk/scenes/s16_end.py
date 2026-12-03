# The end card: the title again, who made it, and where to try it. No narration; the music box plays out.
# The lines write on in a quick cascade, so that the whole card, address included, is there by 3.8 s; it holds, then fades to paper over its last 0.85 s.
from kit import *
CUE=dict(pre=0,lines=[],post=0,dur=9.0)
SS=1
def setup(x):pass
def frame(x,t):
    o=x.ink(x.st.paperimg.copy())
    a=1-smooth(t,x.dur-.9,x.dur-.05)              # the card fades to paper (8.10 to 8.95)
    o.text(960,402,'THE WORKS',84,'h',INK,a,'c',k=seg(t,.35,1.45),halo=8,sp=10)
    o.text(960,458,'how the Answering Machine answers',38,'hi',BLUE,a,'c',k=seg(t,.9,2.1),halo=7)
    o.line([(810,520),(1110,520)],PENCIL,1.4,a*.8,seg(t,1.6,2.3))
    o.text(960,592,'The machine, its training, the drawings and the film were made with Claude.',30,'i',INK,a,'c',k=seg(t,1.9,2.8),halo=6)
    o.text(960,636,'Voice, music and sound generated with ElevenLabs.',30,'i',INK,a,'c',k=seg(t,2.3,3.2),halo=6)
    o.text(960,742,'Ask it yourself:',30,'i',INK,a,'c',k=seg(t,2.6,3.1),halo=6)
    o.text(960,792,'the-answering-machine.netlify.app',36,'t',VERM,a,'c',k=seg(t,2.9,3.8),halo=6)
    return x.img(o)
