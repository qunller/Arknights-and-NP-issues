"""Reproduce W3 geometry, cover extraction and replay checks."""
import json
from itertools import combinations
from pathlib import Path
from simulator.engine import play
from simulator.parallel import construct, deploy_cover, extract


def covers(n, edges):
    for k in range(n+1):
        for subset in combinations(range(n), k):
            if all(i in subset or j in subset for i, j in edges):
                yield subset


def geometry():
    total = 0
    for n in range(2, 5):
        edges = tuple(combinations(range(n), 2))
        for radius in (1, 2, 3):
            level, lanes, _ = construct(n, edges, radius=radius)
            for idx, e in enumerate(level.enemies):
                lane, j = divmod(idx, len(edges))
                touches = [(site, t) for t, (x,y) in enumerate(e.path)
                           for site, (a,b) in enumerate(level.towers)
                           if abs(x-a)+abs(y-b) <= radius]
                i, h = edges[j]
                assert touches == [(lane*n+i, 4*i+3), (lane*n+h, 4*h+5)]
                assert all(abs(x-a)+abs(y-b) == 1 for (x,y),(a,b)
                           in zip(e.path, e.path[1:]))
                assert touches[-1][1] + 3 < len(e.path)
                total += 1
    return total


def scenario(name, n, edges, **opts):
    level, lanes, prep = construct(n, edges, **opts)
    chosen = next(covers(n, edges))
    k = len(chosen)*lanes
    commands = deploy_cover(n, lanes, chosen)
    won, trace = play(level, commands, k)
    assert won and sum(len(f["hits"]) for f in trace) == len(level.enemies)
    assert extract(n, edges, lanes, prep, trace) == list(chosen)
    if k:
        reduced = commands.copy()
        del reduced[max(reduced)]
        assert not play(level, reduced, k-1)[0]
    return dict(name=name, n=n, edges=edges, parameters=vars(level.units[0]),
                lanes=lanes, prep=prep, end=level.end, enemies=len(level.enemies),
                budget=k, cover=chosen, win=won,
                first_lane_commands={t: a for t,a in commands.items() if a[1]<n},
                lane0_events=[dict(frame=f["frame"], cash=f["cash"], hits=hits)
                              for f in trace if (hits := [h for h in f["hits"]
                                                         if h[1] <= len(edges)])])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    count = geometry()
    cases = [scenario("empty", 1, []),
             scenario("edge", 2, [(0,1)]),
             scenario("triangle", 3, [(0,1),(0,2),(1,2)]),
             scenario("disjoint", 4, [(0,1),(2,3)]),
             scenario("late", 3, [(0,2),(1,2)], radius=3, windup=3, interval=5)]
    for param in (dict(wait=1), dict(wait=70), dict(radius=1),
                  dict(radius=3), dict(windup=0), dict(interval=6)):
        cases.append(scenario("variant", 3, [(0,1),(0,2),(1,2)], **param))
    result = dict(paths_checked=count, cases=cases)
    dest = Path(__file__).parent/"experiments"/"parallel.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(count, "geometry checks,", len(cases), "successful replays")
    for case in cases[:5]:
        print(case["name"], case["lanes"], case["budget"], case["end"])
