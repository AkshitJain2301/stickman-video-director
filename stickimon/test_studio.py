import json
import unittest
from studio import Film, ROOT, hand, joint, swing, flood, hypot, FPS, DURATION

class Tests(unittest.TestCase):
    def setUp(self):
        self.spec=json.loads((ROOT/'swing.json').read_text())

    def test_rope(self):
        for i in range(990):
            x,y=swing(i/FPS)
            self.assertAlmostEqual(hypot(x,y-110),350)
            self.assertGreater(flood(i/FPS),y+104)

    def test_catch(self):
        self.assertEqual(hand(16.5),swing(16.5))
        self.assertEqual(hand(18.5),(376,336))

    def test_ik(self):
        x,y=joint((0,0),(8,0),5,1)
        self.assertEqual((x,y),(4,3))

    def test_cues(self):
        self.spec['captions'][1][0]=1
        with self.assertRaises(ValueError):
            Film(self.spec)

    def test_repeatable(self):
        film=Film(self.spec,180)
        for t in (1,12,17,19,22,25):
            frame=film.frame(t)
            self.assertEqual(frame.size,(180,320))
            self.assertEqual(frame.tobytes(),film.frame(t).tobytes())

    def test_seed(self):
        a=Film(self.spec,180).frame(1)
        self.spec['seed']+=1
        self.assertNotEqual(a.tobytes(),Film(self.spec,180).frame(1).tobytes())

    def test_backswing_framing(self):
        film=Film(self.spec,180)
        for i in range(140,166):
            frame=film.frame(i/10)
            mask=frame.convert('RGB')
            points=[x for y in range(80,270) for x in range(180)
                    if mask.getpixel((x,y))==(255,189,50)]
            self.assertTrue(points, i)
            self.assertGreater(min(points),5)
            self.assertLess(max(points),175)
