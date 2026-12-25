import sys; sys.path.insert(0,'/home/user/w614/review')
exec(open('/home/user/w614/review/sat.py').read())
start=time.time()
dead=set()
for n in range(6,17):
    for s in (6,7,8,9):
        if (s,n) not in claimed or s in dead: continue
        ex=claimed[s,n]
        if ex+1>n*(n-1)//2: continue
        r,H,t=solve(n,s,ex+1,limit=240)
        if r is None:
            print('s=%d n=%d ex=%d: UNSAT query TIMEOUT'%(s,n,ex),flush=True); dead.add(s); continue
        if r:
            print('s=%d n=%d: FOUND %d edges, free=%s %s  *** DISCREPANCY'%(s,n,len(H),free(n,s,H),H),flush=True); continue
        r2,H2,t2=solve(n,s,ex,limit=120)
        ok = r2 and len(H2)>=ex and free(n,s,H2)
        print('s=%d n=%2d ex=%d: >=ex+1 UNSAT (%.1fs); >=ex %s (%.1fs) [elapsed %.0f]'%(s,n,ex,t,'SAT verified' if ok else r2,t2,time.time()-start),flush=True)
        if t>100: dead.add(s)
