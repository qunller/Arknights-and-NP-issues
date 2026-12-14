"""Check the three-row reduction on all labelled simple graphs up to n=5."""
from itertools import combinations


def route(n, edge):
    y = 2
    for x in range(4*n+1):
        if any(x == 4*i+1 for i in edge):
            yield x, 2
            y = 1
        yield x, y
        if any(x == 4*i+3 for i in edge):
            y = 2
            yield x, y


def survives(paths, towers):
    for path in paths:
        for x, y in path:
            if any(abs(x-tx)+y == 1 for tx in towers):
                break
        else:
            return False
    return True


def check():
    graphs = pairs = 0
    for n in range(1, 6):
        edges = list(combinations(range(n), 2))
        paths = {e: list(route(n, e)) for e in edges}
        for p in paths.values():
            assert len(p) == 4*n+5 and len(set(p)) == len(p)
            assert p[0] == (0, 2) and p[-1] == (4*n, 2)
            assert all(abs(x-a)+abs(y-b)==1 for (x,y),(a,b) in zip(p,p[1:]))
        for mask in range(1 << len(edges)):
            graph = [e for j,e in enumerate(edges) if mask >> j & 1]
            waves = [paths[e] for e in graph]
            graphs += 1
            for s in range(1 << n):
                selected = {i for i in range(n) if s >> i & 1}
                cover = all(u in selected or v in selected for u,v in graph)
                win = survives(waves, [4*i+2 for i in selected])
                assert win == cover, (n,graph,selected)
                pairs += 1
    print(graphs, "graphs,", pairs, "graph-placement pairs OK")


if __name__ == "__main__":
    check()
