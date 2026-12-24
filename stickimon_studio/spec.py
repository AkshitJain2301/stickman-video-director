"""Versioned episode manifest, deterministic interpolation and validation."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from .motion import CLIP_NAMES

PROFILES = {"preview": (540, 960, 30), "test60": (1080, 1920, 60)}
POSES = {"run", "anticipate", "jump", "land", "stand", "victory"}


def number(value, name, low, high):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} must be a finite number in [{low}, {high}]")
    return float(value)


def validate(data):
    if not isinstance(data, dict) or data.get("version") not in (1,2,3) or isinstance(data.get("version"),bool):
        raise ValueError("Expected episode manifest version 1, 2 or 3")
    from .stage import validate_stage
    validate_stage(data)
    v2=data["version"]==2
    if not isinstance(data.get("id"), str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", data["id"]):
        raise ValueError("Invalid episode id")
    if not isinstance(data.get("title"), str) or not 1 <= len(data["title"]) <= 100:
        raise ValueError("Title required (1-100 characters)")
    duration = number(data.get("duration"), "duration", 1, 60)
    if abs(duration * 30 - round(duration * 30)) > 1e-6:
        raise ValueError("Duration must align to the 30 and 60 fps grids")
    if data["version"]==3:
        if data.get("audio")!="silent":raise ValueError("Currently supports silent test footage only")
        from .combat import validate_combat
        return validate_combat(data)
    if data.get("environment") != "ravine":
        raise ValueError("Currently supports only the ravine environment")
    if data.get("audio") != "silent":
        raise ValueError("Currently supports silent test footage only")
    for name, channels in (("motion", {"x": (-500, 1000), "lift": (0, 400)}),
                           ("camera", {"x": (-500, 1000), "zoom": (0.8, 2.8) if v2 else (0.8, 1.6), **({"y":(350,760)} if v2 else {})})):
        keys = data.get(name)
        if not isinstance(keys, list) or len(keys) < 2:
            raise ValueError(f"{name}: at least two keyframes required")
        times = []
        for key in keys:
            if not isinstance(key, dict):
                raise ValueError(f"{name}: expected keyframe object")
            times.append(number(key.get("t"), f"{name}.t", 0, duration))
            for field, bounds in channels.items():
                number(key.get(field), f"{name}.{field}", *bounds)
            if not v2 and name == "motion" and key.get("pose") not in POSES:
                raise ValueError("Unknown motion pose")
            if key.get("ease", "linear") not in {"linear", "smooth"}:
                raise ValueError("Unknown easing")
        if times[0] != 0 or times[-1] != duration or any(b <= a for a, b in zip(times, times[1:])):
            raise ValueError(f"{name}: ordered keys must span the entire episode")
    if v2:
        clips=data.get("clips")
        if not isinstance(clips,list) or not clips:
            raise ValueError("Motion clips are required for version 2")
        previous=0.
        for i,clip in enumerate(clips):
            if not isinstance(clip,dict) or clip.get("name") not in CLIP_NAMES:
                raise ValueError("Unknown motion clip")
            start=number(clip.get("start"),"clip.start",0,duration)
            end=number(clip.get("end"),"clip.end",0,duration)
            if abs(start-previous)>1e-8 or end<=start:
                raise ValueError("Motion clips must be contiguous and ordered")
            blend=number(clip.get("blend",.12),"clip.blend",0,end-start)
            if i and blend<=0:
                raise ValueError("Incoming clips need a positive transition blend")
            previous=end
        if abs(previous-duration)>1e-8:
            raise ValueError("Motion clips must cover the entire episode")
    beats = data.get("beats")
    if not isinstance(beats, list) or not beats:
        raise ValueError("At least one narrative beat required")
    previous = -1
    for beat in beats:
        if not isinstance(beat, dict):
            raise ValueError("Expected a narrative beat object")
        t = number(beat.get("t"), "beat.t", 0, duration)
        if t <= previous or not isinstance(beat.get("description"), str) or not beat["description"].strip():
            raise ValueError("Beats must be ordered and described")
        previous = t
    return data


def load(path: Path):
    return validate(json.loads(path.read_text(encoding="utf-8")))


def sample(keys, t):
    """Sample numeric channels; pose is held to the next explicitly authored key."""
    if t >= keys[-1]["t"]:
        return dict(keys[-1])
    if t <= keys[0]["t"]:
        return dict(keys[0])
    for a, b in zip(keys, keys[1:]):
        if a["t"] <= t < b["t"]:
            u = (t - a["t"]) / (b["t"] - a["t"])
            if a.get("ease") == "smooth":
                u = u*u*(3-2*u)
            out = dict(a)
            for k, v in a.items():
                if k != "t" and isinstance(v, (int, float)) and k in b:
                    out[k] = v + (b[k] - v)*u
            return out
    raise ValueError("Timeline gap")


def pilot():
    # All positions are authored in a 540x960 logical coordinate system.
    return {
        "version": 1, "id": "pilot-gap", "title": "One More Step",
        "duration": 6, "environment": "ravine", "audio": "silent",
        "beats": [
            {"t": 0, "description": "A lone runner approaches a gap."},
            {"t": 1.5, "description": "He braces at the edge."},
            {"t": 1.8, "description": "He commits to the leap."},
            {"t": 3.0, "description": "He lands on the opposite platform."},
            {"t": 4.7, "description": "He reaches safety and celebrates."}
        ],
        "motion": [
            {"t":0,"x":65,"lift":0,"pose":"run"},
            {"t":1.5,"x":203,"lift":0,"pose":"anticipate","ease":"smooth"},
            {"t":1.8,"x":232,"lift":0,"pose":"jump"},
            {"t":2.1,"x":272,"lift":68,"pose":"jump"},
            {"t":2.4,"x":312,"lift":98,"pose":"jump"},
            {"t":2.7,"x":352,"lift":65,"pose":"jump"},
            {"t":3.0,"x":386,"lift":0,"pose":"land","ease":"smooth"},
            {"t":3.3,"x":398,"lift":0,"pose":"run"},
            {"t":4.7,"x":468,"lift":0,"pose":"victory"},
            {"t":6,"x":468,"lift":0,"pose":"victory"}
        ],
        "camera": [
            {"t":0,"x":255,"zoom":1.04,"ease":"smooth"},
            {"t":1.8,"x":270,"zoom":1.12,"ease":"smooth"},
            {"t":3.0,"x":300,"zoom":1.12,"ease":"smooth"},
            {"t":4.7,"x":346,"zoom":1.19,"ease":"smooth"},
            {"t":6,"x":356,"zoom":1.19}
        ]
    }
