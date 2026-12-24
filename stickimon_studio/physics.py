"""Seekable, deterministic 2D impact and debris physics.

Logical screen units, not a real-world fighting or rigid-body simulator.
"""
from dataclasses import dataclass
import math
import random


def slide(age,velocity,deceleration):
    """Coulomb-like braking: finite stopping distance, no velocity reversal."""
    if age<=0:return 0.,velocity
    if deceleration<=0:raise ValueError("Positive deceleration required")
    sign=1 if velocity>=0 else -1
    t=min(age,abs(velocity)/deceleration)
    return sign*(abs(velocity)*t-.5*deceleration*t*t),sign*max(0.,abs(velocity)-deceleration*t)


def bounce(age,height,velocity,gravity=680.,restitution=.28,max_bounces=4):
    """Height above floor; resolve exact collision times and damped rebounds."""
    if age<=0:return max(0.,height),velocity
    if gravity<=0 or height<0 or not 0<=restitution<1:raise ValueError("Invalid ballistic parameters")
    y,v=height,velocity
    remaining=age
    for _ in range(max_bounces+1):
        impact=(v+math.sqrt(max(0.,v*v+2*gravity*y)))/gravity
        if remaining<impact:
            return max(0.,y+v*remaining-.5*gravity*remaining**2),v-gravity*remaining
        remaining-=impact
        v=-(v-gravity*impact)*restitution;y=0.
        if v<8:return 0.,0.
    return 0.,0.


@dataclass(frozen=True)
class Fragment:
    x:float
    height:float
    vx:float
    vy:float
    size:float
    spin:float
    material:int

    def at(self,age):
        height,_=bounce(age,self.height,self.vy,gravity=800,restitution=.30)
        dx,_=slide(age,self.vx,165)
        return self.x+dx,height,self.spin*age


def fragments(x,height,seed,count=36):
    rng=random.Random(seed)
    return tuple(Fragment(x+rng.uniform(-12,12),max(3,height+rng.uniform(-35,35)),
        rng.uniform(-145,180),rng.uniform(30,170),rng.uniform(2.5,9),
        rng.uniform(-9,9),rng.randrange(3)) for _ in range(count))


def point_segment_distance(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    ds=dx*dx+dy*dy
    if ds<1e-10:return math.dist(p,a)
    u=max(0.,min(1.,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/ds))
    return math.dist(p,(a[0]+dx*u,a[1]+dy*u))
