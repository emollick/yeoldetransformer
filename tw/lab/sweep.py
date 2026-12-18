import subprocess,sys,re,concurrent.futures as cf
def run(opt,n,s0=0):
    q=max(1,n//4)
    with cf.ThreadPoolExecutor(4) as ex:
        outs=list(ex.map(lambda k:subprocess.run(['./lab','-s0',str(s0+k*q),'-sn',str(q)]+opt.split(),capture_output=True,text=True).stdout,range(4)))
    gap,first,hold,miss,ms,t=[],[],[],[],[],0
    for o in outs:
        for l in o.splitlines():
            m=re.match(r'seed (\d+) facts (\d+) acc (\S+) gap (\S+) loss (\S+) first56 (\S+) hold (\S+) .* (\S+) ms/step',l)
            if not m:continue
            t+=1;ms.append(float(m[8]))
            if int(m[2])==56:gap.append(float(m[4]));first.append(int(m[6]));hold.append(int(m[7]))
            else:miss.append(int(m[2]))
    p=lambda a,f:sorted(a)[min(len(a)-1,int(len(a)*f))] if a else -1
    print(f"{opt:60s} {len(gap)}/{t} gap p10 {p(gap,.1):.2f} p50 {p(gap,.5):.2f} | first p50 {p(first,.5)} p90 {p(first,.9)} | hold p50 {p(hold,.5)} p90 {p(hold,.9)} | {sum(ms)/max(1,len(ms)):.2f}ms | missed {sorted(miss)}",flush=True)
if __name__=='__main__':
    n=int(sys.argv[1])
    for o in sys.argv[2:]:run(o,n)
