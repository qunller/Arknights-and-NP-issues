"""Reproduce all W2 comparisons. Run from project root with Python 3.10+."""
from itertools import combinations
from pathlib import Path
import csv
import json
from simulator.engine import play
from simulator.generator import generate
from simulator.solver import solve, minimum

OUT = Path(__file__).parent / "experiments"


def cover(n, edges):
    for k in range(n+1):
        for chosen in combinations(range(n), k):
            if all(i in chosen or j in chosen for i, j in edges):
                return k


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for n in range(1, 5):
        pairs = tuple(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = [e for i, e in enumerate(pairs) if mask >> i & 1]
            tau = cover(n, edges)
            for mode in ("S", "R", "R1", "F"):
                level = generate(n, edges, mode)
                cmds = None
                for k in range(n+1):
                    # A witness for one identity also works with larger budgets.
                    if mode != "F" or cmds is None:
                        cmds = solve(level, k)
                    won = cmds is not None
                    if won and not play(level, cmds, k)[0]:
                        raise RuntimeError((mode, n, edges, k, cmds))
                    rows.append([n, mask, json.dumps(edges), mode, tau, k,
                                 int(won), int(won != (k >= tau)), json.dumps(cmds)])
        print("finished n =", n, flush=True)
    with (OUT/"results.csv").open("w", encoding="utf8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow("n mask edges mode tau k win differs commands".split())
        writer.writerows(rows)
    for mode in ("S", "R", "R1", "F"):
        subset = [row for row in rows if row[3] == mode]
        print(mode, len(subset), "checks,", sum(r[6] for r in subset),
              "wins,", sum(r[7] for r in subset), "differences")
        if mode in ("S", "R") and any(r[7] for r in subset):
            raise RuntimeError("unexpected discrepancy")
        edges = [(0,1),(2,3)]
        level = generate(4, edges, mode)
        k, cmds = minimum(level)
        won, trace = play(level, cmds, k)
        report = dict(n=4, edges=edges, mode=mode, minimum=k, commands=cmds,
                      won=won, frames=trace)
        (OUT/(mode+".json")).write_text(json.dumps(report, indent=2), encoding="utf8")
        print(mode, k, cmds)


if __name__ == "__main__":
    main()

