import time, threading, networkx as nx, re
exec(open('/home/user/w614/review/sat.py').read())

def adj(n,H):
    N=[0]*n
    for u,v in H: N[u]|=1<<v; N[v]|=1<<u
    return N

class Classes:
    def __init__(s): s.b={}; s.L=[]
    def add(s,n,E):
        G=nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E); tri=nx.triangles(G)
        key=tuple(sorted((G.degree(v),tri[v],tuple(sorted(G.degree(w) for w in G[v]))) for v in G))
        L=s.b.setdefault(key,[])
        if not any(nx.is_isomorphic(G,h) for h in L): L.append(G); s.L.append(list(E))

def extensions(n,s,base,d):
    "all free graphs on n vertices = free base on n-1 vertices plus vertex n-1 of degree d"
    x=n-1; N=adj(n-1,base)+[0]
    others=list(itertools.combinations(range(n-1),s-1))
    masks=[sum(1<<v for v in R) for R in others]
    # for each (s-1)-set R: it can be completed to a bad set by x iff all vertices of R with degree<2 have degree exactly 1;
    # then x must be adjacent to all of those 'need' and to at least 2 vertices of R
    cons=[]
    for R,m in zip(others,masks):
        need=0
        for v in R:
            k=bin(N[v]&m).count('1')
            if k==0: break
            if k==1: need|=1<<v
        else: cons.append((m,need))
    for T in itertools.combinations(range(n-1),d):
        t=sum(1<<v for v in T)
        if any((need&t)==need and bin(t&m).count('1')>=2 for m,need in cons): continue
        yield base+[(v,x) for v in T]

def sat_all(n,s,m,dmin,limit,first_only=False):
    "all (lex-leader) free graphs with >=m edges and min degree>=dmin; returns (complete, list)"
    cl,var=build(n,s,m,True)
    top=max(abs(x) for c in cl for x in c)
    for v in range(n):
        c=CardEnc.atleast(lits=[var[v,w] for w in range(n) if w!=v],bound=dmin,top_id=top,encoding=EncType.seqcounter)
        cl+=c.clauses; top=max(top,c.nv)
    out=[]; t0=time.time()
    with Solver(name='g4',bootstrap_with=cl) as S:
        t=threading.Timer(limit,lambda:S.interrupt()); t.start()
        while True:
            r=S.solve_limited(expect_interrupt=True)
            if r is None: return False,out
            if r is False: break
            mod=set(x for x in S.get_model() if x>0)
            E=[(u,v) for u,v in itertools.combinations(range(n),2) if var[u,v] in mod]
            out.append(E)
            if first_only: break
            S.add_clause([-var[u,v] for u,v in itertools.combinations(range(n),2) if var[u,v] in mod])
        t.cancel()
    return True,out

claimcnt={}
for sv in (6,7,8,9):
    for line in open('/home/user/w614/res_%d.txt'%sv):
        mm=re.match(r'RESULT s=(\d+) n=(\d+) ex=(\d+) f=\d+ extremal=(\d+)',line)
        claimcnt[int(mm[1]),int(mm[2])]=int(mm[4])

def chain(s,base_n,top_n,limit=420):
    t0=time.time()
    ex=claimed[s,base_n]
    ok,sols=sat_all(base_n,s,ex,0,limit)   # base: full enumeration; ex(base_n) proved in the first run
    assert ok
    C=Classes()
    for E in sols: C.add(base_n,E)
    print('s=%d n=%d base enumeration: %d classes (claimed %d) %.0fs'%(s,base_n,len(C.L),claimcnt[s,base_n],time.time()-t0),flush=True)
    for n in range(base_n+1,top_n+1):
        t1=time.time()
        p=claimed[s,n-1]; ex=claimed[s,n]; prev=C.L
        # optimality: no free graph with ex+1 edges
        d0=ex+1-p
        for B in prev:
            for G in extensions(n,s,B,d0):
                print('*** DISCREPANCY: found',len(G),'edges s=%d n=%d'%(s,n),G); return
        ok,sols=sat_all(n,s,ex+1,d0+1,limit,True)
        if sols: print('*** DISCREPANCY s=%d n=%d'%(s,n),sols[0]); return
        if not ok: print('s=%d n=%d optimality TIMEOUT'%(s,n),flush=True); return
        print('s=%d n=%2d ex=%d PROVED optimal (%.0fs)'%(s,n,ex,time.time()-t1),flush=True)
        if n==top_n: return
        t2=time.time()
        C=Classes()
        for B in prev:
            for G in extensions(n,s,B,ex-p): C.add(n,G)
        ok,sols=sat_all(n,s,ex,ex-p+1,limit)
        for E in sols: C.add(n,E)
        if not ok: print('s=%d n=%d enumeration TIMEOUT'%(s,n),flush=True); return
        print('s=%d n=%2d extremal classes: %d (claimed %d) %s (%.0fs)'%(s,n,len(C.L),claimcnt[s,n],'MATCH' if len(C.L)==claimcnt[s,n] else 'MISMATCH',time.time()-t2),flush=True)

import sys
for a in sys.argv[1:]:
    s,b,t,lim=map(int,a.split(':'))
    chain(s,b,t,lim)
