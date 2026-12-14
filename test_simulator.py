import unittest
from itertools import product
from simulator.engine import Level, Unit, Enemy, play
from simulator.generator import generate
from simulator.solver import solve, minimum


class Simulation(unittest.TestCase):
    def test_exhaustive(self):
        # All labelled action sequences up to early success, independent of DP.
        for unit, cash, regen in [(Unit(), 4, 0), (Unit(), 7, 1),
                                  (Unit(), 8, 0), (Unit((0,0,0), False), 0, 0)]:
            for targets in product(range(2), repeat=2):
                enemies = tuple(Enemy(t, ((x*4, 1),)) for t, x in zip((1, 3), targets))
                level = Level(((0,0), (4,0)), (unit, unit), enemies, 3, cash, cash, regen)
                for k in range(3):
                    moves = [None] + list(product(range(1,k+1), (None, 0, 1)))
                    possible = False
                    for script in product(moves, repeat=3):
                        try:
                            if play(level, dict(enumerate(script, 1)), k)[0]:
                                possible = True
                                break
                        except ValueError:
                            pass
                    result = solve(level, k)
                    self.assertEqual(result is not None, possible)
                    if possible:
                        self.assertTrue(play(level, result, k)[0])

    def test_cooldown_and_budget(self):
        level = Level(((0,0),), (Unit(wait=2),), (), 4, 8, 8)
        for t in (3,4):
            moves = {1:(1,0), 2:(1,None), t:(1,0)}
            if t == 3:
                with self.assertRaises(ValueError):
                    play(level, moves)
            else:
                won, frames = play(level, moves, 1)
                self.assertTrue(won)
                self.assertEqual(frames[-1]["cash"], 0)

    def test_combat(self):
        path = ((0,1), (1,1), (0,1))
        level = Level(((0,0),), (Unit(interval=2, radius=2, damage=2),),
                      (Enemy(1, path, 3),), 3, 4, 4)
        win, frames = play(level, {1:(1,0)})
        self.assertTrue(win)
        self.assertEqual([len(f["hits"]) for f in frames], [1,0,1])
        self.assertFalse(play(level, {})[0])

    def test_priority(self):
        enemies = (Enemy(2, ((1,1),)),)*2
        level = Level(((0,1), (2,1)), (Unit(),)*2, enemies, 2, 8, 8)
        win, trace = play(level, {1:(2,0), 2:(1,1)})
        self.assertTrue(win)
        self.assertEqual(trace[-1]["hits"], [(1,1,0),(2,2,0)])
        with self.assertRaises(ValueError):
            solve(level, 2)

    def test_disjoint(self):
        for mode, expected in [("S",2), ("R",2), ("R1",1), ("F",1)]:
            level = generate(4, [(0,1),(2,3)], mode)
            k, moves = minimum(level)
            self.assertEqual(k, expected)
            self.assertTrue(play(level, moves, k)[0])


if __name__ == "__main__":
    unittest.main()
