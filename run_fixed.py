"""Independent enumeration vs one-operator strategy search."""
from itertools import product, combinations
from pathlib import Path
import json, csv
from simulator.fixed import stage, encode, decode, search
from simulator.engine import play


def sat(clauses, bits):
    return all(any(bits[abs(x)-1] == (x>0) for x in clause) for clause in clauses)


def main():
    out = Path(__file__).parent/"experiments"
    out.mkdir(exist_ok=True)
    rows, tested = [], 0
    for n in (2,3):
        if n==2:
            family = [(1,),(-1,),(2,),(-2,)] + list(product((1,-1),(2,-2)))
        else:
            family = list(product((1,-1),(2,-2),(3,-3)))
        for mask in range(1,1<<len(family)):
            clauses = [c for i,c in enumerate(family) if mask>>i & 1]
            level = stage(n,clauses)
            possible = False
            for bits in product((False,True),repeat=n):
                expected = sat(clauses,bits)
                win,_ = play(level,encode(bits,len(clauses)),1)
                assert expected == win, (n,clauses,bits)
                possible |= expected
                tested += 1
            commands = search(level)
            assert (commands is not None)==possible, (n,clauses)
            answer = None
            if commands is not None:
                won,trace = play(level,commands,1)
                answer = decode(trace,n,len(clauses))
                assert won and sat(clauses,answer)
            rows.append([n,mask,json.dumps(clauses),int(possible),json.dumps(answer),
                         json.dumps(commands)])
    with (out/"fixed.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f)
        w.writerow("variables mask formula sat decoded commands".split())
        w.writerows(rows)
    examples = []
    for clauses in ([(1,),(-2,)], [(1,),(-1,)], [(1,2),(-1,2),(1,-2)]):
        level = stage(2,clauses)
        moves = search(level)
        trace = play(level,moves,1)[1] if moves is not None else None
        examples.append(dict(clauses=clauses,commands=moves,trace=trace))
    (out/"fixed_examples.json").write_text(json.dumps(examples,indent=2),encoding="utf8")
    print(len(rows),"formulas,",sum(r[3] for r in rows),"SAT,",tested,"assignment checks")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main()
