// D_geom.js : the numbers of station D (wall 2, logit rods, noise, bail). Single source of truth:
// st_D.js places with it, st_D.py builds with it (python reads it through node), D_test.mjs checks with it. Metres, world axes.
import {C,gumbelCam,XV} from './core.js';
const PI=Math.PI;
export const G={
 NV:C.NV,NH:C.H,X0:-.05,XP:.22,Z0:.85,ZP:.27,
 ARM:C.ARM2,FALL:C.FALL2,RHO:C.RHO,         // lever arm, guide distance, moving pulley radius (all from core)
 RG:.012,OG:.030,                           // guide wheels are smaller (.012, not .018): neighbouring rows with w=+1 under w=-1 must clear. OG=RHO+RG
 RC:.0036,                                  // cord radius
 YC:-.034,YL:-.018,                         // cord plane, lever mid plane
 // bars
 BTOP:.0115,BBOT:-.0245,BT:.010,BXR:5.075,TAIL:5.262,
 RKP:.013,RKM:.0025,RKX:-.52,               // rack pitch line above Z_h, module, x of a gap at rest (C's pinion)
 RS:[4,9,14,19],RR:.008,RZL:-.0325,RZU:.0195,RX0:-.52,RR0:.010, // bar rollers: columns (and the gauge post), radius, centre heights; left outrigger under C's pinion
 XG:-.20,XLP:-.39,XRP:5.20,                 // gauge post, left post, right post
 // frame
 XF:[0,5,9,14,18,23].map(v=>XV(v)+.027),
 // noise
 YS:.22,ZS:.42,R0:.09,KF:.006,RF:.009,ZO:.51,YO:.175,DF:.045,PT:.1,EYE:.040,
 RKW:.0240,RKC:.0420,                       // x offsets (from the cord) of rocker plate and hub cheek
 YKW:.0155,FGW:.0325,                       // x offsets of yoke and finger
 YT:.07,ZT:.205,RT:.018,                    // torsion shaft of the fulcrum slide, pinion radius (m .002, 18T)
 // temperature drive
 TX:-.27,TY:.0805,R1:.012,R2:.06,TYR:.10,TZL:.342,TZG:.26,
 // gear train to the noise shaft (m .0035): 22:68 at XA, 20:68 at XB
 MG:.0035,XA:-.213,XB:-.190,GY:.45,GZ:.55,
 // top
 ZROD:4.10,ZTP:4.06,XD:-.034,YD:-.068,YR:-.105,LR:.485,
 ZPL:-.018,XPL:.05,                        // trigger plunger height / x on its rod (lost motions GAP1 flap->plunger, GAP2 plunger->lath: below)
 NA:.32,RN:.0005,RFC:.0036,CHF:.0002,       // pallet of the flap: polar angle of its nose before the trip, nose radius ; flat face of the plunger: radius, chamfer
 YLA:-.056,BCY:-.038,BCZ:4.367,BCA:.047,BCO:.012,BCB:.053,GW:.011, // lath back face, bell crank pivot, upright arm (height, forward offset of its roller), wire arm, wire stroke wanted by E
 // interlock (one wire at a time): a row of 24 slugs end to end behind the laths ; a wedge on each lath can enter between two of them only by using up the slack of the row
 SLR:.003,SLY:-.0415,SLZ:4.235,SLO:-.0033,SLT:.55, // slug radius, axis y z, joint (x from the lath), slope of the wedge
 // bail
 XKL:-.285,XKR:5.315,YK:-.105,YFH:-.1285,ZFH:.016,FLR:.028, // guide columns, flap hinge (rel. bail), flap roller arm
 RLS:.030,YLS:.112,ZLS:3.69,                // level shaft (pinions 20T m.003)
 PADZ:3.99,XX:5.490,ZX:3.56,RX1P:.024,RX2P:.12,YP:.70,XPR:5.45, // carrier pad height at cam=0, cross shaft, pinions, F's pushrod
 TBX:5.22,TRZ:3.61,TUZ:4.545,TRC:.03,TRB:.2355,HRN:.05,HX:5.285,HRT:.005, // trip bar, trip shaft, upper crank, crank, half angle, horn
 BRX:5.335,BRY:-.163,BRR:.022,BRZ:-.06,     // spring barrel on the bail sleeve
};
export const ZH=h=>G.Z0+G.ZP*h, ZPV=h=>ZH(h)-G.ARM, XC=v=>XV(v)-G.FALL-G.RG;
// top pulley: plane turned so that the cord comes up in the wall plane and goes down in front, behind its rod
{const x0=-G.FALL-G.RG,dx=G.XD-x0,dy=G.YD-G.YC;G.RTP=Math.hypot(dx,dy)/2;G.TPX=(x0+G.XD)/2;G.TPY=(G.YC+G.YD)/2;G.TPA=Math.atan2(dy,dx);}
// lay shaft of the noise train
{const d1=45*G.MG,d2=44*G.MG,by=G.GY-G.YS,bz=G.GZ-G.ZS,b=Math.hypot(by,bz),a=(d2*d2-d1*d1+b*b)/(2*b),h=Math.sqrt(d2*d2-a*a);
 G.LY=G.YS+a*by/b-h*bz/b;G.LZ=G.ZS+a*bz/b+h*by/b;}
// trip shaft so that the bar just touches the flap roller at rest; tappet heights (relative to the carrier pad) for a trip at t=18 (cam -.367) and a reset at t=18.9 (cam +.211)
G.TRY=G.YFH-.009+G.TRC*Math.sin(G.TRB);
// (T1 .4 mm early, so that it is in touch, its spring loaded, until the horn has made its whole travel)
G.T1N=G.TRZ+G.HRN*Math.sin(G.TRB)+G.HRT-(G.PADZ-.3666);G.T2N=G.TRZ-G.HRN*Math.sin(G.TRB)-G.HRT-(G.PADZ+.211);
// flap: hinge to plunger line
G.FLT=G.ZFH-G.ZPL;                          // vertical distance hinge -> plunger axis (rel. bail bottom)
// the pallet's nose swings through the vertical (from -nb to +nb while it pushes), so it stays at one height on the plunger's flat face: only rods level with the bail are reached
G.ETF=Math.asin(2*G.TRC*Math.sin(G.TRB)/G.FLR);G.NB=G.ETF-G.NA;G.NR=(G.FLT-G.RFC+.0002)/Math.cos(G.NB);G.GAP1=G.NR*(Math.sin(G.NA)-Math.sin(G.NB));
G.PLF=G.YFH-G.YR-G.NR*Math.sin(G.NA)+G.RN+G.GAP1;   // front face of the plunger (rel. its node)
// lost motion plunger->lath so that the wire stroke is exactly GW at full trip
G.BCL=Math.hypot(G.BCA,G.BCO);G.BCD=Math.atan2(G.BCO,G.BCA);
export const crankQ=la=>la<=0?0:G.BCD+Math.asin((la-G.BCO)/G.BCL);   // bell crank angle for a lath travel la
{const q=Math.asin(G.GW/G.BCB),la=G.BCA*Math.sin(q)+G.BCO*(1-Math.cos(q));G.GAP2=G.NR*(Math.sin(G.NB)+Math.sin(G.NA))-G.GAP1-la;G.SLS=G.SLT*la;}   // SLS: slack of the interlock = one wedge fully in
// pitch curve of the noise cams (roller centre radius as a function of the cam angle); the follower stands on top of the shaft
export const pitch=(v,psi)=>G.R0+G.KF*gumbelCam(v,psi);
// cam as it is cut (and drawn): the envelope at 1440 angles, thinned to 20 um (Douglas-Peucker), points [z,y] of the cam frame
export function camPoly(v,N=1440,e=2e-5){const r=camOutline(v,N),p=r.map((q,i)=>[q*Math.cos(i/N*2*PI),q*Math.sin(i/N*2*PI)]),k=new Set([0]);p.push(p[0]);
 const dp=(a,b)=>{let m=0,j=-1;const [ax,ay]=p[a],dx=p[b][0]-ax,dy=p[b][1]-ay,l=Math.hypot(dx,dy)||1;for(let i=a+1;i<b;i++){const d=Math.abs((p[i][0]-ax)*dy-(p[i][1]-ay)*dx)/l;if(d>m){m=d;j=i;}}if(m>e){dp(a,j);k.add(j);dp(j,b);}};
 for(let q=0;q<4;q++){k.add(q*N/4);dp(q*N/4,(q+1)*N/4);}return [...k].sort((a,b)=>a-b).map(i=>p[i]);}
// physical cam outline: the envelope of the roller, polar, N points, angle measured from +z toward +y at psi=0 (cam frame)
export function camOutline(v,N=240){const M=N*8,r=new Float64Array(N).fill(1e9);
 for(let i=0;i<M;i++){const a=i/M*2*PI,R=pitch(v,a),w=Math.asin(G.RF/R);const i0=Math.ceil((a-w)/(2*PI)*N),i1=Math.floor((a+w)/(2*PI)*N);
  for(let j=i0;j<=i1;j++){const d=j/N*2*PI-a,q=R*Math.cos(d)-Math.sqrt(Math.max(0,G.RF*G.RF-(R*Math.sin(d))**2)),k=((j%N)+N)%N;if(q<r[k])r[k]=q;}}
 return Array.from(r);}
