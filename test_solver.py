import itertools, random, time, sys
sys.path.insert(0, '.')
from main import solve_graph, solve_batch

def brute(n, edges):
    edges = {(min(u,v), max(u,v)) for u,v in edges if u!=v}
    for k in range(n+1):
        for comb in itertools.combinations(range(n), k):
            s=set(comb)
            if all(u in s or v in s for u,v in edges):
                return k
    return n

# sample
sample = """3
5 5
0 1
1 2
2 3
3 4
4 0
4 6
0 1
0 2
0 3
1 2
1 3
2 3
4 3
0 1
1 2
2 3
"""
assert solve_batch(sample.encode()) == "3\n3\n2\n", solve_batch(sample.encode())
print("sample OK")

rng = random.Random(20261214)
tests = 0
for n in range(1, 15):
    for p in (0.0,0.1,0.3,0.5,0.7,0.9,1.0):
        for _ in range(30):
            edges=[]
            for u in range(n):
                for v in range(u+1,n):
                    if rng.random()<p:
                        edges.append((u,v))
                        if rng.random()<0.2: edges.append((v,u))  # duplicate reversed
            a=solve_graph(n,edges); b=brute(n,edges)
            assert a==b,(n,p,edges,a,b)
            tests+=1
print(f"brute-force agreement OK on {tests} small graphs")

def rand_graph(n,p,rng):
    return [(u,v) for u in range(n) for v in range(u+1,n) if rng.random()<p]

def rand_regular(n,d,rng):
    while True:
        stubs=[v for v in range(n) for _ in range(d)]
        rng.shuffle(stubs)
        edges=set(); ok=True
        for i in range(0,len(stubs),2):
            u,v=stubs[i],stubs[i+1]
            if u==v: ok=False; break
            e=(min(u,v),max(u,v))
            if e in edges: ok=False; break
            edges.add(e)
        if ok: return list(edges)

def bench(name, graphs):
    t0=time.perf_counter()
    ans=[solve_graph(n,e) for n,e in graphs]
    dt=time.perf_counter()-t0
    print(f"{name}: {len(graphs)} graphs in {dt:.3f}s  answers[:8]={ans[:8]}")
    return dt

r=random.Random(7)
bench("random regular d3 n40 x38", [(40,rand_regular(40,3,r)) for _ in range(38)])
bench("random regular d4 n40 x38", [(40,rand_regular(40,4,r)) for _ in range(38)])
bench("random regular d6 n40 x38", [(40,rand_regular(40,6,r)) for _ in range(38)])
bench("G(40,0.5) x64", [(40,rand_graph(40,0.5,r)) for _ in range(64)])
bench("G(40,0.41) x64", [(40,rand_graph(40,0.41,r)) for _ in range(64)])
bench("G(40,0.95) x64", [(40,rand_graph(40,0.95,r)) for _ in range(64)])
bench("G(40,0.15) x64", [(40,rand_graph(40,0.15,r)) for _ in range(64)])
bench("G(40,0.08) x64", [(40,rand_graph(40,0.08,r)) for _ in range(64)])
# circulant C40(1,2,3)
circ=[(i,(i+d)%40) for i in range(40) for d in (1,2,3)]
bench("circulant x64", [(40,circ)]*64)
# disjoint triangles / cycles traps
tri=[(3*i,3*i+1) for i in range(13)]+[(3*i+1,3*i+2) for i in range(13)]+[(3*i+2,3*i) for i in range(13)]
bench("triangles x64", [(40,tri)]*64)
