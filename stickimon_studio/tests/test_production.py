import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from stickimon_studio.story import ARCHETYPES,generate,preflight,visual_signature
from stickimon_studio.production import create_plan,load_plan,run_plan,atomic_json,read
from stickimon_studio.render import frame
from stickimon_studio.spec import validate

class ProductionTests(unittest.TestCase):
    def test_seed_reproducible(self):
        self.assertEqual(generate(42,4),generate(42,4))
        self.assertNotEqual(generate(42,4),generate(43,4))

    def test_archetypes_have_distinct_choreography(self):
        plans=[generate(42,i) for i in range(3)]
        self.assertEqual(tuple(s["archetype"] for _,s in plans),ARCHETYPES)
        self.assertIsNone(plans[1][0]["stage"]["gap"])
        self.assertIn("jump",[c["name"] for c in plans[0][0]["clips"]])
        self.assertNotIn("jump",[c["name"] for c in plans[1][0]["clips"]])
        self.assertEqual(plans[2][0]["version"],3)
        self.assertEqual(len({visual_signature(d) for d,_ in plans}),3)

    def test_visual_signature_excludes_metadata(self):
        d,_=generate(17);other=copy.deepcopy(d)
        other.update(id="other",title="Another Title",beats=[])
        self.assertEqual(visual_signature(d),visual_signature(other))

    def test_storyboard_covers_story_and_clip_intervals(self):
        for i in range(3):
            d,s=generate(91,i)
            board=s["storyboard"]
            self.assertEqual(board[0]["start"],0)
            self.assertEqual(board[-1]["end"],d["duration"])
            self.assertTrue(all(a["end"]==b["start"] for a,b in zip(board,board[1:])))
            self.assertTrue(all(b["choreography"] and all(b["choreography"].values()) for b in board))

    def test_stage_is_rendered_and_reproducible(self):
        d,_=generate(33,0);other=copy.deepcopy(d)
        other["stage"]["style"]="city" if d["stage"]["style"]!="city" else "desert"
        a=frame(d,1.8,(180,320)).tobytes()
        self.assertEqual(a,frame(d,1.8,(180,320)).tobytes())
        self.assertNotEqual(a,frame(other,1.8,(180,320)).tobytes())

    def test_invalid_stage_rejected(self):
        d,_=generate(33);d["stage"]["gap"]=[350,250]
        with self.assertRaises(ValueError):validate(d)

    def test_native60_preflight_all_archetypes(self):
        for i in range(12):
            d,_=generate(90,i)
            self.assertTrue(preflight(d)["pass"])

    def test_100_distinct_signatures(self):
        self.assertEqual(len({visual_signature(generate(72,i)[0]) for i in range(100)}),100)

    def test_plan_idempotent_and_immutable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=create_plan(tmp,123,3)
            self.assertEqual(load_plan(tmp),p)
            self.assertEqual(create_plan(tmp,123,3),p)
            with self.assertRaises(ValueError):create_plan(tmp,124,3)

    def test_plan_tamper_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan=create_plan(tmp,123,1)
            plan["entries"][0]["story"]["lesson"]="changed"
            atomic_json(Path(tmp)/"plan.json",plan)
            with self.assertRaises(ValueError):load_plan(tmp)

    def test_plan_duplicate_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan=create_plan(tmp,123,1)
            plan["entries"].append(plan["entries"][0])
            atomic_json(Path(tmp)/"plan.json",plan)
            with self.assertRaises(ValueError):load_plan(tmp)

    def test_queue_continues_after_failure_and_retries(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan=create_plan(tmp,123,3);ids=[e["id"] for e in plan["entries"]]
            out=Path(tmp)/"film.mp4";out.write_bytes(b"fake")
            with patch("stickimon_studio.production.render",side_effect=[RuntimeError("test error"),(out,{"technical_pass":True}),(out,{"technical_pass":True})]),patch("stickimon_studio.production.decoded_qa",return_value={"pass":True}):
                r=run_plan(tmp)
            self.assertEqual([r["jobs"][i]["status"] for i in ids],["failed","review_pending","review_pending"])
            with patch("stickimon_studio.production.render",return_value=(out,{"technical_pass":True})) as mock,patch("stickimon_studio.production.decoded_qa",return_value={"pass":True}):
                r=run_plan(tmp)
            self.assertEqual(mock.call_count,3)
            self.assertTrue(all(j["technical_pass"] and not j["publish_ready"] for j in r["jobs"].values()))
            self.assertEqual(read(Path(tmp)/"queue-preview.json"),r)

    def test_queue_qa_failure_blocks_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            create_plan(tmp,123,1)
            out=Path(tmp)/"film.mp4";out.write_bytes(b"fake")
            with patch("stickimon_studio.production.render",return_value=(out,{"technical_pass":True})),patch("stickimon_studio.production.decoded_qa",return_value={"pass":False}):
                r=run_plan(tmp)
            self.assertEqual(next(iter(r["jobs"].values()))["status"],"failed")

    def test_invalid_count_seed_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            for count in (0,501):
                with self.assertRaises(ValueError):create_plan(tmp,0,count)
            with self.assertRaises(ValueError):generate(-1)
