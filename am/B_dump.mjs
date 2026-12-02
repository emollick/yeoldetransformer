// hands the layout and the exact outlines (cams, hearts) to st_B.py
import * as B from './B_geo.js';
const J={G:B.G,...B.outlines(),snailA0:B.snailPitch(0)[1],lever0:B.beamAt(.05)};
process.stdout.write(JSON.stringify(J));
