import copy
import tempfile
import unittest
from pathlib import Path

from stickimon_studio.spec import pilot, validate, sample, PROFILES
from stickimon_studio.render import frame
from stickimon_studio.__main__ import main


class StudioTests(unittest.TestCase):
    def test_pilot_valid(self):
        self.assertEqual(validate(pilot())["duration"],6)

    def test_bad_duration(self):
        p=pilot();p["duration"]=6.01
        with self.assertRaises(ValueError):validate(p)

    def test_non_finite(self):
        p=pilot();p["motion"][1]["x"]=float("nan")
        with self.assertRaises(ValueError):validate(p)

    def test_incomplete_timeline(self):
        p=pilot();p["camera"].pop()
        with self.assertRaises(ValueError):validate(p)

    def test_bad_pose(self):
        p=pilot();p["motion"][0]["pose"]="unimplemented"
        with self.assertRaises(ValueError):validate(p)

    def test_unsafe_id(self):
        p=pilot();p["id"]="../escape"
        with self.assertRaises(ValueError):validate(p)

    def test_motion_sampling(self):
        p=pilot()
        self.assertAlmostEqual(sample(p["motion"],2.4)["lift"],98)
        self.assertAlmostEqual(sample(p["motion"],2.25)["x"],292)
        self.assertEqual(sample(p["motion"],3.0)["pose"],"land")

    def test_portrait_profiles(self):
        self.assertEqual(PROFILES["preview"],(540,960,30))
        self.assertEqual(PROFILES["test60"],(1080,1920,60))

    def test_distinct_frames(self):
        p=pilot()
        a=frame(p,1.8,(270,480));b=frame(p,2.4,(270,480))
        self.assertEqual(a.size,(270,480))
        self.assertNotEqual(a.tobytes(),b.tobytes())

    def test_init_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"episode.json"
            self.assertEqual(main(["init-pilot",str(path)]),0)
            old=path.read_bytes()
            self.assertEqual(main(["init-pilot",str(path)]),1)
            self.assertEqual(path.read_bytes(),old)


if __name__=="__main__":
    unittest.main()
