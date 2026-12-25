import subprocess,re,time,sys,os
from concurrent.futures import ThreadPoolExecutor
def lastn(f):
    r={}
    for l in open(f):
        m=re.match(r'(?:RESULT|PART) s=\d+ n=(\d+) ex=(\d+)',l)
        if m: r[int(m[1])]=int(m[2])
    return r
S={}
for s in (6,7,8,9,10):
    f=f'res_{s}.txt'
    d=lastn(f) if os.path.exists(f) else {}
    if s==10: d={}
    S[s]={'n':(max(d) if d else 9),'ex':(d[max(d)] if d else None),'t':0.5 if s!=10 else 0.2}
def lb(s,n):
    o=subprocess.run(['timeout','12','./ls_lb',str(s),str(n),'10'],capture_output=True,text=True).stdout.split('\n')
    o=[x for x in o if 'lb=' in x]
    return int(re.search(r'lb=(\d+)',o[-1])[1])
def part(a):
    s,n,T,r,mod,split=a
    return subprocess.run(['./dfs',str(s),str(n),str(T),str(r),str(mod),str(split)],capture_output=True,text=True).stdout
def solve(s,n,T):
    mod=400; split=max(9,n-9)
    best=-1; cnt=0; edges=''; nodes=0
    with ThreadPoolExecutor(4) as p:
        for o in p.map(part,[(s,n,T,r,mod,split) for r in range(mod)]):
            m=re.search(r'best=(-?\d+) count=(\d+) nodes=(\d+)(?: edges:(.*))?',o)
            if not m: raise RuntimeError('part failed '+o)
            b,c=int(m[1]),int(m[2]); nodes+=int(m[3])
            if b>best: best,cnt,edges=b,c,m[4] or ''
            elif b==best: cnt+=c
    return best,cnt,edges
start=time.time()
for spec in sys.argv[1:]:
    s,n,T=map(int,spec.split(':'))
    for T2 in (T,T-1,T-2):
        t=time.time(); best,cnt,edges=solve(s,n,T2); dt=time.time()-t
        if best<0: print(f'NONE s={s} n={n} T={T2} time={dt:.0f}s',flush=True); continue
        open(f'res3_{s}.txt','a').write(f'RESULT s={s} n={n} ex={best} f={n*(n-1)//2-best} extremal={cnt} edges:{edges}\n')
        print(f's={s} n={n} T={T2} ex={best} f={n*(n-1)//2-best} count={cnt} time={dt:.0f}s',flush=True); break
