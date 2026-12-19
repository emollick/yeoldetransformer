"""The country for the landscape shots: heights, coast, what belongs to Wales, lights of other towns, on rings round the place where the first machine stands.
    python geo.py TILES OUT.npz        TILES: folder with terrain tiles t/Z_X_Y.png (Terrain Tiles on AWS, terrarium) and the Natural Earth files (ne_10m_*.geojson)
Scene: x = north, y = west, z = up, metres; the earth is round (radius 6371 km), z = 0 is the meadow by Harlech."""
import numpy as np,json,math,sys,os,glob,cv2
from PIL import Image
from scipy import ndimage as nd
LAT,LON=52.8705,-4.0985;R=6371008.8;NR,NA=2400,2048;R0,R1=8.,540e3
def aeqd(lon,lat):
    f,l=np.radians(lat),np.radians(np.asarray(lon)-LON);f0=math.radians(LAT);c=np.arccos(np.clip(math.sin(f0)*np.sin(f)+math.cos(f0)*np.cos(f)*np.cos(l),-1,1));k=np.where(c>1e-9,c/np.maximum(np.sin(c),1e-12),1.)
    return R*k*np.cos(f)*np.sin(l),R*k*(math.cos(f0)*np.sin(f)-math.sin(f0)*np.cos(f)*np.cos(l))
def inv(E,N):
    r=np.hypot(E,N);c=r/R;f0=math.radians(LAT);rr=np.maximum(r,1e-6);f=np.arcsin(np.clip(np.cos(c)*math.sin(f0)+N*np.sin(c)*math.cos(f0)/rr,-1,1));l=np.arctan2(E*np.sin(c),rr*math.cos(f0)*np.cos(c)-N*math.sin(f0)*np.sin(c));return LON+np.degrees(l),np.degrees(f)
class Dem:
    def __init__(s,z,T):
        F=[tuple(map(int,os.path.basename(f)[:-4].split('_')[1:])) for f in glob.glob(f'{T}/t/{z}_*.png')];xs=sorted({f[0] for f in F});ys=sorted({f[1] for f in F});s.z,s.x0,s.y0=z,xs[0],ys[0]
        H=np.zeros((len(ys)*256,len(xs)*256),np.float32)
        for x,y in F:
            a=np.asarray(Image.open(f'{T}/t/{z}_{x}_{y}.png').convert('RGB')).astype(np.float32);H[(y-ys[0])*256:(y-ys[0]+1)*256,(x-xs[0])*256:(x-xs[0]+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
        s.H=H;s.m=40075017*math.cos(math.radians(52.4))/2**z/256
    def px(s,lon,lat):n=2**s.z*256;return ((lon+180)/360*n-s.x0*256-.5).astype(np.float32),((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-s.y0*256-.5).astype(np.float32)
    def at(s,A,lon,lat):x,y=s.px(lon,lat);return cv2.remap(A,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    def inside(s,lon,lat,m=20):
        x,y=s.px(lon,lat);h,w=s.H.shape;return np.clip(np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))/m,0,1)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def main(T,out):
    # ---- a flat map, 200 m a pixel, for outlines and lights
    P=200.;n=5400;o=n/2
    to=lambda lon,lat:(lambda e:np.stack([e[0]/P+o,o-e[1]/P],-1))(aeqd(lon,lat))
    def polys(g):return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    def fill(im,g,v):
        for p in polys(g):cv2.fillPoly(im,[np.round(to(np.array(r)[:,0],np.array(r)[:,1])*16).astype(np.int32) for r in p],v,cv2.LINE_8,4)
    J=lambda f:json.load(open(f'{T}/{f}.geojson'))['features']
    wal=np.zeros((n,n),np.uint8);eng=np.zeros((n,n),np.uint8)
    for f in J('ne_10m_admin_0_map_subunits'):
        s=f['properties'].get('SUBUNIT')
        if s=='Wales':fill(wal,f['geometry'],1)
        elif s=='England':fill(eng,f['geometry'],1)
    print('Wales on the map',round(wal.sum()*P*P/1e6),'km2')
    dW=nd.distance_transform_edt(wal==0);dE=nd.distance_transform_edt(eng==0);W=((dW<=dE)&(dW<6000/P)).astype(np.float32);W=cv2.GaussianBlur(W,(0,0),.7)
    # ---- lights of the other towns
    rng=np.random.default_rng(4);U=np.zeros((n,n),np.float32);box=lambda g:(lambda a:(a[:,0].min()>-12 and a[:,0].max()<4 and a[:,1].min()>47.5 and a[:,1].max()<58))(np.array(polys(g)[0][0]))
    u=np.zeros((n,n),np.uint8)
    for f in J('ne_10m_urban_areas'):
        if box(f['geometry']):fill(u,f['geometry'],1)
    ns=lambda s,sd:cv2.resize(np.random.default_rng(sd).random((n//s+2,n//s+2)).astype(np.float32),(n+2*s,n+2*s),interpolation=cv2.INTER_CUBIC)[:n,:n]
    U+=cv2.GaussianBlur(u.astype(np.float32),(0,0),1.6)*(.25+1.1*np.clip(ns(3,1)-.25,0,1)+.9*np.clip(ns(9,2)-.35,0,1))
    rd=np.zeros((n,n),np.float32)
    for f in J('ne_10m_roads'):
        g=f['geometry']
        if g is None or 'erry' in (f['properties'].get('type') or ''):continue
        for L in(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
            a=np.array(L)
            if a[:,0].min()<-12 or a[:,0].max()>4 or a[:,1].min()<47.5 or a[:,1].max()>58:continue
            cv2.polylines(rd,[np.round(to(a[:,0],a[:,1])*16).astype(np.int32)],False,.16 if (f['properties'].get('type')or'')=='Major Highway' else .08,1,cv2.LINE_AA,4)
    U+=cv2.GaussianBlur(rd,(0,0),.7)*(.3+1.4*ns(4,3))
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32);k=0
    for f in J('ne_10m_populated_places_simple'):
        lo,la=f['geometry']['coordinates']
        if not(-12<lo<4 and 47.5<la<58):continue
        x,y=to(np.array([lo]),np.array([la]))[0];p=max(3000,f['properties'].get('pop_max') or 0);r=max(1.6,(p/1e5)**.45*7.);q=int(4*r)+2;i,j=int(x),int(y)
        if not(q<i<n-q and q<j<n-q):continue
        U[j-q:j+q,i-q:i+q]+=.55*np.exp(-((xx[j-q:j+q,i-q:i+q]-x)**2+(yy[j-q:j+q,i-q:i+q]-y)**2)/(2*(r*.55)**2));k+=1
    # villages and small towns: scattered, denser where the towns are
    d=cv2.GaussianBlur(u.astype(np.float32),(0,0),45);pr=(.0010+.030*d);S=(rng.random((n,n))<pr).astype(np.float32)*rng.random((n,n)).astype(np.float32)**2;U+=cv2.GaussianBlur(S,(0,0),.9)*5.
    U*=(1-np.clip(W,0,1));print('towns',k,'lights',U.max())
    # ---- the rings
    r=np.geomspace(R0,R1,NR);th=np.arange(NA)/NA*2*math.pi;rr,tt=np.meshgrid(r,th,indexing='ij');E,N=rr*np.sin(tt),rr*np.cos(tt);lon,lat=inv(E,N)
    D={z:Dem(z,T) for z in(8,9,11,12,13)}
    h=D[8].at(D[8].H,lon,lat)
    for z,ra,rb in((9,1e12,2e12),(11,1e12,2e12),(12,20e3,25e3),(13,5.2e3,7.2e3)):
        w=D[z].inside(lon,lat,60)*(1-sm(ra,rb,rr));A=D[z].H
        if z>=11:A=np.where(A<-40,-40,A)
        h=h*(1-w)+D[z].at(A,lon,lat)*w
    # coast: a smooth outline; land that is lower than half a metre counts as sea
    L=D[8].at(cv2.GaussianBlur((D[8].H>1.).astype(np.float32),(0,0),.8),lon,lat)
    for z,ra,rb,s in((9,1e12,2e12,.8),(11,1e12,2e12,1.),(12,20e3,25e3,1.6),(13,5.2e3,7.2e3,3.)):
        w=D[z].inside(lon,lat,60)*(1-sm(ra,rb,rr));L=L*(1-w)+D[z].at(cv2.GaussianBlur((D[z].H>.6).astype(np.float32),(0,0),s),lon,lat)*w
    land=sm(.42,.58,L);h=np.maximum(h,0.)*land
    # the meadow: flat round the row of 96
    x,y=N,-E;ds=np.hypot(np.maximum(np.maximum(-x,x-1340.),0),y);q=sm(260.,1100.,ds);h0=3.5;h=(h-h0)*q*np.where(land>.5,1,1)+(1-q)*0.-h0*0
    h=np.where(land<.5,-h0+0*h,h);land=np.maximum(land,1-sm(500.,1400.,ds))
    mp=lambda A:cv2.remap(A,(E/P+o).astype(np.float32),(o-N/P).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    wa=mp(W)*land;to_=mp(U.astype(np.float32))*land
    # single wrong heights stick out like needles
    m5=nd.median_filter(np.pad(h,((0,0),(3,3)),'wrap'),size=(5,5),mode='nearest')[:,3:-3];bad=np.abs(h-m5)>np.maximum(18.,.055*rr*2*math.pi/NA*8);print('needles',int(bad.sum()));h=np.where(bad&(rr<60e3),m5,h)
    # relief: height above its surroundings (1.5 km and 7 km), to let the valleys glow a little more
    # equal parts of the country from north to south: b = share of Wales that lies further north
    ar=(W*(1)).copy();gE,gN=(xx-o)*P,(o-yy)*P;lo_,la_=inv(gE.ravel(),gN.ravel());H9=D[11].at((D[11].H>.6).astype(np.float32),lo_.reshape(n,n).astype(np.float64),la_.reshape(n,n).astype(np.float64));ar=W*H9;row=ar.sum(1);cum=np.cumsum(row)/row.sum();b=np.interp((o-N/P).ravel(),np.arange(n),cum).reshape(N.shape);print('land in Wales',round(ar.sum()*P*P/1e6),'km2')
    np.savez_compressed(out,h=np.clip(np.round(h*10),-32000,32000).astype(np.int16),land=(land*255).astype(np.uint8),wales=(np.clip(wa,0,1)*255).astype(np.uint8),town=(np.clip(to_/3.,0,1)**.5*255).astype(np.uint8),band=(b*65535).astype(np.uint16),r0=R0,r1=R1,R=R)
    print(out,round(os.path.getsize(out)/1e6,1),'MB');return h,land,wa,to_,b,x,y
if __name__=='__main__':
    h,land,wa,to_,b,x,y=main(sys.argv[1],sys.argv[2])
