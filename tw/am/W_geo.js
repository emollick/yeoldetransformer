// W_geo.js: where the parts of the training works stand. World metres, z up, the visitor is on the -y side. Read by the Blender scripts (W_lib.py) and by the page.
export const X0=.15,CP=.22;                                  // middle of the works; distance between columns: the same as between the machine's magazines
export const colX=v=>X0+(v-11.5)*CP;                         // column of word v
export const TREAD=.105,RISE=.06,Y0=-9.30,Z0=.98;            // the banks of screws climb like stairs: depth and height of one row, first row
export const SLOPE=RISE/TREAD;
export const gy=g=>Y0+TREAD*g,gz=g=>Z0+RISE*g;                // row g of the whole slope: y of its screws, top of its tread
export const HU=.07,CAPZ=.085;                               // height of a screw head per unit, height of its underside above the tread at 0
export const SX=-.052,BX=.058,BL=.090,BR=.0225,BDY=-.0555,BDZ=-.030; // in a cell: x of the screw, x and length of its indicator drum, radius, its place before and below the edge of the tread
export const LEAD=.012;                                      // metres a screw rises in one turn
export const TW=.21,TH=.20,TT=.012,CUT=.025,NT=12,BH=.25;     // brass plates: width, height, thickness; metres per unit of a step; plates in a stack; height of a blank
const K0=0,Q0=48,V0=120,R0=216,W1=312,B0=408,W2=420,C0=708;   // where each kind of number starts in the list of 732
export const OFF={K:K0,Q:Q0,V:V0,R:R0,W1,b:B0,W2,c:C0,N:732};
// banks: rows from the front to the back. par(col,row) = which of the 732 numbers sits there
const rowA=[['K',2,0],['K',2,1],['V',4,0],['V',4,1],['V',4,2],['V',4,3],['R',4,3],['R',4,2],['R',4,1],['R',4,0],['Q',3,2],['Q',3,1],['Q',3,0]];
export const BANK=[
 {id:'A',n:24,rows:13,g0:0,x:colX,par:(v,r)=>{const [k,n,i]=rowA[r];return OFF[k]+v*n+i}},
 {id:'B',n:9,rows:12,g0:17,x:c=>X0+(c-4)*.297,par:(c,r)=>c<8?W1+r*8+c:B0+r},
 {id:'C',n:24,rows:13,g0:33,x:colX,par:(v,r)=>r<12?W2+v*12+r:C0+v}];
export const rowName=(b,r)=>b===0?rowA[r][0]+rowA[r][2]:'';
export const XL=colX(0)-.19,XR=colX(23)+.19;                  // inner faces of the side frames
export const FS={dy:0,dz:-.266,r:.006,pin:.010};             // feed shaft under a row: place, radius, its pinions
export const DISC={x:.017,w:.012,r:.044,dz:-.212,T:44,mod:.002};// disc beside a screw's spindle: face at x from the spindle, thickness, radius, height of its centre
export const ROLL={r:.0165,w:.008,max:.033};                  // roller on the spindle
// gear train on the side frames: one gear on every feed shaft, a large one over each gangway
const p=Math.hypot(TREAD,RISE);export const GT=24,GM=p/24,GR=p/2,GA=Math.atan2(RISE,TREAD);
export const GTI=(()=>{const d=Math.hypot(TREAD*5,RISE*5);const T=Math.round((d-p)/GM);return {T,r:T*GM/2,d}})();
export const gearsOf=()=>{const o=[];let dir=1,ang=0,prev=null;                                      // [name, y, z, teeth, radius, direction, angle at rest]
 const add=(nm,y,z,T,r)=>{if(prev){const a=Math.atan2(z-prev.z,y-prev.y);dir=-prev.dir;ang=a+Math.PI+Math.PI/T-(prev.ang-a)*(prev.T/T)*1;ang=a+Math.PI-((prev.ang-a)*prev.T/T)+Math.PI/T}prev={nm,y,z,T,r,dir,ang};o.push(prev)};
 for(let b=0;b<3;b++){const B=BANK[b];if(b){const a=prev,y=gy(B.g0),z=gz(B.g0)+FS.dz,dx=y-a.y,dz=z-a.z,D=Math.hypot(dx,dz),R=GR+GTI.r,h=Math.sqrt(Math.max(0,R*R-D*D/4));add('i'+b,(a.y+y)/2+dz/D*h,(a.z+z)/2-dx/D*h,GTI.T,GTI.r)}
  for(let r=0;r<B.rows;r++)add(B.id+r,gy(B.g0+r),gz(B.g0+r)+FS.dz,GT,GR)}
 return o};
// score bench behind the top bank
export const SC={y:-4.27,z0:4.30,u:.16,r:.017,pw:.206,ph:.082,slide:3.80}; // rods: y, height of the top at score 0, metres per unit, radius; plate; lower guide
export const BAR={h:.06,d:.07,x0:colX(0)-.17,x1:colX(23)+.17,gap:.034,free:.15};// the weight bar: section, ends, length of a spring squeezed shut, and left alone
export const TROL={z:5.02,r:.070,y:-.056,dz:-.030};                            // rail of the trolley that hangs a weight on the right word's rod
export const SIGN={x0:X0-2.05,x1:X0+2.05,z0:5.20,z1:5.47,y:-4.33};// the long sign above
export const LOSSD={x:XL-.50,y:-4.36,z:4.62,r:.27};            // the loss dial
// plates waiting in front of the first bank, one stack per word, and pulley plates in front of the other two
export const RACK={y:-9.725,z:.80};                          // front face of the first plate, middle height
// cutting carriages, one for each bank. Lengths are measured from the first row of the bank (y from its screws, z from its tread) and from the middle of the column (x).
// A feeler rests on each of the 13 (12) screw heads of one column. Its axle pushes a rod, the rod tilts a small standing lever, a second rod tilts a bell crank, and the bell crank lifts or lowers one cutter.
export const CR={ro:[-.1575,.142],toe:[.007,.1216],tr:.008,up:1.25,   // axle of a feeler; centre of its little wheel when the screw stands at 0; radius of the wheel; height to which it is lifted for travelling
 s:.05,lift:.060,idz:.090,up2:.055,                                    // bell cranks: short arm, lift of their axle between two cuts (second row, first row); standing levers: height of their axle
 side:.117,st:.008,lo:.214,hi:.325,rail:-.095,rr:.010,rope:[-.165,.030],dx:.130,dz:.066,rs:.022,park:X0-11.5*CP-.42,
 cars:[
  {id:'A',bank:0,tip:-.080,zp:.118,zb:.045,front:-.635,gangs:[{r0:0,n:6,x0:-.0875,dx:.035,yq:-.45,yp:-.50,b:.11,sg:1,d:.0345,T:14,m:.0025,Ti:20,idy:-.275},{r0:6,n:7,x0:-.09,dx:.03,yq:-.58,yp:-.53,b:.13,sg:-1,d:.0295,T:12,m:.0025,Ti:20,idy:-.305}]},
  {id:'B',bank:1,tip:-.240,zp:.083,zb:.002,front:-.415,gangs:[{r0:0,n:12,x0:-.09625,dx:.0175,yq:-.345,yp:-.395,b:.12,sg:1,d:.0168,T:10,m:.00175,Ti:28,idy:-.25}]},
  {id:'C',bank:2,tip:-.240,zp:.083,zb:.002,front:-.415,gangs:[{r0:0,n:13,x0:-.096,dx:.016,yq:-.345,yp:-.395,b:.12,sg:1,d:.0152,T:10,m:.0016,Ti:32,idy:-.25}]}]};
{const rt=Math.hypot(CR.ro[0]-CR.toe[0],CR.ro[1]-CR.toe[1]),f0=Math.atan2(CR.toe[1]-CR.ro[1],CR.toe[0]-CR.ro[0]),be=GA/2;CR.rt=rt;CR.f0=f0;CR.be=be;
 for(const C of CR.cars)for(const g of C.gangs){g.L1=HU*g.b/rt/CUT*CR.s;g.ln=C.zp-C.tip;                                // long arm of the bell crank; from the tip of a cutter to its collar
  const y1=CR.ro[0]-Math.sin(GA)*g.b,z1=CR.ro[1]+Math.cos(GA)*g.b;g.e=(z1+SLOPE*(g.idy-y1)-CR.idz)/(Math.cos(be)+SLOPE*Math.sin(be));}}
export const RAM={y0:RACK.y+.0085,pt:.0205,stroke:.42,hole:.045,r:.019,len:.54};  // stacks of 12 tablets: middle of the first one, distance, stroke through the cutters, hole above the middle, round bar behind
export const CAS=[null,{n:9,y:-.318,th:.10,dy:-.060},{n:24,y:-.318,th:.10,dy:-.060}];      // pulley plates in front of the other two banks: place (from the first row), height, stroke
export const TAU=2*Math.PI;
// quaternions
export const qx=a=>[Math.sin(a/2),0,0,Math.cos(a/2)],qy=a=>[0,Math.sin(a/2),0,Math.cos(a/2)],qz=a=>[0,0,Math.sin(a/2),Math.cos(a/2)];
export const qm=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
export const clamp=(x,a,b)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t,ss=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t)};
export const WORDS="IS THE ? GREAT QUESTION ! . NOT PERHAPS TEA CAT MOON TRAIN QUEEN CHEESE GHOST EGG HOT LATE ASLEEP ROUND REAL HUNGRY MINE".split(' ');
// dials on the wings of the middle bank, in the plane of the slope
const dl=(x,k)=>{const y=gy(17)-.065+.0+Math.cos(GA)*k,z=gz(17)-.02+Math.sin(GA)*k;return [x,y-.012*Math.sin(GA),z+.012*Math.cos(GA)]};
export const dialX=k=>dl(X0-2.02+(k>>2)*.36-.18,.235+(3-(k&3))*.335),dialY=k=>dl(X0+2.02+((k/4|0)-1)*.345,.235+(3-(k&3))*.335);
export const more=()=>({dialX:[...Array(8).keys()].map(dialX),dialY:[...Array(12).keys()].map(dialY)});
// two boards beside the works, turned towards the visitor: loss recorder on the left, fact board on the right. Local frame: x to the right, y away from the visitor, z up
export const REC={x:-4.02,y:-7.35,yaw:.40,px0:-.76,px1:.76,pz0:1.64,pz1:2.68,pen:-.062,l0:-.35,l1:5};       // l0, l1: loss at the lower and at the upper edge of the sheet
// the row of numbers above the sheet: perplexity = e^loss. All in the recorder's local frame.
// A cord runs over the pen's beam and round a pulley on the pen, so it pays out twice the pen's fall; it turns a drum, the drum turns a gear (12:96, with an idler of 24). On the gear sits a spiral cam cut as e^loss.
// The roller on the cam lifts a rack, and the rack turns a shaft with 25 cams, 12 degrees for each word. Each cam holds up one number (24 of them, and OVER 24)
export const PPX=(()=>{const D=Math.PI/180,o={cy:-.080,cz:2.742,ax:.820,bp:{r:.012,dx:.022},sp:{r:.010,dz:.0695},dr:{x:-.912,r:.048,y:-.080,p:.0028,n0:.6},m:.002,T:[12,24,96],yg:-.055,ys:-.072,ro:.008,f0:.038,step:12*D,rp:.012,
   cs:{y:-.055,z:2.918,hi:.044,lo:.0325,w:.012},n:25,pitch:.064,x0:-.768,ramp:.2,hz:3.018,hd:.0045,fall:Math.PI/2,lmax:REC.l1,z0:2.846,z1:3.205};
 o.dr.z=o.cz-o.dr.r;o.k=o.rp*o.step;o.hr=(o.cs.hi-o.cs.lo)/o.fall;o.hy=o.cs.y-o.hd-o.hr;                   // a number falls back through a quarter turn while its rod sinks; hr: radius of the small wheel on its hinge
 const a=160*D,L=.1545,r1=o.m*18,r2=o.m*60,q=Math.acos((r1*r1+L*L-r2*r2)/(2*r1*L));o.G=[o.dr.x+L*Math.cos(a),o.dr.z+L*Math.sin(a)];o.I=[o.dr.x+r1*Math.cos(a+q),o.dr.z+r1*Math.sin(a+q)];
 o.lh=(REC.pz1-REC.pz0)/(REC.l1-REC.l0);                                                                              // metres of the sheet for a loss of 1
 o.turn=2*o.lh/o.dr.r*o.T[0]/o.T[2];                                                                         // the gear turns this far (rad) for a loss of 1
 return o})();
export const ppOf=l=>Math.exp(Math.min(l,Math.log(25)));                                                     // what the cam makes of a loss
export const FACT={x:4.36,y:-7.35,yaw:-.40,x0:-.485,dx:.185,z0:2.66,dz:.135,ax:.030,R:.112/Math.sqrt(3),len:.150,lamp:.079};
export const local=(F,x,y,z)=>{const c=Math.cos(F.yaw),s=Math.sin(F.yaw);return [F.x+c*x-s*y,F.y+s*x+c*y,z]};
export const NOUNS=[9,10,11,12,13,14,15,16],ADJS=[17,18,19,20,21,22,23];
// cards: a desk in front of the rack, sloped towards the visitor. Pile to read on the left, reading frame in the middle, pile already read on the right
export const DESK={y:-10.33,z:.455,tilt:50*Math.PI/180,w:1.42,h:.36,pitch:1.56,t:.0012,n:489};
export const onDesk=(u,v,h)=>{const c=Math.cos(DESK.tilt),s=Math.sin(DESK.tilt);return [X0+u,DESK.y+c*v-s*h,DESK.z+s*v+c*h]};   // u along the desk, v up its slope, h out of it
export const FLAP={u0:.335,u1:.675,v0:-.095,v1:.095};
// hand crank, control stand, steam engine
export const HCR={x:XR+.26,y:-9.98,z:gz(0)+FS.dz,r:.17};
export const STAND={x:-3.70,y:-9.75,z:1.02,yaw:.28,dr:.072,dw:.082,tilt:32*Math.PI/180};
export const ENG={x:4.86,y:-9.76,z:gz(0)+FS.dz,r:.125,l:.52,yf:-9.52,R:.56,cx0:3.46,cx1:3.84,ecc:.028,ye:-9.60,vx:4.02,vz:.262,gx:4.16,gz:1.02,gy:-9.43,pr:.045};
// ---------------------------------------------------------------- putting the machine together
// where the parts that hold numbers wait: shift from their place in the machine
export const AWAY={wall:[0,-1.70,0],rack:[0,-1.45,.95],keys:[0,-2.70,0]};
// setting benches, one in front of each wall. x: the machine's, y: from the plane of the wall. A bridge with a tall ladder runs along the bench. Twelve (thirteen) pins stand on the steps of the plate of one column;
// each pin hangs on a wire that is wound on a small drum; the gear beside the drum moves a bar; the finger on the bar pushes a pulley to its place
export const BENCH={rail:[-.30,-.52],zr:.500,rr:.012,yt:-.41,zt:.660,wr:.028,zw:.539,ztray:.900, // rails; plane of the plates, pins, wires; top of a step for the number 0; wheels; height of the tray's origin
 rd:.0125,yg:-.356,yb:-.356,m:.0025,hx:.150,uy:[-.330,-.300],pin:.235,col:.125,col2:.0135,        // drum, plane of the gears and racks, module, uprights at x=+-hx; pin: length, height and thickness of its collar
 walls:[
  {id:'C',bank:1,n:9,rows:12,xs:[...Array(9).keys()].map(c=>-2.84+.297*c),x0:-.09625,dx:.0175,up:1.32,r:Array(12).fill(.045),zp:[...Array(12).keys()].map(h=>.85+.27*h+.230),zf:[...Array(12).keys()].map(h=>.85+.27*h),fx:.050,piv:.166,fl:.034,bed:[-3.10,-.20],tray:-1.802},
  {id:'D',bank:2,n:24,rows:13,xs:[...Array(24).keys()].map(c=>-.05+.22*c),x0:-.096,dx:.016,up:1.10,r:[...Array(12).fill(.0425),.040],zp:[...Array(12).keys()].map(h=>.765+.27*h+.165).concat(4.222),zf:[...Array(12).keys()].map(h=>.765+.27*h+.043).concat(4.104),fx:-.084,bed:[-.31,5.27],tray:2.33}]};
// crane: two runways under the ceiling, a chain hoist on each, a swan-neck frame on the tablet rack that reaches over the endless chain
export const CRANE={x:[.366,4.326],y:.17,zt:7.02,run:[-3.3,1.1],zb:7.19,eye:5.375,block:.150,hand:-.55,hr:.105,zh:6.93,zl:2.3,link:.034};
// curtain between the works and the machine
export const CURT={y:-3.45,z:5.62,x0:-8.42,x1:10.2,xm:.9,n:31,zb:.035};
