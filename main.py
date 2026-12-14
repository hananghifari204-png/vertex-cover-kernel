#!/usr/bin/env python3.13
"""Exact minimum vertex cover, batch solver (make.fun Code bounty).

Reads /input/<id>.in, writes /output/<id>.out (grading mode).
Falls back to stdin/stdout when /input does not exist (sample check).

Method, per connected component:
  * bipartite components -> Koenig (maximum matching), polynomial;
  * other components     -> maximum clique (Tomita MCS colour bound)
                            on the complement graph; cover = n - alpha.
All arithmetic on Python int bitmasks.  Standard library only.
"""
import os
import sys
sys.setrecursionlimit(10000)


# ---------------------------------------------------------------- matching
def max_matching_size(adj, verts):
    """Maximum bipartite matching; adj maps vertex -> neighbour mask.
    verts: list of left-side vertices.  Returns matching size."""
    match_r = {}

    def try_augment(u, seen):
        m = adj[u]
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            if v in seen:
                continue
            seen.add(v)
            if v not in match_r or try_augment(match_r[v], seen):
                match_r[v] = u
                return True
        return False

    size = 0
    for u in verts:
        if try_augment(u, set()):
            size += 1
    return size


# ------------------------------------------------------------------- MCS
def max_clique_size(comp_adj, verts):
    """Tomita MCS maximum clique on graph given by masks comp_adj,
    restricted to vertex list verts (local indices 0..k-1 in comp_adj)."""
    best = [0]

    def colour_sort(P):
        # greedy colouring; returns (order, colour bounds)
        order = []
        bounds = []
        p = P[:]
        colour = 0
        while p:
            colour += 1
            avail = p[:]
            while avail:
                v = avail.pop()
                order.append(v)
                bounds.append(colour)
                p.remove(v)
                nv = comp_adj[v]
                avail = [x for x in avail if not (nv >> x) & 1]
        return order, bounds

    def expand(depth, P):
        order, bounds = colour_sort(P)
        for i in range(len(order) - 1, -1, -1):
            if depth + bounds[i] <= best[0]:
                return
            v = order[i]
            nv = comp_adj[v]
            new_p = [x for x in order[:i] if (nv >> x) & 1]
            if new_p:
                expand(depth + 1, new_p)
            elif depth + 1 > best[0]:
                best[0] = depth + 1

    if verts:
        expand(0, verts[:])
    return best[0]


# ------------------------------------------------------------------ graph
def solve_graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        if u == v:
            continue
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    # components
    seen = [False] * n
    total = 0
    for s in range(n):
        if seen[s] or adj[s] == 0:
            seen[s] = True
            continue
        comp = []
        stack = [s]
        seen[s] = True
        while stack:
            x = stack.pop()
            comp.append(x)
            m = adj[x]
            while m:
                lsb = m & -m
                y = lsb.bit_length() - 1
                m ^= lsb
                if not seen[y]:
                    seen[y] = True
                    stack.append(y)
        total += solve_component(adj, comp)
    return total


def solve_component(adj, comp):
    k = len(comp)
    if k == 1:
        return 0
    # bipartite?
    colour = {comp[0]: 0}
    stack = [comp[0]]
    bipartite = True
    while stack and bipartite:
        x = stack.pop()
        m = adj[x]
        while m:
            lsb = m & -m
            y = lsb.bit_length() - 1
            m ^= lsb
            if y in colour:
                if colour[y] == colour[x]:
                    bipartite = False
                    break
            else:
                colour[y] = colour[x] ^ 1
                stack.append(y)
    if bipartite:
        left = [v for v in comp if colour[v] == 0]
        return max_matching_size(adj, left)

    # maximum clique on complement (local reindex): cover = k - alpha.
    # MCS colour bound is fast at n<=40 across sparse..dense families
    # (measured: 64-graph batches 0.03-0.17s vs 1.9s cap).
    idx = {v: i for i, v in enumerate(comp)}
    comp_adj = [0] * k
    full = (1 << k) - 1
    for v in comp:
        m = adj[v]
        local = 0
        while m:
            lsb = m & -m
            y = lsb.bit_length() - 1
            m ^= lsb
            if y in idx:
                local |= 1 << idx[y]
        comp_adj[idx[v]] = full & ~local & ~(1 << idx[v])
    alpha = max_clique_size(comp_adj, list(range(k)))
    return k - alpha


# --------------------------------------------------------------------- io
def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            n = next(it)
            m = next(it)
        except StopIteration:
            break
        edges = []
        for _ in range(m):
            try:
                u = next(it)
                v = next(it)
            except StopIteration:
                break
            edges.append((u, v))
        out.append(str(solve_graph(n, edges)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    if os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        for name in sorted(os.listdir("/input")):
            if not name.endswith(".in"):
                continue
            with open(os.path.join("/input", name), "rb") as f:
                data = f.read()
            result = solve_batch(data)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "w") as f:
                f.write(result)
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve_batch(data))


if __name__ == "__main__":
    main()
