import time, re, networkx as nx
exec(open('/home/user/w614/review/sat.py').read())
cnt={}
for s in (6,7,8,9):
    for line in open('/home/user/w614/res_%d.txt'%s):
        m=re.match(r'RESULT s=(\d+) n=(\d+) ex=(\d+) f=\d+ extremal=(\d+)',line)
        cnt[int(m[1]),int(m[2])]=int(m[4])
start=time.time()
for n in range(6,13):
    for s in (6,7,8,9):
        if (s,n) not in claimed or time.time()-start>240: continue
        cl,var=build(n,s,claimed[s,n],True)
        ev=[var[u,v] for u,v in itertools.combinations(range(n),2)]
        buckets={}; total=0; sols=0; t0=time.time(); complete=True
        with Solver(name='g4',bootstrap_with=cl) as S:
            while S.solve():
                mod=set(x for x in S.get_model() if x>0)
                E=[(u,v) for u,v in itertools.combinations(range(n),2) if var[u,v] in mod]
                S.add_clause([-var[u,v] for u,v in E]); sols+=1
                G=nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E)
                tri=nx.triangles(G)
                key=tuple(sorted((G.degree(v),tri[v],tuple(sorted(G.degree(w) for w in G[v]))) for v in G))
                L=buckets.setdefault(key,[])
                if not any(nx.is_isomorphic(G,h) for h in L): L.append(G); total+=1
                if time.time()-t0>60: complete=False; break
        print('s=%d n=%2d classes found=%d claimed=%d %s (labelled solutions %d, %.1fs)'%(s,n,total,cnt[s,n],
              'MATCH' if complete and total==cnt[s,n] else ('INCOMPLETE' if not complete else 'MISMATCH'),sols,time.time()-t0),flush=True)
