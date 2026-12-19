"""One beat for the whole film: 96 a minute, 15 pictures each, counted from the first picture. The ring's clicks, the bar, the tablets and the lamps fall on it, and so does the score (snd/score.py)."""
BEAT=.625
def snap(t,u=.25):
    "the nearest moment on the beat (u = share of a beat: 1/4 = a sixteenth)"
    q=BEAT*u;return round(t/q)*q
def turn(t0,t1,m0,per):
    "keys for the machine's time from t0 to t1, beginning near tick m0: per ticks a beat, and the pins drop (tick k+.5) on the beat"
    import math
    r=per/BEAT;q=1/r;g=math.ceil(t0/q-1e-6)*q;n=round(m0+(g-t0)*r-.5);f=lambda t:n+.5+(t-g)*r;return [[t0,round(f(t0),5),'lin'],[t1,round(f(t1),5)]]
