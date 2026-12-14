"""W1 replay checks for S/R. Commands use zero-based tower IDs."""
from check_cover import route


def replay(n, edges, commands, pool, cash=None, rounds=1):
    d = 4*n+5
    paths = [list(route(n, edge)) for edge in edges] * rounds
    end = n + d*len(paths)
    assert all(1 <= t <= end for t in commands)
    on, count, hits = {}, {}, []
    alive = False
    for t in range(1, end+1):
        if t in commands:
            unit, tile = commands[t]
            assert 1 <= unit <= pool
            if tile is None:
                _, paid = on.pop(unit)
                if cash is not None:
                    cash += paid//2
            else:
                assert unit not in on and 0 <= tile < n
                assert all(i != tile for i, _ in on.values())
                times = count.get(unit, 0)
                paid = 0
                if cash is None:
                    assert times == 0
                else:
                    paid = min(4+2*times, 8)
                    assert cash >= paid
                    cash -= paid
                on[unit] = tile, paid
                count[unit] = times+1
        if t <= n:
            continue
        wave, step = divmod(t-n-1, d)
        if step == 0:
            alive = True
        if alive:
            x, y = paths[wave][step]
            for uid in sorted(on):
                if abs(x-(4*on[uid][0]+2))+y == 1:
                    hits.append(t)
                    alive = False
                    break
        if alive and step == d-1:
            return hits, t
    return hits, None


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    triangle = [(0,1), (0,2), (1,2)]
    assert replay(3, triangle, {1:(1,0)}, 1) == ([7,24], 54)
    assert replay(3, triangle, {1:(1,0), 2:(2,1)}, 2) == ([7,24,45], None)
    edges = [(0,1), (2,3)]
    swap = {1:(1,0), 9:(1,None), 10:(1,2)}
    assert replay(4, edges, swap, 1, 8) == ([8,37], None)
    assert replay(4, edges, swap, 1, 16, 9) == ([8,37], 67)
    hits, leak = replay(4, edges, {1:(1,0), 2:(2,2)}, 2, 16, 9)
    assert len(hits) == 18 and leak is None
    print("5 replay checks passed")
