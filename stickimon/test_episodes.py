from tempfile import TemporaryDirectory
from pathlib import Path
import json
import unittest
from episodes import distance,make_film,plan
from produce import board,signature,generate,KINDS

class Episodes(unittest.TestCase):
    def test_all_plans(self):
        for kind in KINDS:
            for seed in (0,1):
                s=plan(kind,seed)
                self.assertEqual(s,plan(kind,seed))
                film=make_film(s,180)
                for t in (0,3,7.5,11,15,17.4,19.2,21,25.98):
                    frame=film.frame(t)
                    self.assertEqual(frame.size,(180,320))
                    self.assertEqual(frame.tobytes(),film.frame(t).tobytes())

    def test_race(self):
        winners=set()
        for seed in range(100):
            s=plan('race',seed)
            winners.add(s['finishes'].index(min(s['finishes'])))
            make_film(s,90)
            for splits,finish in zip(s['splits'],s['finishes']):
                self.assertLess(finish,22)
                self.assertAlmostEqual(distance(splits,finish),4)
                values=[distance(splits,i/10) for i in range(261)]
                self.assertTrue(all(b>=a-1e-10 for a,b in zip(values,values[1:])))
        self.assertEqual(len(winners),4)

    def test_history(self):
        with TemporaryDirectory() as folder:
            where=Path(folder)
            batch=generate(where,10,10,KINDS)
            self.assertEqual(len(set(map(signature,batch))),10)
            for i,s in enumerate(batch):
                (where/f'ep-{i}.json').write_text(json.dumps(s))
            next_batch=generate(where,4,10,KINDS)
            self.assertFalse(set(map(signature,next_batch))&set(map(signature,batch)))
            board(batch[0],where/'sheet.jpg')
            self.assertTrue((where/'sheet.jpg').stat().st_size>5000)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            make_film({'kind':'none'},180)
