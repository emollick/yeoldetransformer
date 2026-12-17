"""Measures the three machine pages in a real Chrome: the version that is live against the new one.
Both are read from this computer (a small file server on 127.0.0.1), so that the internet makes no difference.

  python start_test.py --live <folder> --new <folder> --out <folder> [--chrome <chrome.exe>] [--parts cold,fps,grain,pics,ladder,gpu] [--public] [--quick] [--headless]

<folder> for --live and --new: a copy of the repository (tw/web holds the two training pages, site the machine page).
With --public the new version is not read from --new but from the three public addresses, so its times include the internet.
Every "cold" run begins with an empty Chrome profile inside --out, so Chrome has none of the page's shader programs in store. Python 3.9 or newer, nothing to install."""
import argparse, base64, functools, http.server, json, os, pathlib, shutil, socket, struct, subprocess, sys, threading, time, urllib.request

A = argparse.ArgumentParser()
A.add_argument('--live', required=True); A.add_argument('--new', required=True); A.add_argument('--out', required=True)
A.add_argument('--chrome', default=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
A.add_argument('--parts', default='cold,fps,grain,pics'); A.add_argument('--only', default=''); A.add_argument('--repeat', type=int, default=2)
A.add_argument('--schemes', default='light,dark'); A.add_argument('--variants', default='', help='for gpu: filings,lamps,normals,all,engine'); A.add_argument('--pages', default='1,2,3', help='for gpu')
A.add_argument('--public', action='store_true', help='read the new version from the public addresses'); A.add_argument('--quick', action='store_true'); A.add_argument('--headless', action='store_true')
a = A.parse_args(); OUT = pathlib.Path(a.out).resolve(); OUT.mkdir(parents=True, exist_ok=True); (OUT / 'pics').mkdir(exist_ok=True)
HERE = pathlib.Path(__file__).resolve().parent; HOOK = (HERE / 'hook.js').read_text(encoding='utf-8')
LOG = open(OUT / 'log.txt', 'a', encoding='utf-8')
def say(*x):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(i) for i in x); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()

# ---------------------------------------------------------------- the file server
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    extensions_map = {'': 'application/octet-stream', '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
                      '.json': 'application/json', '.wasm': 'application/wasm', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.txt': 'text/plain; charset=utf-8'}
    engine = None # the text of another js/engine.js, for a variant
    def do_GET(self):
        if self.engine is None or not self.path.split('?')[0].endswith('/js/engine.js'): return super().do_GET()
        b = self.engine.encode(); self.send_response(200); self.send_header('Content-Type', self.extensions_map['.js']); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def log_message(self, *x): pass
def serve(folder, engine=None):
    if not pathlib.Path(folder).is_dir(): sys.exit(f'there is no folder {folder}')
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(type('V', (H,), {'engine': engine}), directory=str(folder))); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_address[1]
PORT = {v: {'tw': serve(pathlib.Path(p) / 'tw' / 'web'), 'site': serve(pathlib.Path(p) / 'site')} for v, p in (('live', a.live), ('new', a.new))}
# variants for the part "gpu": the new training pages with one part of the shader taken from the live ones, to see what that part costs
CUTS = {'filings': ('else if(vPalB.z<6.5){', '#ifdef AM_CURT\n        else if'), 'lamps': (".replace('#include <emissivemap_fragment>'", ".replace('#include <aomap_fragment>'"), 'normals': ('vec4 p4=vec4(position,1.);', '#endif\nvObj=position;')}
def variant(names):
    text = {v: (pathlib.Path(p) / 'tw/web/js/engine.js').read_text(encoding='utf-8') for v, p in (('live', a.live), ('new', a.new))}; s = text['new']
    for k in names:
        A0, A1 = CUTS[k]; i = s.index(A0); j = s.index(A1, i); m = text['live'].index(A0); s = s[:i] + text['live'][m:text['live'].index(A1, m)] + s[j:]
    return s
for v in filter(None, a.variants.split(',')):
    if v == 'engine': PORT['live_new-engine'] = {'tw': serve(pathlib.Path(a.live) / 'tw' / 'web', variant([]))} # the other way round: the live pages with the new shader
    else: PORT['new_live-' + v] = {'tw': serve(pathlib.Path(a.new) / 'tw' / 'web', variant(CUTS if v == 'all' else [v]))}
PAGE = {1: ('tw', 'index.html'), 2: ('tw', 'index2.html'), 3: ('site', 'index.html')}
PUBLIC = {1: 'https://train-the-answering-machine.netlify.app/', 2: 'https://ask-and-train-the-answering-machine.netlify.app/', 3: 'https://the-answering-machine.netlify.app/'}
def url(page, ver, q=''): k, f = PAGE[page]; return PUBLIC[page] + q if a.public and ver == 'new' else f'http://127.0.0.1:{PORT[ver][k]}/{f}{q}'

# ---------------------------------------------------------------- a small WebSocket client for Chrome's DevTools
class Tools:
    def __init__(self, ws):
        host, path = ws[5:].split('/', 1); h, p = host.split(':'); s = self.s = socket.create_connection((h, int(p)), timeout=30); s.settimeout(None)
        key = base64.b64encode(os.urandom(16)).decode(); s.sendall(f'GET /{path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
        b = b''
        while b'\r\n\r\n' not in b: b += s.recv(1)
        if b' 101 ' not in b.split(b'\r\n')[0]: raise RuntimeError(b)
        self.n = 0; self.wait = {}; self.got = {}; self.errors = []; self.lock = threading.Lock(); self.ev = threading.Condition(); threading.Thread(target=self.read, daemon=True).start()
    def exact(self, n):
        b = bytearray()
        while len(b) < n:
            c = self.s.recv(min(1 << 20, n - len(b)))
            if not c: raise ConnectionError('closed')
            b += c
        return bytes(b)
    def read(self):
        try:
            whole = b''
            while True:
                h = self.exact(2); op = h[0] & 15; n = h[1] & 127
                if n == 126: n = struct.unpack('>H', self.exact(2))[0]
                elif n == 127: n = struct.unpack('>Q', self.exact(8))[0]
                d = self.exact(n)
                if op == 9: self.frame(10, d); continue
                if op == 8: raise ConnectionError('closed')
                if op in (0, 1, 2): whole += d
                if h[0] & 128 and op in (0, 1, 2):
                    m = json.loads(whole.decode('utf-8')); whole = b''
                    if 'id' in m:
                        with self.ev: self.got[m['id']] = m; self.ev.notify_all()
                    elif m['method'] == 'Runtime.exceptionThrown':
                        e = m['params']['exceptionDetails']; self.errors.append((e.get('exception', {}).get('description') or e.get('text', ''))[:400])
                    elif m['method'] == 'Runtime.consoleAPICalled' and m['params']['type'] in ('error', 'warning'):
                        t = ' '.join(str(x.get('value', x.get('description', ''))) for x in m['params']['args'])[:400]
                        if 'GPU stall' not in t: self.errors.append(m['params']['type'] + ': ' + t)
        except Exception as e:
            with self.ev: self.got['end'] = str(e); self.ev.notify_all()
    def frame(self, op, d):
        m = os.urandom(4); n = len(d); h = bytes([128 | op]) + (bytes([128 | n]) if n < 126 else bytes([254]) + struct.pack('>H', n) if n < 65536 else bytes([255]) + struct.pack('>Q', n))
        k = (m * (n // 4 + 1))[:n]; body = (int.from_bytes(d, 'big') ^ int.from_bytes(k, 'big')).to_bytes(n, 'big') if n else b''
        with self.lock: self.s.sendall(h + m + body)
    def send(self, method, **p):
        with self.lock: self.n += 1; i = self.n
        self.frame(1, json.dumps({'id': i, 'method': method, 'params': p}).encode('utf-8')); return i
    def call(self, method, _t=240, **p):
        i = self.send(method, **p); end = time.time() + _t
        with self.ev:
            while i not in self.got:
                if 'end' in self.got: raise ConnectionError(self.got['end'])
                if not self.ev.wait(max(.01, end - time.time())) and time.time() > end: raise TimeoutError(method)
            m = self.got.pop(i)
        if 'error' in m: raise RuntimeError(method + ': ' + str(m['error']))
        return m['result']
    def js(self, code, t=240):
        r = self.call('Runtime.evaluate', _t=t, expression=code, returnByValue=True, awaitPromise=True)
        if 'exceptionDetails' in r: raise RuntimeError((r['exceptionDetails'].get('exception', {}).get('description') or str(r['exceptionDetails']))[:600] + '\n in ' + code[:200])
        return r['result'].get('value')
    def until(self, code, t=240, step=.05):
        end = time.time() + t
        while time.time() < end:
            if self.js(f'!!({code})'): return True
            time.sleep(step)
        raise TimeoutError(code)

# ---------------------------------------------------------------- Chrome
class Chrome:
    k = 0
    def __init__(self, extra=(), size=(1600, 1000)):
        Chrome.k += 1; self.dir = OUT / f'profile_{os.getpid()}_{Chrome.k}'; shutil.rmtree(self.dir, ignore_errors=True); self.dir.mkdir(parents=True)
        f = ['--no-first-run', '--no-default-browser-check', '--disable-sync', '--disable-default-apps', '--disable-extensions', '--disable-component-update', '--hide-crash-restore-bubble', '--mute-audio', '--remote-debugging-port=0', f'--user-data-dir={self.dir}',
             f'--window-size={size[0]},{size[1]}', '--window-position=20,20', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-features=CalculateNativeWinOcclusion,Translate']
        if a.headless: f += ['--headless=new', '--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
        self.p = subprocess.Popen([a.chrome, *f, *extra, 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pf = self.dir / 'DevToolsActivePort'
        for _ in range(600):
            if pf.exists() and len(pf.read_text().split('\n')) > 1: break
            time.sleep(.05)
        self.port = int(pf.read_text().split('\n')[0])
        for _ in range(200):
            try: L = [t for t in json.load(urllib.request.urlopen(f'http://127.0.0.1:{self.port}/json/list', timeout=5)) if t['type'] == 'page']
            except OSError: L = []
            if L: break
            time.sleep(.05)
        self.t = Tools(L[0]['webSocketDebuggerUrl']); self.t.call('Page.enable'); self.t.call('Runtime.enable'); self.t.call('Page.addScriptToEvaluateOnNewDocument', source=HOOK)
    def scheme(self, s, calm=False): self.t.call('Emulation.setEmulatedMedia', features=[{'name': 'prefers-color-scheme', 'value': s}, *([{'name': 'prefers-reduced-motion', 'value': 'reduce'}] if calm else [])])
    def go(self, u): self.t.errors.clear(); self.t.js('window.__old=1'); self.t.call('Page.navigate', url=u); self.t.call('Page.bringToFront')
    def close(self):
        try: self.t.call('Browser.close', _t=10)
        except Exception: pass
        try: self.p.wait(15)
        except Exception: self.p.kill()
        for _ in range(20):
            shutil.rmtree(self.dir, ignore_errors=True)
            if not self.dir.exists(): break
            time.sleep(.5)
    def pic(self, name, q=88): (OUT / 'pics' / (name + '.jpg')).write_bytes(base64.b64decode(self.t.call('Page.captureScreenshot', format='jpeg', quality=q)['data']))
    def press(self, sel, hold=.09):
        """a real press: the mouse goes to the middle of the button, down, up"""
        x, y, word = self.t.js(f"(()=>{{const e=document.querySelector({json.dumps(sel)}),r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,e.textContent]}})()")
        for t, b in (('mouseMoved', 'none'), ('mousePressed', 'left')): self.t.send('Input.dispatchMouseEvent', type=t, x=x, y=y, button=b, buttons=0 if b == 'none' else 1, clickCount=0 if b == 'none' else 1)
        time.sleep(hold); self.t.send('Input.dispatchMouseEvent', type='mouseReleased', x=x, y=y, button='left', buttons=0, clickCount=1); return word

# ---------------------------------------------------------------- what is read from the page
WATCH = """(()=>{const L=window.__gl;L.mark=n=>{L.marks.push(['mark',Math.round(performance.now()),n])};L.gaps=(a,b)=>L.marks.filter(m=>m[0]==='gap'&&m[1]+m[2]>a&&m[1]<b).map(m=>[m[1],m[2]])})()"""
STATE = """(a=>{const L=window.__gl,n=performance.now(),g=L.gaps(a,n),s=L.slow.filter(x=>x[1]>=a),t=L.long.filter(x=>x[0]>=a);return {from:Math.round(a),to:Math.round(n),longest_standstill:g.reduce((m,x)=>Math.max(m,x[1]),0),standstills:g.slice(0,12),long_tasks_ms:t.reduce((m,x)=>m+x[1],0),
 programs:L.links.filter(x=>x.t>=a).length,slow_calls:Object.entries(s.reduce((o,x)=>{const k=x[0];o[k]=o[k]||[0,0,0];o[k][0]++;o[k][1]+=x[2];o[k][2]=Math.max(o[k][2],x[2]);return o},{})).sort((p,q)=>q[1][1]-p[1][1]).slice(0,6)}})"""
now = 'performance.now()'
def state(t, a0): return t.js(f'{STATE}({a0})')
def load(c, page, ver, q=''):
    """opens the page and waits until it can be used; what happened in that time"""
    c.go(url(page, ver, q)); t = c.t
    for _ in range(4000):
        try:
            if t.js('!window.__old&&!!window.__gl&&!!document.body'): break
        except RuntimeError: pass
        time.sleep(.02)
    t.js(WATCH); t.until('window.READY'); r = {'ready_ms': round(t.js(now)), **{'start_' + k: v for k, v in state(t, 0).items() if k not in ('from', 'to')}}
    # a few seconds more: what is still made or sent to the card while the visitor already looks round
    n0 = t.js(now); time.sleep(3 if a.quick else 6); r['after'] = state(t, n0); return r

TO_READY = """(async()=>{const v=AM.visit,rest=()=>new Promise(r=>setTimeout(r,60)),T=[];const go=async(n,f)=>{const a=performance.now();f();T.push([n,Math.round(performance.now()-a)]);await rest()};
 for(const s of v.back?['facts','cards','guess','loss','corr','turn']:['tabs','facts','cards','guess','loss','corr','turn'])await go(s,()=>{v.go(s);AM.skip(1)});
 await go('meter',()=>{v.go('meter');AM.skip(2)});v.go('run');v.guide=false;v.halt=null;v.leg++;AM.skip(3);v.speed=6;const t0=performance.now();for(let i=0;i<400&&v.id!=='trained';i++){AM.until(()=>v.id==='trained',1.2,1/30);await rest()}v.speed=1;T.push(['training',Math.round(performance.now()-t0)]);await rest();window.__sheet=v.nudges;
 return T})()"""
TRAIN_ON = """(async()=>{const v=AM.visit;v.speed=6;for(let i=0;i<400&&v.id!=='trained';i++){AM.until(()=>v.id==='trained',1.2,1/30);await new Promise(r=>setTimeout(r,60))}v.speed=1;return v.nudges})()"""
CUT = """(async()=>{const v=AM.visit,rest=()=>new Promise(r=>setTimeout(r,60));v.go('cut1');AM.skip(4);await rest();v.go('cut2');AM.skip(1);v.run.finish('main');AM.skip(1);await rest();v.go('curtain');for(let i=0;i<9;i++){AM.skip(1);await rest()}
 for(const k of v.back?['rack','set1','push1','set2','push2']:['rack','set1','push1','set2','push2','keys']){if(v.id!==k)v.go(k);AM.skip(.6);v.asm.finish(k);AM.skip(.4);await rest()}if(v.id!=='ready')v.go('ready');AM.skip(.2);return v.id})()"""

# the carriages at work, until the heap of filings in the tray has grown to h (.9 when all is cut)
CUTTING = """(()=>{const v=AM.visit;if(v.id!=='cut2'){v.go('cut1');AM.skip(4);v.go('cut2');AM.skip(1)}AM.until(()=>v.S.cut.heap>%s,120,1/30);v.look('stacks');AM.skip(1.2);return v.S.cut.heap})()"""

# close above the tray with the filings, without the plates of text; and the plates back again. user: the page leaves the camera where it is
TRAY = "(()=>{AM.visit.user=true;document.querySelector('#app').classList.add('bare');AM.rig.lim.d[0]=.3;AM.rig.s={...AM.rig.s,x:.62,y:-9.8,z:.58,d:1.3,a:-.35,e:.55};AM.rig.goal=AM.rig.fly=null;AM.stage.dirty=true})()"
PLATES = "document.querySelector('#app').classList.remove('bare')"

# How much do the filings flicker? One view is drawn six times, each time shifted by another part of a pixel, and the pictures are shifted back again. What still differs between them is flicker.
# Gives for a view and a height h of the heap: pixels of the heap, brightness, contrast of the grain, flicker of single pixels, flicker after a soft filter (as the eye sees it)
GRAIN = """((view,h)=>{const v=AM.visit,C=AM.stage.camera,cv=AM.stage.renderer.domElement,W=cv.width,H=cv.height,PH=[[0,0],[.25,.4],[.5,.15],[.75,.55],[.35,.8],[.6,.3]];
 if(!window.__shift){const f=C.setViewOffset.bind(C);window.__shift=[0,0];C.setViewOffset=(a,b,x,y,c,d)=>f(a,b,x+__shift[0],y+__shift[1],c,d);window.__cv=document.createElement('canvas');__cv.width=W;__cv.height=H;window.__g=__cv.getContext('2d',{willReadFrequently:true})}
 const still=()=>AM.skip(1e-6,1e-6);v.cutter.speed=0;v.user=true;v.bench.live=true;if(typeof view==='string'){v.look(view);AM.skip(4)}else AM.rig.jump(view);const base={...AM.rig.s};
 const grab=heap=>{v.S.cut.heap=h;AM.rig.s={...base};AM.rig.goal=AM.rig.fly=null;v.bench.place();still();if(!heap)AM.W.node('L.heap',[0,0,-50],null,[1,1,1]);AM.stage.dirty=true;AM.skip(0);__g.drawImage(cv,0,0);const d=__g.getImageData(0,0,W,H).data,r=new Uint8Array(W*H);for(let i=0;i<r.length;i++)r[i]=(d[i*4]*54+d[i*4+1]*183+d[i*4+2]*19)>>8;return r};
 grab(1);const F=PH.map(s=>{__shift[0]=s[0];__shift[1]=s[1];return grab(1)});__shift[0]=__shift[1]=0;const A=grab(1),N=grab(0),M=[];grab(1);
 for(let y=4;y<H-4;y++)for(let x=4;x<W-4;x++){let n=0;for(let b=-3;b<4;b+=3)for(let a=-3;a<4;a+=3){const i=(y+b)*W+x+a;if(Math.abs(A[i]-N[i])>6)n++}if(n>=8)M.push(y*W+x)}
 const back=(f,[dx,dy])=>{const o=new Float32Array(W*H),seen=new Uint8Array(W*H),fx=1-dx,fy=1-dy;for(const m of M)for(let b=-1;b<2;b++)for(let a=-1;a<2;a++){const i=m+b*W+a;if(seen[i])continue;seen[i]=1;const j=i-1-W;o[i]=dx||dy?(f[j]*(1-fx)+f[j+1]*fx)*(1-fy)+(f[j+W]*(1-fx)+f[j+W+1]*fx)*fy:f[i]}return o};
 const soft=o=>{const r=new Float32Array(W*H);for(const i of M){let q=0;for(let b=-1;b<2;b++)for(let a=-1;a<2;a++)q+=o[i+b*W+a]*(2-Math.abs(a))*(2-Math.abs(b));r[i]=q/16}return r};
 const spread=L=>{let t=0;for(const i of M){let m=0,q=0;for(const o of L){m+=o[i];q+=o[i]*o[i]}m/=L.length;t+=Math.sqrt(Math.max(0,q/L.length-m*m))}return +(t/M.length).toFixed(2)};
 let m=0,c=0;for(const i of M)m+=A[i];for(const i of M){let q=0;for(let y=-3;y<4;y++)for(let x=-3;x<4;x++)q+=A[i+y*W+x];c+=(A[i]-q/49)**2}
 const R=F.map((f,k)=>back(f,PH[k]));return {pixels:M.length,brightness:+(m/M.length).toFixed(1),grain:+Math.sqrt(c/M.length).toFixed(1),flicker:spread(R),flicker_seen:spread(R.map(soft))}})"""
GRAIN_VIEWS = [('near', dict(x=.62, y=-9.75, z=.58, w=.55, h=.3, a=-.35, e=.55), .5), ('over', dict(x=.62, y=-9.75, z=.58, w=1.3, h=.75, a=-.35, e=.55), .9), ('stacks', 'stacks', .5), ('cards', 'cards', .9), ('bench', 'bench', .9)]

def presses(c, r, wait_ask, wait_go, warm=False):
    """the two buttons that everybody presses: Ask it something, then Set it going"""
    t = c.t; time.sleep(wait_ask); t.js("__gl.events.length=0;__gl.mark('before')"); t0 = t.js(now); w = c.press('#gb .main'); shown = w
    t.until('AM.mode==="ask"', 60, .01); t1 = t.js(now); r['ask'] = {'button': shown, 'waited_before_s': wait_ask, 'until_the_machine_ms': round(t1 - t0)}
    r['go'] = go_press(c, wait_go); r['ask'].update(state(t, t0)); r['ask']['events'] = t.js('__gl.events'); return r
def go_press(c, wait):
    t = c.t; time.sleep(wait); t0 = t.js(now); n = t.js('__gl.events.length'); w = c.press('#go'); ok = True
    try: t.until('AM.sim.running||AM.sim.turn>0', 12, .01)
    except TimeoutError: ok = False
    t1 = t.js(now); time.sleep(2.5); return {'button': w, 'waited_before_s': wait, 'counted_at_once': ok, 'until_it_runs_ms': round(t1 - t0), 'turned': t.js('AM.sim.turn'), 'events': t.js(f'__gl.events.slice({n})'), **state(t, t0)}

def cold(page, ver, scheme, n):
    c = Chrome(); r = {'part': 'cold', 'page': page, 'version': ver, 'scheme': scheme, 'n': n}
    try:
        c.scheme(scheme); r.update(load(c, page, ver)); t = c.t; r['parallel_compile'] = t.js("AM.stage.renderer.extensions.has('KHR_parallel_shader_compile')"); r['q'] = t.js('AM.stage.q'); r['size'] = t.js('[innerWidth,innerHeight,devicePixelRatio]')
        if n == 0 and page == 1: r['card'] = t.js("(()=>{const g=AM.stage.renderer.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):''})()")
        if page == 3: r['go'] = go_press(c, 0)
        else:
            if page == 2:
                r['go_first'] = go_press(c, 0); t.until('AM.visit.hall.ready'); t.js('AM.sim.speed=20;AM.until(()=>AM.sim.done,400,1/30,true);AM.skip(.5)'); a0 = t.js(now); t.js("document.querySelector('#again').click()"); t.until('AM.mode==="works"'); time.sleep(2.5); r['to_the_parts'] = state(t, a0); t.js('(()=>{const v=AM.visit;v.go("out");AM.skip(6);v.go("then");AM.skip(4);v.turnBack&&v.turnBack();AM.skip(8)})()')
            t.until('AM.visit.machine.ready'); a0 = t.js(now); r['steps'] = t.js(TO_READY); r['training_part'] = state(t, a0); a0 = t.js(now); r['at'] = t.js(CUT); r['assembly_part'] = state(t, a0)
            presses(c, r, (.3, 1.2)[n % 2], (0, .5)[n % 2])
        # once more in the same Chrome: a second visit
        r['second_visit'] = load(c, page, ver)
    except Exception as e: r['failed'] = f'{type(e).__name__}: {e}'[:700]
    r['console'] = sorted(set(c.t.errors))[:12]; c.close(); return r

FPS = """(s=>new Promise(r=>{let n=0,t0=0,last=0,worst=0;const f=t=>{AM.stage.dirty=true;if(!t0)t0=t;else{n++;worst=Math.max(worst,t-last)}last=t;if(t-t0<s*1000)requestAnimationFrame(f);else r([+(n/(t-t0)*1000).toFixed(1),Math.round(worst)])};requestAnimationFrame(f)}))"""
def fps(page, ver, scheme, n):
    """pictures a second with Chrome's brake off, every one drawn anew: how much the page asks of the computer"""
    c = Chrome(['--disable-gpu-vsync', '--disable-frame-rate-limit']); r = {'part': 'fps', 'page': page, 'version': ver, 'scheme': scheme, 'n': n, 'fps': {}}; s = 1 if a.quick else 4
    try:
        c.scheme(scheme); load(c, page, ver, '?q=3'); t = c.t; F = r['fps']; r['size'] = t.js('[innerWidth,innerHeight,devicePixelRatio,AM.stage.q]')
        def take(k): t.js(f'{FPS}(.5)'); F[k] = t.js(f'{FPS}({s})')
        if page == 1:
            t.until('AM.visit.machine.ready'); take('opening'); t.js("AM.visit.go('meter');AM.skip(6)"); take('meter')
            for v in ('bench', 'screws', 'cards', 'rec'): t.js(f"AM.visit.look({json.dumps(v)});AM.skip(3)"); take('view_' + v)
            t.js("(()=>{const v=AM.visit;v.go('run');v.guide=false;v.halt=null;v.leg++;AM.skip(5)})()"); take('training'); t.js(TRAIN_ON); t.js(CUTTING % .5); take('cutting'); t.js(TRAY); take('filings'); t.js(PLATES); t.js(CUT); t.js('AM.skip(4)'); take('finished_machine'); t.js('AM.visit.toMachine()'); t.until('AM.mode==="ask"'); time.sleep(2.5); take('asking')
        else: time.sleep(2); take('asking')
        t.js("document.querySelector('#go').click()"); time.sleep(1); take('answering'); t.js('AM.sim.speed=20'); take('answering_fast')
    except Exception as e: r['failed'] = f'{type(e).__name__}: {e}'[:700]
    r['console'] = sorted(set(c.t.errors))[:12]; c.close(); return r

def grain(page, ver, scheme, n):
    """how much the brass filings flicker when the camera moves by less than a pixel, in five views"""
    c = Chrome(size=(1600, 1000)); r = {'part': 'grain', 'page': page, 'version': ver, 'scheme': scheme, 'n': n, 'views': {}}
    try:
        c.scheme(scheme, True); load(c, page, ver, '?q=3'); t = c.t; t.until('AM.visit.machine.ready'); t.js(TO_READY); t.js("AM.visit.go('cut1');AM.skip(1)")
        for k, view, h in GRAIN_VIEWS: r['views'][k] = t.js(f'{GRAIN}({json.dumps(view)},{h})')
    except Exception as e: r['failed'] = f'{type(e).__name__}: {e}'[:700]
    r['console'] = sorted(set(c.t.errors))[:12]; c.close(); return r

GPU = """(s=>new Promise(done=>{if(!window.__raf){__raf=requestAnimationFrame.bind(window);__js=0;window.requestAnimationFrame=f=>__raf(t=>{const a=performance.now();f(t);__js+=performance.now()-a})}const st=AM.stage,gl=st.renderer.getContext(),E=gl.getExtension('EXT_disjoint_timer_query_webgl2');
 if(E&&!st.__r){st.__r=st.render;st.render=function(...a){const B=window.__q;if(!B)return st.__r.apply(st,a);const q=gl.createQuery();gl.beginQuery(E.TIME_ELAPSED_EXT,q);const o=st.__r.apply(st,a);gl.endQuery(E.TIME_ELAPSED_EXT);B.push(q);return o}}
 const Q=window.__q=[],T=[];let t0=0,n=0;const f=t=>{st.dirty=true;if(!t0){t0=t;__js=0}else n++;while(Q.length&&gl.getQueryParameter(Q[0],gl.QUERY_RESULT_AVAILABLE)){const q=Q.shift(),x=gl.getQueryParameter(q,gl.QUERY_RESULT)/1e6;gl.deleteQuery(q);if(!gl.getParameter(E.GPU_DISJOINT_EXT))T.push(x)}
  if(t-t0<s*1000)return __raf(f);const js=__js/n;window.__q=null;T.sort((a,b)=>a-b);const m=T.length,at=q=>m?+T[Math.floor(m*q)].toFixed(3):null;done([at(.5),at(.25),at(.75),m,Math.round(n/(t-t0)*1000),+js.toFixed(3)])};__raf(f)}))"""
# the tray at rest, half full: the page's own view of the cutters, and close above it
REST = """((near,h)=>{const v=AM.visit;v.cutter.speed=0;v.cutter.done=732*h/.9;v.user=true;v.S.cut.heap=h;v.look('stacks');AM.skip(4);if(near)AM.rig.jump({x:.62,y:-9.75,z:.58,w:.55,h:.3,a:-.35,e:.55});AM.rig.goal=AM.rig.fly=null;v.S.cut.heap=h;v.bench.place();AM.stage.dirty=true})"""
def gpu(page, ver, scheme, n):
    """how many milliseconds the graphics card works on one picture: [middle, lower and upper quarter, pictures measured, pictures a second, milliseconds of the page's own work for one picture]"""
    c = Chrome(['--disable-gpu-vsync', '--disable-frame-rate-limit']); r = {'part': 'gpu', 'page': page, 'version': ver, 'scheme': scheme, 'n': n, 'gpu': {}}; s = 1 if a.quick else 3
    try:
        c.scheme(scheme, True); load(c, page, ver, '?q=3'); t = c.t; G = r['gpu']; r['size'] = t.js('[innerWidth,innerHeight,devicePixelRatio,AM.stage.q]')
        def take(k): t.js(f'{GPU}(.4)'); G[k] = t.js(f'{GPU}({s})')
        if page == 1:
            t.until('AM.visit.machine.ready'); take('opening'); t.js("AM.visit.go('meter');AM.skip(6)"); take('meter'); t.js("AM.visit.look('cards');AM.skip(3)"); take('cards')
            t.js(TO_READY); t.js("AM.visit.go('cut1');AM.skip(1)"); t.js(f'{REST}(0,.5)'); take('stacks'); t.js(f'{REST}(1,.5)'); take('filings')
            t.js("AM.visit.user=false;AM.visit.cutter.speed=1"); t.js(CUT); t.js('AM.skip(4)'); take('finished_machine'); t.js('AM.visit.toMachine()'); t.until('AM.mode==="ask"'); time.sleep(2.5); take('asking')
        else: time.sleep(1); take('asking')
    except Exception as e: r['failed'] = f'{type(e).__name__}: {e}'[:700]
    r['console'] = sorted(set(c.t.errors))[:12]; c.close(); return r

def ladder(page, ver, scheme, n):
    """the page chooses its own picture quality (0 to 3, a computer begins at 2). Which one is it 2, 5 and 10 seconds after the start, in six visits one after the other?"""
    c = Chrome(); r = {'part': 'ladder', 'page': page, 'version': ver, 'scheme': scheme, 'n': n, 'visits': []}
    try:
        c.scheme(scheme); t = c.t
        for i in range(2 if a.quick else 6):
            c.go(url(page, ver))
            for _ in range(4000):
                try:
                    if t.js('!window.__old&&!!window.__gl&&!!document.body'): break
                except RuntimeError: pass
                time.sleep(.02)
            t.js(WATCH); t.until('window.READY'); t0 = t.js(now); q = []
            for w in (2, 5, 10):
                while t.js(now) - t0 < w * 1000: time.sleep(.05)
                q.append(t.js('AM.stage.q'))
            r['visits'].append({'quality': q, 'standstills_ms': [g[1] for g in t.js(f'__gl.gaps({t0},{now})')]})
    except Exception as e: r['failed'] = f'{type(e).__name__}: {e}'[:700]
    r['console'] = sorted(set(c.t.errors))[:12]; c.close(); return r

def pics(page, ver, scheme, n):
    c = Chrome(size=(1600, 1000)); r = {'part': 'pics', 'page': page, 'version': ver, 'scheme': scheme, 'n': n, 'pics': []}; pre = f'p{page}_{ver}_{scheme}_'
    def shot(k, w=1.3): time.sleep(w); c.pic(pre + k); r['pics'].append(pre + k)
    try:
        c.scheme(scheme, True); load(c, page, ver, '?q=3'); t = c.t; shot('1_first')
        def cam(g): t.js('(()=>{AM.rig.lim.d[1]=40;AM.rig.s={...AM.rig.s,...%s};AM.rig.fly=null;AM.rig.goal=null;AM.stage.dirty=true})()' % json.dumps(g))
        room = [('lamp', dict(x=.2, y=-2.7, z=5.85, d=3.2, a=-.5, e=-.12)), ('door', dict(x=8.55, y=4.2, z=1.7, d=6.5, a=-.35, e=.02)), ('door_far', dict(x=5.5, y=0, z=2.2, d=14, a=-.12, e=.04))]
        if page == 1:
            t.until('AM.visit.machine.ready'); t.js("AM.visit.go('meter');AM.skip(6)")
            for v in ('bench', 'tabs', 'screws', 'cards', 'cutters'): t.js(f"AM.visit.look({json.dumps(v)});AM.skip(3)"); shot('2_' + v)
            t.js(TO_READY); t.js('AM.skip(3)'); shot('3_trained'); t.js("AM.visit.look('rec');AM.skip(3)"); shot('3_recorder')
            for k, h in (('early', .1), ('half', .5)): t.js(CUTTING % h); shot('3_cutting_' + k, .6)
            t.js(TRAY); shot('3_tray_half', .6); t.js("AM.visit.run.finish('main');AM.skip(1)"); t.js(TRAY); shot('3_tray_full', .6); t.js(PLATES); t.js(CUT); t.js('AM.skip(4)'); shot('4_finished'); t.js('AM.visit.toMachine()'); t.until('AM.mode==="ask"'); shot('5_machine', 2.5)
        t.js("document.querySelector('#bare').click()")
        for k, g in room: cam(g); shot('6_' + k)
    except Exception as e: r['failed'] = f'{type(e).__name__}: {e}'[:700]
    r['console'] = sorted(set(c.t.errors))[:12]; c.close(); return r

# ---------------------------------------------------------------- the plan
P = a.parts.split(','); plan = []; R = 1 if a.quick else a.repeat
if 'cold' in P: plan += [(cold, page, ver, sch, n) for n in range(R) for page in (1, 3, 2) for sch in ('dark', 'light') for ver in ('live', 'new') if page != 2 or n == 0]
if 'fps' in P: plan += [(fps, page, ver, sch, n) for n in range(R) for page in (1, 3) for sch in ('dark', 'light') for ver in ('live', 'new')]
if 'gpu' in P: # every second round backwards, so that a card that grows warmer favours nobody
    for n in range(R): plan += [(gpu, page, ver, sch, n) for sch in a.schemes.split(',') for ver in list(PORT)[::-1 if n % 2 else 1] for page in map(int, a.pages.split(',')) if PAGE[page][0] in PORT[ver]]
if 'grain' in P: plan += [(grain, 1, ver, sch, 0) for sch in ('light', 'dark') for ver in ('live', 'new')]
if 'ladder' in P: plan += [(ladder, page, ver, sch, 0) for page, sch in ((1, 'light'), (2, 'light'), (3, 'dark')) for ver in ('live', 'new')]
if 'pics' in P: plan += [(pics, page, 'new', sch, 0) for page in (1, 3) for sch in ('light', 'dark')] + [(pics, 1, 'live', 'light', 0), (pics, 3, 'live', 'dark', 0)]
if a.only: plan = [x for x in plan if f'{x[0].__name__}{x[1]}{x[2]}{x[3]}' in a.only.split(',')]
res = []; say(len(plan), 'runs'); t00 = time.time()
for i, (f, page, ver, sch, n) in enumerate(plan):
    t0 = time.time()
    try: r = f(page, ver, sch, n)
    except Exception as e: r = {'part': f.__name__, 'page': page, 'version': ver, 'scheme': sch, 'n': n, 'failed': f'{type(e).__name__}: {e}'[:700]}
    r['took_s'] = round(time.time() - t0); res.append(r); (OUT / 'results.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
    s = f"{i + 1}/{len(plan)} {f.__name__} page {page} {ver} {sch} #{n}: {r['took_s']} s"
    if 'ready_ms' in r: s += f" | ready {r['ready_ms']} ms, longest standstill before {r['start_longest_standstill']}, after {r['after']['longest_standstill']}"
    if 'ask' in r: s += f" | Ask it something: machine after {r['ask']['until_the_machine_ms']} ms, longest standstill {r['ask']['longest_standstill']}, {r['ask']['programs']} programs made"
    if 'go' in r: s += f" | Set it going: {'counted' if r['go']['counted_at_once'] else 'LOST'} after {r['go']['until_it_runs_ms']} ms, longest standstill {r['go']['longest_standstill']}"
    if 'second_visit' in r: s += f" | second visit: ready {r['second_visit']['ready_ms']} ms, standstill {r['second_visit']['start_longest_standstill']}"
    if r.get('visits'): s += ' | quality after 2, 5 and 10 s: ' + ' '.join('/'.join(map(str, v['quality'])) for v in r['visits'])
    if r.get('fps'): s += ' | ' + ' '.join(f'{k} {v[0]}' for k, v in r['fps'].items())
    if r.get('gpu'): s += ' | ' + ' '.join(f"{k} {v and v[0]}/{v and v[5]}/{v and v[4]}" for k, v in r['gpu'].items()) + ' (card ms/page ms/pictures a second)'
    if r.get('views'): s += ' | ' + ' '.join(f"{k} grain {v['grain']} flicker {v['flicker_seen']}" for k, v in r['views'].items())
    if r.get('failed'): s += ' | FAILED ' + r['failed']
    if r.get('console'): s += ' | console: ' + ' // '.join(r['console'])[:300]
    say(s)
say('done in', round(time.time() - t00), 's')
