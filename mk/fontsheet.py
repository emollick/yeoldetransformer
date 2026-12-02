import skia,glob,os
fs=sorted(glob.glob('fonts/*.ttf'));n=len(fs)
W,Hh=1800,n//2*62+80
s=skia.Surface(W,Hh);c=s.getCanvas();c.clear(skia.Color(244,236,220))
p=skia.Paint(AntiAlias=True,Color=skia.Color(42,34,32));sm=skia.Font(skia.Typeface.MakeFromFile('fonts/Share_Tech_Mono_1.ttf'),13)
for i,f in enumerate(fs):
    x=20+(i%2)*900;y=40+(i//2)*62
    c.drawString(os.path.basename(f),x,y-20+8,sm,p)
    c.drawString('The Match: q less k = -0.34, lever No. 3 (wanted)',x,y+24,skia.Font(skia.Typeface.MakeFromFile(f),30),p)
s.makeImageSnapshot().save('fontsheet.png')
