import {b,p,ev,load,ok,errors} from './act.mjs';
await load();const r=await ev(()=>{const v=AM.visit;v.go('facts');AM.skip(.1);v.go('cards');AM.skip(.1);v.go('guess');AM.skip(.1);v.go('loss');AM.skip(.1);v.go('corr');AM.skip(.1);v.go('turn');AM.skip(.1);v.go('run');AM.skip(3);const o=[];
for(let n=0;n<12;n++){AM.skip(n<4?.4+n*.4:1.7+n*.21);const mid=!!v.way,go=v.going;v.go('trained');AM.skip(1.2);o.push([mid,v.S.cards.slice(0,3).map(c=>[+c.u.toFixed(3),+c.h.toFixed(3),+c.r.toFixed(2)].join('/'))]);v.resume=true;v.go('run')}return o});
for(const [m,c] of r)console.log(m?'in mid-air':'at rest   ',c.join('   '));console.log('errors',errors());await b.close();
