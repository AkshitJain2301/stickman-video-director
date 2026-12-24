import math
import unittest

from stickimon_studio.action import action_pilot,state,rig_report
from stickimon_studio.motion import CLIP_NAMES, clip_pose, root_sample, timeline_pose, gait_foot
from stickimon_studio.rig import articulate,solve_ik,ARM,LEG,TORSO,NECK
from stickimon_studio.spec import validate
from stickimon_studio.render import frame


class MotionTests(unittest.TestCase):
    def test_action_manifest_valid(self):
        self.assertEqual(validate(action_pilot())["version"],2)

    def test_clips_must_cover_timeline(self):
        p=action_pilot()
        p["clips"][1]["start"]+=.01
        with self.assertRaises(ValueError): validate(p)

    def test_blend_cannot_be_abrupt_or_exceed_clip(self):
        p=action_pilot()
        for v in (0,100,float("nan")):
            p["clips"][1]["blend"]=v
            with self.assertRaises(ValueError):validate(p)

    def test_unknown_clip(self):
        p=action_pilot();p["clips"][1]["name"]="does_not_exist"
        with self.assertRaises(ValueError):validate(p)

    def test_camera_y_required(self):
        p=action_pilot();del p["camera"][0]["y"]
        with self.assertRaises(ValueError):validate(p)

    def test_library_contains_action_and_locomotion(self):
        self.assertEqual(len(CLIP_NAMES),13)
        self.assertTrue({"walk","run","punch","kick","block","dodge","recover"}<=CLIP_NAMES)

    def test_every_clip_preserves_bones(self):
        for clip in CLIP_NAMES:
            for i in range(101):
                s=articulate(i*1.2,686,clip_pose(clip,i/100,i*1.2))
                self.assertAlmostEqual(math.dist(s.hip,s.shoulder),TORSO)
                self.assertAlmostEqual(math.dist(s.shoulder,s.head),NECK)
                for chain,lengths in [(s.far_leg,LEG),(s.near_leg,LEG),(s.far_arm,ARM),(s.near_arm,ARM)]:
                    self.assertAlmostEqual(math.dist(chain.root,chain.joint),lengths[0])
                    self.assertAlmostEqual(math.dist(chain.joint,chain.tip),lengths[1])

    def test_ik_clamped_target_flag(self):
        s=solve_ik((0,0),(200,0),20,20,-1)
        self.assertTrue(s.clamped)
        self.assertAlmostEqual(math.dist(s.root,s.joint),20)
        self.assertAlmostEqual(math.dist(s.joint,s.tip),20)

    def test_stance_foot_world_x_locked(self):
        for stride,stance,height in [(80,.55,20),(62,.64,11)]:
            positions=[]
            for j in range(20):
                x=3+j*(stride*stance-4)/20
                a,b=gait_foot(x,stride,stance,height)
                positions.append(x+a)
                self.assertEqual(b,-4)
            self.assertLess(max(positions)-min(positions),1e-10)

    def test_gait_cycle_continuity(self):
        stride=80;stance=.55
        for knot in [stride*stance,stride]:
            l=gait_foot(knot-1e-5,stride,stance,20)
            r=gait_foot(knot+1e-5,stride,stance,20)
            self.assertLess(math.dist(l,r),.001)

    def test_root_curve_continuous_and_no_overshoot(self):
        p=action_pilot(); keys=p["motion"]
        for a,b in zip(keys,keys[1:]):
            for i in range(21):
                r=root_sample(keys,a["t"]+(b["t"]-a["t"])*i/20)
                for channel in ("x","lift"):
                    self.assertGreaterEqual(r[channel],min(a[channel],b[channel])-1e-8)
                    self.assertLessEqual(r[channel],max(a[channel],b[channel])+1e-8)
        for k in keys[1:-1]:
            l=root_sample(keys,k["t"]-1e-5);r=root_sample(keys,k["t"]+1e-5)
            self.assertLess(math.dist((l["x"],l["lift"]),(r["x"],r["lift"])),.02)

    def test_blends_are_continuous_across_clip_boundaries(self):
        p=action_pilot()
        for c in p["clips"][1:]:
            t=c["start"]
            _,a=state(p,t-1e-5);_,b=state(p,t+1e-5)
            for x,y in [(a.head,b.head),(a.near_leg.tip,b.near_leg.tip),(a.far_arm.tip,b.far_arm.tip)]:
                self.assertLess(math.dist(x,y),.05)

    def test_full_60fps_rig_report(self):
        r=rig_report(action_pilot(),60)
        self.assertTrue(r["pass"])
        self.assertEqual(r["frames_sampled"],480)
        self.assertEqual(r["clamped_limb_targets"],0)

    def test_gap_violation_detected(self):
        p=action_pilot()
        for k in p["motion"]:k["lift"]=0
        self.assertFalse(rig_report(p,30)["pass"])

    def test_action_frames_are_animated(self):
        p=action_pilot()
        self.assertNotEqual(frame(p,2,(270,480)).tobytes(),frame(p,3,(270,480)).tobytes())
        self.assertEqual(frame(p,5,(270,480)).size,(270,480))


if __name__=="__main__":
    unittest.main()
