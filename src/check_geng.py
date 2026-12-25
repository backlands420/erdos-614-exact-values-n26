# Independent check with nauty geng + brute-force PRUNE: no graph with ex+1 edges, same number with ex edges.
import re,subprocess,sys,time
def load(s):
    r={}
    for l in open(f'res_{s}.txt'):
        m=re.match(r'RESULT s=\d+ n=(\d+) ex=(\d+) f=(\d+) extremal=(\d+)',l)
        if m: r[int(m[1])]=(int(m[2]),int(m[4]))
    return r
s=int(sys.argv[1]); lim=float(sys.argv[2]); R=load(s)
def run(n,d,lo,hi,to):
    p=subprocess.run(['./ind/geng%d'%s,'-u',f'-d{d}',str(n),f'{lo}:{hi}'],capture_output=True,text=True,timeout=to)
    return int(re.search(r'(\d+) graphs generated',p.stderr)[1])
prev=(s-1)*(s-2)//2
for n in sorted(R):
    ex,cnt=R[n]
    if n-1 in R: prev=R[n-1][0]
    elif n==s: prev=(n-1)*(n-2)//2
    else: break
    t=time.time()
    try:
        a=run(n,max(ex+1-prev,0),ex+1,n*(n-1)//2,lim); b=run(n,max(ex-prev,0),ex,ex,lim)
    except subprocess.TimeoutExpired: print(f's={s} n={n} geng timeout'); break
    print(f's={s} n={n} ex={ex}: graphs with more edges={a}; extremal geng={b} mine={cnt} {"OK" if a==0 and b==cnt else "MISMATCH"} ({time.time()-t:.1f}s)',flush=True)
