"""Fixed-length articulated character rig and analytic two-bone IK."""
from __future__ import annotations

from dataclasses import dataclass
import math
from .motion import Pose

Point=tuple[float,float]
LEG=(30.0,30.0)
ARM=(23.0,23.0)
TORSO=34.0
NECK=18.0


@dataclass(frozen=True)
class Chain:
    root: Point
    joint: Point
    tip: Point
    target: Point
    clamped: bool


@dataclass(frozen=True)
class Skeleton:
    hip: Point
    shoulder: Point
    head: Point
    far_leg: Chain
    near_leg: Chain
    far_arm: Chain
    near_arm: Chain
    gaze: float


def solve_ik(root,target,l1,l2,bend):
    """Solve reachable target, explicitly flagging any adjustment.

    Equal-length coincident joints are deterministic; lengths are constant
    for all non-degenerate and clamped targets.
    """
    dx,dy=target[0]-root[0],target[1]-root[1]
    distance=math.hypot(dx,dy)
    ux,uy=(dx/distance,dy/distance) if distance>1e-9 else (0.,1.)
    reach=max(abs(l1-l2)+1e-6,min(l1+l2-1e-6,distance))
    along=(l1*l1-l2*l2+reach*reach)/(2*reach)
    offset=math.sqrt(max(0,l1*l1-along*along))*bend
    joint=(root[0]+ux*along-uy*offset,root[1]+uy*along+ux*offset)
    tip=(root[0]+ux*reach,root[1]+uy*reach)
    return Chain(root,joint,tip,target,abs(reach-distance)>1e-5)


def articulate(x,baseline,pose:Pose):
    hip=(x,baseline-pose.hip)
    shoulder=(hip[0]+TORSO*math.sin(pose.lean),hip[1]-TORSO*math.cos(pose.lean))
    head=(shoulder[0]+NECK*math.sin(pose.lean*.45),shoulder[1]-NECK*math.cos(pose.lean*.45))
    def foot(v):return (x+v[0],baseline+v[1])
    def hand(v):return (shoulder[0]+v[0],shoulder[1]+v[1])
    return Skeleton(hip,shoulder,head,
        solve_ik(hip,foot(pose.far_foot),*LEG,-1),
        solve_ik(hip,foot(pose.near_foot),*LEG,-1),
        solve_ik(shoulder,hand(pose.far_hand),*ARM,1),
        solve_ik(shoulder,hand(pose.near_hand),*ARM,-1),
        pose.gaze)
