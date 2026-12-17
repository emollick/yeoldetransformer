// dias.js: the list of the interactive diagrams. Each works with the numbers of a model (E.p), so what it shows is worked out on the spot and not drawn from memory.
// A diagram: id, g group, n name, q the question on its button, env 'now' | 'best' (which numbers, see dia.js), view the real part, lead, init, ctl, draw -> one string or several layers, drag, say, note.
import {loop,cards,softmax,loss} from './d_guess.js';
import {calc,back} from './d_net.js';
import {slope,nudge,wheel,first,spread} from './d_train.js';
import {plates,step,round,pulley} from './d_brass.js';
import {tablet,attention,row,score,tea} from './d_ask.js';
export const GROUPS=[['task','What the model does'],['guess','One guess'],['train','The training'],['brass','Numbers in brass'],['machine','The answer']];
export const DIAS=[loop,cards,calc,softmax,loss,slope,back,nudge,wheel,first,spread,plates,step,round,pulley,tablet,attention,row,score,tea];

const ICON='<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 3.500v13.500h14"/><path d="M5.500 14c2.500 0 3-8.500 5.500-8.500s2.500 5.500 5.500 5.500"/><circle cx="11" cy="5.500" r="1.500"/></svg>';
// the button that opens a diagram, with the question that the diagram answers; short: without the question
export const chip=(id,short)=>{const d=DIAS.find(x=>x.id===id);return d?`<button class="ex${short?' sh':''}" data-dia="${id}" aria-label="Diagram: ${d.q}">${ICON}<span>${short?'Diagram':`<i>Diagram</i><span class="q"> ${d.q}</span>`}</span></button>`:''};
