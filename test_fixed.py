import unittest
from itertools import product
from simulator.fixed import padded, padded_commands, stage, search, encode, decode
from simulator.engine import play
from run_fixed import sat


class FixedRoster(unittest.TestCase):
    def test_constant_six(self):
        for formula in ([(1,), (-2,)], [(1,),(-1,)], [(1,2),(-1,2),(1,-2)]):
            level = padded(2,formula,6)
            for bits in product((True,False), repeat=2):
                moves = padded_commands(bits,len(formula),6)
                win, _ = play(level,moves,6)
                self.assertEqual(win,sat(formula,bits))
                if win:
                    for t in range(4,24,4):
                        reduced = moves.copy()
                        del reduced[t]
                        self.assertFalse(play(level,reduced,5)[0])

    def test_switch(self):
        clauses = [(1,),(-2,),(3,)]
        level = stage(3,clauses)
        win, trace = play(level,search(level),1)
        self.assertTrue(win)
        self.assertEqual(decode(trace,3,3),(True,False,True))

    def test_empty_clause(self):
        self.assertIsNone(search(stage(1,[()])))
        self.assertIsNone(search(stage(1,[(1,),(-1,)])))

    def test_guard(self):
        level = stage(1,[(1,)])
        self.assertFalse(play(level,{1:(1,0),4:(1,None)})[0])
        self.assertTrue(play(level,encode([True],1))[0])
