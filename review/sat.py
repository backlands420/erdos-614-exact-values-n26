import sys, itertools, math, time, re, signal
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

def build(n,s,m,sym=True):
    var={}
    for u,v in itertools.combinations(range(n),2):
        var[u,v]=var[v,u]=len(var)//2+1
    top=n*(n-1)//2
    cl=[]
    # every s-set has a vertex whose degree inside the set is <=1
    for S in itertools.combinations(range(n),s):
        ys=[]
        for v in S:
            top+=1; y=top; ys.append(y)
            for a,b in itertools.combinations([w for w in S if w!=v],2):
                cl.append([-y,-var[v,a],-var[v,b]])
        cl.append(ys)
    edges=[var[u,v] for u,v in itertools.combinations(range(n),2)]
    card=CardEnc.atleast(lits=edges,bound=m,top_id=top,encoding=EncType.seqcounter if False else EncType.totalizer)
    cl+=card.clauses; top=max(top,card.nv)
    if sym:
        # lex-leader for every transposition (i j): row i <=lex row j, columns i,j omitted
        for i,j in itertools.combinations(range(n),2):
            eq=None
            cols=[c for c in range(n) if c!=i and c!=j]
            for idx,c in enumerate(cols):
                a,b=var[i,c],var[j,c]
                pre=[] if eq is None else [-eq]
                cl.append(pre+[-a,b])
                if idx<len(cols)-1:
                    top+=1
                    # prefix equal and a==b  =>  new flag
                    cl.append(pre+[-a,-b,top]); cl.append(pre+[a,b,top])
                    eq=top
    return cl,var

def solve(n,s,m,sym=True,limit=200,name='cd15'):
    cl,var=build(n,s,m,sym)
    import threading
    with Solver(name='g4',bootstrap_with=cl) as S:
        t=threading.Timer(limit,lambda:S.interrupt()); t.start()
        t0=time.time()
        r=S.solve_limited(expect_interrupt=True)
        t.cancel()
        H=None
        if r:
            mod=set(x for x in S.get_model() if x>0)
            H=[(u,v) for u,v in itertools.combinations(range(n),2) if var[u,v] in mod]
    return r,H,time.time()-t0

def free(n,s,H):
    N=[0]*n
    for u,v in H: N[u]|=1<<v; N[v]|=1<<u
    for T in itertools.combinations(range(n),s):
        mask=sum(1<<v for v in T)
        if all(bin(N[v]&mask).count('1')>=2 for v in T): return False
    return True

claimed={}
for s in (6,7,8,9):
    for line in open('/home/user/w614/res_%d.txt'%s):
        m=re.match(r'RESULT s=(\d+) n=(\d+) ex=(\d+)',line)
        claimed[int(m[1]),int(m[2])]=int(m[3])
