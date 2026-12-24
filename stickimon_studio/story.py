"""Offline story compiler: seeded narrative, staging, choreography, storyboard."""
from __future__ import annotations
import hashlib
import json
import random
from .action import action_pilot, rig_report
from .combat import combat_pilot, combat_report
from .spec import validate, sample
from .stage import STYLES

ARCHETYPES = ("crossing", "comeback", "duel")
TITLES = {
    "crossing": ("Beyond the Edge", "The Next Step", "Leap of Resolve", "Across the Silence"),
    "comeback": ("Rise Again", "Not Finished", "Against the Weight", "The Long Way Up"),
    "duel": ("Earn Your Victory", "Patience Wins", "Unbroken Resolve", "The Calm Counter"),
}
LESSONS = {
    "crossing": ("Courage is moving before certainty arrives.", "The next step matters more than the fear."),
    "comeback": ("A setback is not the end of the journey.", "Strength is returning after you fall."),
    "duel": ("Control your reaction before you chase victory.", "Adaptation beats blind aggression."),
}

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def visual_signature(manifest):
    return digest({k:v for k,v in manifest.items() if k not in ("id","title","beats")})

def _comeback(rng):
    d=action_pilot()
    x=rng.randint(58,95); finish=rng.randint(470,530)
    d["motion"]=[{"t":t,"x":p,"lift":0} for t,p in [
        (0,x),(.9,x+86),(1.5,x+127),(2.1,x+150),(2.8,x+150),
        (3.6,x+153),(4.25,x+170),(5.3,x+255),(6.5,finish),(8,finish)]]
    d["clips"]=[{"start":a,"end":b,"name":n,"blend":c} for a,b,n,c in [
        (0,1.5,"run",0),(1.5,2.1,"stumble",.12),(2.1,2.8,"brace",.14),
        (2.8,3.6,"recover",.16),(3.6,4.25,"walk",.18),(4.25,6.5,"run",.18),(6.5,8,"victory",.23)]]
    d["camera"]=[{"t":t,"x":p,"y":y,"zoom":z,"ease":"smooth"} for t,p,y,z in [
        (0,x+55,610,1.6),(1.5,x+135,615,1.8),(2.8,x+150,625,2.25),
        (3.6,x+155,609,2.0),(5.3,x+245,610,1.65),(6.5,finish,605,1.95),(8,finish,595,2.3)]]
    d["beats"]=[{"t":t,"description":b} for t,b in [
        (0,"The runner launches into a demanding training session."),
        (1.5,"Fatigue breaks the runner's stride."),
        (2.1,"The runner braces, exhausted but still upright."),
        (2.8,"A deliberate breath restores balance."),
        (4.25,"The runner chooses to start again, accelerating."),
        (6.5,"The runner reaches the goal and celebrates perseverance.")]]
    return d

def generate(seed, index=0, archetype=None):
    if type(seed) is not int or not 0<=seed<2**32 or type(index) is not int or not 0<=index<100000:
        raise ValueError("Seed or episode index outside supported integer range")
    kind=archetype or ARCHETYPES[index%len(ARCHETYPES)]
    if kind not in ARCHETYPES:
        raise ValueError("Unknown story archetype")
    rng=random.Random(f"stickimon-v4:{seed}:{index}:{kind}")
    style=rng.choice(tuple(STYLES))
    stage={"style":style,"seed":rng.randrange(2**32)}
    if kind=="crossing":
        d=action_pilot()
        stage["gap"]=[rng.randint(246,259),rng.randint(330,348)]
        # Alter actual approach and airborne trajectories, not just the title.
        d["motion"][0]["x"]=rng.randint(55,80)
        d["motion"][6]["lift"]=rng.randint(100,120)
        finish=rng.randint(512,542)
        d["motion"][-1]["x"]=d["motion"][-2]["x"]=finish
        d["camera"][-1]["x"]=finish
    elif kind=="comeback":
        d=_comeback(rng);stage["gap"]=None
    else:
        d=combat_pilot()
        # Translate the complete contact system as a unit to preserve geometry.
        shift=rng.randint(-20,35)
        d["pillar_x"]+=shift
        for actor in d["actors"]:
            for key in actor["motion"]:key["x"]+=shift
        for shot in d["shots"]:
            for key in shot["keys"]:key["x"]+=shift
        d["actors"][0]["motion"][0]["x"]+=rng.randint(-12,12)
    d["stage"]=stage
    title=rng.choice(TITLES[kind])
    d["id"]=f"s{seed:08x}-{index:05d}-{kind}"
    d["title"]=title
    validate(d)
    lesson=rng.choice(LESSONS[kind])
    scenes=[]
    for i,b in enumerate(d["beats"]):
        t=b["t"];end=d["beats"][i+1]["t"] if i+1<len(d["beats"]) else d["duration"]
        if d["version"]==3:
            camera=next(s["keys"] for s in d["shots"] if s["start"]<=t<s["end"])
            actors=d["actors"]
        else:
            camera=d["camera"];actors=[{"id":"hero","clips":d["clips"]}]
        scenes.append({"start":t,"end":end,"purpose":b["description"],
                       "camera":sample(camera,t),
                       "choreography":{a["id"]:[c["name"] for c in a["clips"] if c["end"]>t and c["start"]<end] for a in actors}})
    story={"schema":1,"id":d["id"],"seed":seed,"index":index,"archetype":kind,
           "title":title,"setting":style,"lesson":lesson,
           "logline":f"{title}: {d['beats'][0]['description']} {lesson}",
           "storyboard":scenes,"visual_signature":visual_signature(d),"manifest_sha256":digest(d)}
    return d,story

def preflight(manifest, fps=60):
    validate(manifest)
    report=(combat_report if manifest["version"]==3 else rig_report)(manifest,fps)
    if not report["pass"]:
        raise ValueError(f"Preflight failed: {report}")
    return report
