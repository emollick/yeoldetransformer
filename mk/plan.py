import sys;sys.path.insert(0,'/home/user/w/mk')
from sheet import *
p=srv().ask(cmd='plan')['plans']
for c,P in enumerate(p):
    print(c,P['choice'],'forced' if P['forced'] else '','T',P['T'],'n',P['n'],'last',P['ctx'][-1] if P['ctx'] else None,'q',[round(x,2) for x in P['q']],'r',[round(x,2) for x in P['r']])
    if c>=5:
        for R in P['reads'][:16]:
            if R['id']:print('     slot',R['j'],R['id'],'key',[round(x,2) for x in R['key']],'D',round(R['D'],2),'a',round(R['a'],4),'v',[round(x,2) for x in R['v']],'x',[round(x,3) for x in R['x1']])
