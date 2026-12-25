import sys,time,threading
exec(open('/home/user/w614/review/sat.py').read())
def solve2(n,s,m,dmin,limit):
    cl,var=build(n,s,m,True)
    top=max(abs(x) for c in cl for x in c)
    for v in range(n):
        c=CardEnc.atleast(lits=[var[v,w] for w in range(n) if w!=v],bound=dmin,top_id=top,encoding=EncType.seqcounter)
        cl+=c.clauses; top=max(top,c.nv)
    with Solver(name='g4',bootstrap_with=cl) as S:
        t=threading.Timer(limit,lambda:S.interrupt()); t.start(); t0=time.time()
        r=S.solve_limited(expect_interrupt=True); t.cancel()
        H=None
        if r:
            mod=set(x for x in S.get_model() if x>0)
            H=[(u,v) for u,v in itertools.combinations(range(n),2) if var[u,v] in mod]
    return r,H,time.time()-t0
# chain: only use ex(n-1) values proved by this reviewer (all s, n<=13 in the first run)
proved={(s,13):claimed[s,13] for s in (9,8,7,6)}
start=time.time()
for n in (14,15,16,17):
    for s in (9,8,7,6):
        if (s,n-1) not in proved or (s,n) not in claimed: continue
        ex=claimed[s,n]; m=ex+1; p=proved[s,n-1]
        if p*n//(n-2) < m:
            print('s=%d n=%d ex=%d: upper bound by averaging alone'%(s,n,ex),flush=True); proved[s,n]=ex; continue
        if time.time()-start>1250: break
        r,H,t=solve2(n,s,m,m-p,300)
        if r is False: proved[s,n]=ex; res='UNSAT -> optimal'
        elif r is None: res='TIMEOUT'
        else: res='FOUND %d edges free=%s %s *** DISCREPANCY'%(len(H),free(n,s,H),H)
        print('s=%d n=%d ex=%d m=%d mindeg>=%d: %s (%.1fs)'%(s,n,ex,m,m-p,res,t),flush=True)
