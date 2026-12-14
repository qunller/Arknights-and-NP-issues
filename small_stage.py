"""Two-lane stage. Same units and paths, only second spawn changes."""
import json
from pathlib import Path
from simulator.engine import Enemy, Level, Unit, play


def stage(second):
    towers = ((2,0), (2,6))
    paths = [tuple((x, row+y) for x,y in
                   [(0,3),(1,3),(1,2),(2,2),(3,2),(3,3),(4,3)])
             for row in (0,6)]
    enemies = (Enemy(5, paths[0]), Enemy(second, paths[1]))
    return Level(towers, (Unit(wait=5, radius=2, windup=1, interval=3),)*2,
                 enemies, 25, 10, 99, 1)


def run():
    two = {1:(1,0), 2:(2,1)}
    one = {1:(1,0), 10:(1,None), 15:(1,1)}
    data = []
    for second in range(5,20):
        level = stage(second)
        locks = [[e.born+i for i,(x,y) in enumerate(e.path)
                  if abs(x-a)+abs(y-b) <= 2]
                 for e in level.enemies for a,b in level.towers]
        assert locks == [[8], [], [], [second+3]]
        assert play(level, two, 2)[0]
        # First hit at 9, retreat no earlier than 10, redeploy no earlier than 15.
        possible = second+3 >= 15
        won, trace = play(level, one, 1)
        assert won == possible
        data.append(dict(second=second, minimum=1 if possible else 2,
                         lock_frames=[8,second+3]))
    folder = Path(__file__).parent/"experiments"
    folder.mkdir(exist_ok=True)
    examples = {}
    for second, cmds in [(5,two),(12,one)]:
        win, trace = play(stage(second), cmds)
        examples[second] = dict(win=win, actions=cmds, trace=trace)
    (folder/"small_stage.json").write_text(json.dumps(dict(sweep=data, examples=examples),
                                                       indent=2), encoding="utf8")
    print("15 spawn times checked. First one-person win at second spawn = 12.")


if __name__ == "__main__":
    run()
