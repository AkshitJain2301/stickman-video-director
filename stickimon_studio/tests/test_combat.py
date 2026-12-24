import math
import unittest

from stickimon_studio.combat import combat_pilot,actor_state,event_report,combat_report,camera_state,debris,GROUND
from stickimon_studio.physics import slide,bounce,fragments,point_segment_distance
from stickimon_studio.spec import validate
from stickimon_studio.render import frame


class CombatTests(unittest.TestCase):
    def test_v3_manifest(self):
        self.assertEqual(validate(combat_pilot())["version"],3)

    def test_contact_all_events(self):
        r=event_report(combat_pilot())
        self.assertEqual([e["kind"] for e in r],["block","miss","hit","break"])
        self.assertTrue(all(e["pass"] for e in r))

    def test_reject_missed_hit(self):
        p=combat_pilot();p["events"][2]["reach"]=1
        with self.assertRaises(ValueError):validate(p)

    def test_reject_wrong_kind(self):
        p=combat_pilot();p["events"][1]["kind"]="hit";p["events"][1].update(vx=0,vy=0,deceleration=100)
        with self.assertRaises(ValueError):validate(p)

    def test_reject_duplicate_actor(self):
        p=combat_pilot();p["actors"][1]["id"]="hero"
        with self.assertRaises(ValueError):validate(p)

    def test_reject_shot_gap(self):
        p=combat_pilot();p["shots"][1]["start"]+=.01
        with self.assertRaises(ValueError):validate(p)

    def test_reject_clips_gap(self):
        p=combat_pilot();p["actors"][1]["clips"][1]["start"]+=.01
        with self.assertRaises(ValueError):validate(p)

    def test_impact_knockback_monotone_stop(self):
        self.assertEqual(slide(0,270,450),(0.,270))
        self.assertAlmostEqual(slide(.6,270,450)[0],81)
        self.assertEqual(slide(7,270,450)[1],0)
        self.assertAlmostEqual(slide(7,-270,450)[0],-81)

    def test_gravity_bounce_energy_loss_and_no_floor_penetration(self):
        self.assertEqual(bounce(0,0,135),(0.,135))
        t=2*135/760
        self.assertAlmostEqual(bounce(t,0,135,760,.14)[0],0,places=7)
        self.assertAlmostEqual(bounce(t,0,135,760,.14)[1],18.9,places=5)
        self.assertTrue(all(bounce(i/60,40,110)[0]>=0 for i in range(480)))

    def test_fragments_repeatable(self):
        self.assertEqual(fragments(429,65,7),fragments(429,65,7))
        self.assertNotEqual(fragments(429,65,7),fragments(429,65,8))

    def test_destruction_occurs_at_event_and_debris_rest(self):
        p=combat_pilot()
        self.assertEqual(list(debris(p,4.43)),[])
        self.assertEqual(len(list(debris(p,4.44))),42)
        for t in (4.44,4.52,4.9,5.8,7.9):
            for x,y,a,r,m in debris(p,t):self.assertLessEqual(y+r,GROUND+1e-6)

    def test_mirrored_actor_faces_left(self):
        _,s=actor_state(combat_pilot(),"rival",2.64)
        self.assertLess(s.near_arm.tip[0],s.near_arm.root[0])

    def test_impulse_follows_contact_not_before(self):
        p=combat_pilot()
        base,_=actor_state(p,"rival",3.92)
        after,_=actor_state(p,"rival",4.10)
        self.assertGreater(after["x"],base["x"])
        self.assertGreater(after["lift"],0)

    def test_contact_distance_uses_segment(self):
        self.assertEqual(point_segment_distance((5,2),(0,0),(10,0)),2)
        self.assertEqual(point_segment_distance((12,0),(0,0),(10,0)),2)

    def test_camera_cut_and_native_frame(self):
        p=combat_pilot()
        self.assertNotEqual(camera_state(p,1.12-1e-6)["zoom"],camera_state(p,1.12)["zoom"])
        self.assertEqual(frame(p,3.92,(270,480)).size,(270,480))
        self.assertNotEqual(frame(p,4.43,(270,480)).tobytes(),frame(p,4.44,(270,480)).tobytes())

    def test_full_combat_diagnostics(self):
        p=combat_pilot();r=combat_report(p,60)
        self.assertTrue(r["pass"],r)
        self.assertEqual(r["actor_frames"],960)
        self.assertEqual(r["body_joint_out_of_frame_actor_frames"],0)
        self.assertEqual(r["clamped_targets"],0)


if __name__=="__main__":
    unittest.main()
