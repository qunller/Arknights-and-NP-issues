import unittest
from simulator.engine import Enemy, Level, Unit, play
from simulator.parallel import construct, deploy_cover, extract


class Windup(unittest.TestCase):
    def test_moving_target(self):
        e = Enemy(1, ((0,1),(0,2)))
        level = Level(((0,0),), (Unit(interval=2, windup=1),), (e,), 2, 4, 4)
        won, frames = play(level, {1:(1,0)})
        self.assertTrue(won)
        self.assertEqual(frames[0]["locks"], [(1,1)])
        self.assertEqual(frames[1]["hits"], [(1,1,0)])
        self.assertFalse(play(level, {1:(1,0), 2:(1,None)})[0])

    def test_too_late(self):
        e = Enemy(1, ((0,1),))
        level = Level(((0,0),), (Unit(interval=2, windup=1),), (e,), 1, 4, 4)
        self.assertFalse(play(level, {1:(1,0)})[0])

    def test_last_frame(self):
        graph = [(0,1)]
        level, lanes, prep = construct(2, graph, wait=1, windup=3, interval=4)
        commands = deploy_cover(2, lanes, (1,))
        won, frames = play(level, commands, lanes)
        self.assertTrue(won)
        self.assertEqual(len(frames[-1]["hits"]), lanes)
        self.assertEqual(extract(2, graph, lanes, prep, frames), [1])

    def test_swap_during_window(self):
        graph = [(0,1)]
        level, lanes, prep = construct(2, graph, wait=1)
        commands = deploy_cover(2, lanes, (0,))
        commands[prep+1] = (1, None)
        commands[prep+2] = (1, 1)
        won, frames = play(level, commands, lanes)
        self.assertTrue(won)
        self.assertEqual(extract(2, graph, lanes, prep, frames), [0])
