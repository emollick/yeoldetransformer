# robust.sh 'config' [b] : four processes
for i in 0 1 2 3; do node robust.mjs $((i*N)) $((i*N+N)) "$1" $2 > rb_$i.json & done; wait
node -e "
const fs=require('fs');const o=[0,1,2,3].flatMap(i=>JSON.parse(fs.readFileSync('rb_'+i+'.json')));const q=(k,f)=>{const a=o.map(r=>r[k]).sort((x,y)=>x-y);return a[Math.floor(f*(a.length-1))]};
console.log('$1','runs',o.length,'finished',o.filter(r=>r[1]).length,'| nudges med',q(2,.5),'p95',q(2,.95),'max',q(2,1),'| margin worst',q(3,0),'p5',q(3,.05),'med',q(3,.5),'| kicked',o.filter(r=>r[4]).length,'| open',q(5,.5),'first',q(6,.5),'half',q(7,.5),'all',q(8,.5),'| loss',q(9,.5),o.filter(r=>!r[1]).map(r=>r.join()).join(' ; '))"
