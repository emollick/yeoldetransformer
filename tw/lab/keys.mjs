import fs from 'fs';import {fromModel,OFF} from '../web/js/net.js';import {WORDS as V} from '../web/kin/W_geo.js';
for(const f of ['web/dev_s0.json','web/kin/model.json']){const p=fromModel(JSON.parse(fs.readFileSync(f)));console.log('==',f);
 for(let v=0;v<24;v++){const a=(o,n)=>[...Array(n).keys()].map(i=>p[o+v*n+i].toFixed(2).padStart(5)).join(' ');console.log(V[v].padEnd(9),'K',a(OFF.K,2),' Q',a(OFF.Q,3),' V',a(OFF.V,4),' R',a(OFF.R,4))}}
