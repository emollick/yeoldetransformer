"""Hands over files that are too big for the results branch: puts them into the release 'pieces' of the private repository cthulhu-film-work, from where they are fetched and then deleted there.
   python ship.py FILE [FILE2 ...]        --try : only looks whether the way is open"""
import os,sys,shutil,subprocess,time
R=os.environ.get('EX_PIECES','emollick/cthulhu-film-work');gh=shutil.which('gh') or r'C:\Program Files\GitHub CLI\gh.exe';NW=dict(creationflags=0x08000000) if os.name=='nt' else {}
def run(*c,t=3000):
    r=subprocess.run([gh,*c],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,timeout=t,**NW);return r.returncode,r.stdout.decode('utf-8','replace')
if '--try' in sys.argv:
    c,o=run('release','view','pieces','-R',R,'--json','tagName',t=90);print('way open' if c==0 and 'pieces' in o else 'NOT OPEN '+o[-300:],flush=True);sys.exit(c)
for f in sys.argv[1:]:
    t=time.time();c,o=run('release','upload','pieces',f,'-R',R,'--clobber')
    if c:print('NOT SENT',f,o[-400:],flush=True);sys.exit(1)
    print('sent',os.path.basename(f),os.path.getsize(f),'bytes in',round(time.time()-t),'s',flush=True)
