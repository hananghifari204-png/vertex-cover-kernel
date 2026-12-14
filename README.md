![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)
![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/hananghifari204-png/vertex-cover-kernel/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/hananghifari204-png/vertex-cover-kernel/reward.svg)
[make.fun bounty](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover — Fast Exact Graph Kernel

Bounty: https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd

Exact minimum vertex-cover size for batches of up to 64 graphs of up to
40 vertices. Python 3.13, standard library only, no network.

## Run

Grading mode: reads `/input/<id>.in`, writes `/output/<id>.out`
(one integer per graph, input order). If `/input` does not exist,
reads stdin and writes stdout (sample check).

## Method

Per connected component:

- Bipartite components: Koenig's theorem via maximum matching.
- Other components: minimum vertex cover = n - alpha, where alpha is
  the maximum independent set size, computed as a maximum clique
  (Tomita MCS with greedy colour bound) on the complement graph.

All adjacency is held in Python int bitmasks.

## Verification (local, Python 3.12)

- Official sample: output 3 / 3 / 2.
- Brute-force agreement on 2,940 small graphs (n=1..14, densities
  0..1, including duplicate/reversed edges).
- Simulated hidden families, whole batch: random regular d=3/4/6
  (38x n=40) 0.10-0.18s; G(40,p) p=0.08..0.95 (64 graphs)
  0.05-0.09s; circulant 64x 0.02s. Cap is 1.9s per test file.

Run tests with `python3 test_solver.py`.
