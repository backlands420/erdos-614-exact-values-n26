import re, itertools, math, sys, hashlib
pat = re.compile(r'^RESULT s=(\d+) n=(\d+) ex=(\d+) f=(\d+) extremal=(\d+) edges:((?: \d+-\d+)*)\s*$')
data = {}
for s in (6,7,8,9):
    raw = open('/home/user/w614/res_%d.txt'%s,'rb').read()
    lines = raw.decode().splitlines()
    print('file s=%d lines=%d sha=%s'%(s,len(lines),hashlib.sha256(raw).hexdigest()[:12]))
    seen = {}
    for ln,line in enumerate(lines,1):
        m = pat.match(line)
        if not m: print('  UNPARSED line',ln,repr(line[:100])); continue
        S,n,ex,f,cnt = map(int,m.groups()[:5])
        E = [tuple(map(int,t.split('-'))) for t in m.group(6).split()]
        errs=[]
        if S!=s: errs.append('s mismatch')
        if any(not(0<=u<n and 0<=v<n and u!=v) for u,v in E): errs.append('bad vertex')
        H = {frozenset(e) for e in E}
        if len(H)!=len(E): errs.append('dup edge')
        G = [set() for _ in range(n)]
        for u,v in itertools.combinations(range(n),2):
            if frozenset((u,v)) not in H: G[u].add(v); G[v].add(u)
        eG = sum(map(len,G))//2
        k = S-2
        Gm=[sum(1<<w for w in G[v]) for v in range(n)]
        bad = 0; nsub=0
        for T in itertools.combinations(range(n),k+2):
            nsub+=1
            mask=0
            for v in T: mask|=1<<v
            for v in T:
                if bin(Gm[v]&mask).count('1')>=k: break
            else: bad+=1
        if bad: errs.append('%d bad subsets'%bad)
        if eG!=f: errs.append('|G|=%d != f=%d'%(eG,f))
        if len(H)!=ex: errs.append('|H|=%d != ex=%d'%(len(H),ex))
        if ex+f!=math.comb(n,2): errs.append('ex+f != C(n,2)')
        dup = n in seen
        if dup: print('  duplicate n=%d (line %d): %s'%(n,ln,'identical' if seen[n]==line else 'DIFFERENT'))
        seen[n]=line
        data[(s,n)]=(ex,f,cnt)
        print('  n=%2d k=%d subsets=%7d ex=%d f=%d cnt=%d %s'%(n,k,nsub,ex,f,cnt,'OK' if not errs else 'FAIL '+'; '.join(errs)))
    ns=sorted(seen); print('  n range %d..%d, missing: %s'%(ns[0],ns[-1],[x for x in range(ns[0],ns[-1]+1) if x not in seen]))
print()
# monotonicity and published values
for s in (6,7,8,9):
    k=s-2
    prev = math.comb(s-1,2); pn=s-1
    for n in sorted(n for (a,n) in data if a==s):
        ex,f,c = data[(s,n)]
        assert n==pn+1
        lo=prev+1; hi=prev*n//(n-2)
        if not lo<=ex<=hi: print('MONOTONICITY FAIL s=%d n=%d ex=%d not in [%d,%d]'%(s,n,ex,lo,hi))
        if n==k+2: print('k=%d f(k+2)=%d expect %d %s'%(k,f,k,f==k))
        if n==k+3 and k>=3: print('k=%d f(k+3)=%d expect %d %s'%(k,f,2*k+1,f==2*k+1))
        if k+2<=n<=2*k:
            v=(n-k-1)*(n+k-2)/2
            print('k=%d n=%d f=%d formula=%s %s'%(k,n,f,v,f==v))
        prev,pn=ex,n
    print('s=%d monotonicity checked up to n=%d; increments:'%(s,pn), [data[(s,n)][0]-(data[(s,n-1)][0] if n>s else math.comb(s-1,2)) for n in range(s,pn+1)])
