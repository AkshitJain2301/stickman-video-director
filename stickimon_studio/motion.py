"""Reusable, continuous, world-distance-driven motion primitives.

All coordinates are logical pixels in a right-facing 2-D rig. Feet are ankle
targets relative to the ground/root, hands relative to the shoulders.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
import math


@dataclass(frozen=True)
class Pose:
    hip: float = 52.0
    lean: float = 0.0  # radians forward from vertical
    far_foot: tuple[float, float] = (-12, -4)
    near_foot: tuple[float, float] = (12, -4)
    far_hand: tuple[float, float] = (-13, 32)
    near_hand: tuple[float, float] = (13, 32)
    gaze: float = 0.0

    def blend(self, other: "Pose", weight: float) -> "Pose":
        def lerp(a, b):
            if isinstance(a, tuple):
                return tuple(x + (y-x)*weight for x,y in zip(a,b))
            return a + (b-a)*weight
        return Pose(**{f.name:lerp(getattr(self,f.name),getattr(other,f.name)) for f in fields(self)})


def smooth(t):
    t=max(0.0,min(1.0,t))
    return t*t*(3-2*t)


def hermite(a,b,da,db,t):
    return (2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*da+(-2*t**3+3*t*t)*b+(t**3-t*t)*db


def root_sample(keys, t):
    """Monotonic C1 Hermite motion for x/lift; no overshoot at extrema.

    Timeline spacing is variable. Tangents are bounded using weighted
    harmonic means (PCHIP); endpoints ease into/out of the authored path.
    """
    if t<=keys[0]["t"]: return {c:keys[0][c] for c in ("x","lift")}
    if t>=keys[-1]["t"]: return {c:keys[-1][c] for c in ("x","lift")}
    xs=[k["t"] for k in keys]
    h=[b-a for a,b in zip(xs,xs[1:])]
    i=next(i for i in range(len(h)) if xs[i]<=t<xs[i+1])
    u=(t-xs[i])/h[i]
    out={}
    for c in ("x","lift"):
        y=[k[c] for k in keys]
        d=[(b-a)/dt for a,b,dt in zip(y,y[1:],h)]
        slopes=[0.0]
        for j in range(1,len(y)-1):
            if d[j-1]*d[j]<=0:
                slopes.append(0.0)
            else:
                w1=2*h[j]+h[j-1];w2=h[j]+2*h[j-1]
                slopes.append((w1+w2)/(w1/d[j-1]+w2/d[j]))
        slopes.append(0.0)
        out[c]=hermite(y[i],y[i+1],slopes[i]*h[i],slopes[i+1]*h[i],u)
    return out


def gait_foot(distance, stride, stance, height, offset=0):
    """A stance ankle is stationary in world x as root distance advances."""
    p=(distance/stride+offset)%1
    half=stride*stance/2
    if p<stance:
        return (half-stride*p,-4)
    u=(p-stance)/(1-stance)
    # Match the stance velocity at both ends, avoiding a foot-path kink.
    vel=-stride*(1-stance)
    x=hermite(-half,half,vel,vel,u)
    return (x,-4-height*math.sin(math.pi*u)**2)


def gait(name,x):
    run=name=="run"
    stride=80 if run else 62
    stance=.55 if run else .64
    height=20 if run else 11
    p=x/stride*math.tau
    return Pose(hip=(48 if run else 51)+2*math.cos(2*p),
                lean=.25 if run else .09,
                far_foot=gait_foot(x,stride,stance,height,.5),
                near_foot=gait_foot(x,stride,stance,height),
                far_hand=(25*math.cos(p),23+5*math.sin(p)),
                near_hand=(-25*math.cos(p),23-5*math.sin(p)),gaze=.05)


# Editable normalized action keyframes; each action has complete body poses.
P=Pose
MOTION_LIBRARY={
    "idle": [(0,P()),(.5,P(53,0,(-12,-4),(12,-4),(-13,31),(13,31))), (1,P())],
    "brace": [(0,P()),(.65,P(38,.30,(-24,-4),(21,-4),(-31,16),(-17,8))), (1,P(39,.30,(-24,-4),(21,-4),(-28,12),(-19,9)))],
    "jump": [(0,P(52,.24,(-20,-4),(16,-4),(-18,-15),(25,-12))),
             (.32,P(49,.13,(-25,-24),(26,-28),(-32,7),(28,-16))),
             (.64,P(54,.08,(-17,-22),(21,-19),(-24,10),(32,4))),
             (1,P(52,.23,(-14,-4),(23,-4),(-25,17),(26,14)))],
    "land": [(0,P(52,.20,(-14,-4),(20,-4),(-29,13),(28,17))),
             (.38,P(35,.32,(-18,-4),(22,-4),(-31,18),(29,23))),
             (1,P(45,.16,(-15,-4),(19,-4),(-16,26),(19,22)))],
    "stumble": [(0,P(45,.20,(-17,-4),(19,-4),(-24,15),(27,14))),
                 (.4,P(39,.62,(-29,-4),(23,-4),(-34,-1),(37,4))),
                 (.7,P(34,.45,(-23,-4),(30,-4),(-19,15),(32,25))),
                 (1,P(39,.35,(-18,-4),(21,-4),(-20,25),(14,30)))],
    "recover": [(0,P(39,.35,(-18,-4),(21,-4),(-20,25),(14,30))),
                 (.55,P(46,.15,(-15,-4),(14,-4),(-19,21),(20,21))), (1,P())],
    "dodge": [(0,P()),(.45,P(35,-.45,(-22,-4),(20,-4),(-20,-1),(18,9))),
                (1,P(47,-.08,(-14,-4),(14,-4),(-16,22),(15,25)))],
    "block": [(0,P()),(.3,P(44,.12,(-18,-4),(17,-4),(22,-14),(29,-7))),
                (.8,P(44,.12,(-18,-4),(17,-4),(22,-14),(29,-7))),(1,P())],
    "punch": [(0,P(48,-.12,(-20,-4),(17,-4),(-15,-8),(-30,6))),
                (.32,P(47,-.20,(-22,-4),(18,-4),(-11,-14),(-33,3))),
                (.52,P(48,.31,(-20,-4),(21,-4),(-15,-15),(44,1))),
                (.75,P(49,.12,(-18,-4),(18,-4),(-14,-13),(22,7))),(1,P())],
    "kick": [(0,P()),(.30,P(48,-.23,(-12,-4),(22,-31),(-19,15),(23,12))),
               (.52,P(49,-.38,(-10,-4),(52,-40),(-25,12),(23,4))),
               (.76,P(49,-.14,(-12,-4),(25,-22),(-19,14),(19,14))),(1,P())],
    "victory": [(0,P()),(.45,P(52,0,(-14,-4),(14,-4),(-28,-31),(28,-31))),
                 (.65,P(53,-.04,(-14,-4),(14,-4),(-27,-32),(29,-29))),
                 (1,P(52,0,(-14,-4),(14,-4),(-28,-31),(28,-31)))],
}
CLIP_NAMES=frozenset(MOTION_LIBRARY)|{"walk","run"}


def clip_pose(name, progress, x):
    if name in {"walk","run"}:
        return gait(name,x)
    keys=MOTION_LIBRARY[name]
    u=max(0.,min(1.,progress))
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if a<=u<b:
            return p.blend(q,smooth((u-a)/(b-a)))
    return keys[-1][1]


def timeline_pose(clips,t,x):
    i=next((i for i,c in enumerate(clips) if c["start"]<=t<c["end"]),len(clips)-1)
    c=clips[i]
    current=clip_pose(c["name"],(t-c["start"])/(c["end"]-c["start"]),x)
    blend=c.get("blend",.12)
    if i and blend and t<c["start"]+blend:
        previous=clip_pose(clips[i-1]["name"],1,x)
        return previous.blend(current,smooth((t-c["start"])/blend))
    return current
