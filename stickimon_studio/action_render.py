"""Phase-two original procedural cinematography and articulated hero art."""
from __future__ import annotations

import math
import random
from PIL import Image,ImageDraw
from .action import state,GROUND,GAP
from .spec import sample
from .stage import gap_for, scenery


def background(w,h):
    im=Image.new("RGB",(w,h))
    d=ImageDraw.Draw(im)
    for y in range(h):
        q=y/h
        if q<.65:
            t=q/.65
            c=tuple(round(a+(b-a)*t) for a,b in zip((10,16,30),(71,70,79)))
        else:
            t=(q-.65)/.35
            c=tuple(round(a+(b-a)*t) for a,b in zip((71,70,79),(18,24,36)))
        d.line((0,y,w,y),fill=c)
    return im


def frame(data,t,size,bg=None):
    w,h=size
    im=(bg or background(w,h)).copy()
    d=ImageDraw.Draw(im)
    cam=sample(data["camera"],t)
    z=cam["zoom"]*w/540
    cx,cy=cam["x"],cam["y"]
    def tr(p,depth=1):
        return ((p[0]-270-(cx-270)*depth)*z+w/2,(p[1]-600-(cy-600)*depth)*z+h*.51)
    def poly(points,color,depth=1):
        d.polygon([tr(p,depth) for p in points],fill=color)
    def line(points,color,width,depth=1):
        d.line([tr(p,depth) for p in points],fill=color,width=max(1,round(width*z)),joint="curve")
    def ellipse(p,rx,ry,col,depth=1):
        a=tr((p[0]-rx,p[1]-ry),depth);b=tr((p[0]+rx,p[1]+ry),depth)
        d.ellipse((*a,*b),fill=col)
    # Stylized moon/sun, atmospheric silhouettes, receding cliff layers.
    if "stage" in data:
        scenery(data["stage"],poly,line,ellipse,GROUND)
    else:
        ellipse((425,432),74,74,"#756161",.10)
        ellipse((425,432),59,59,"#9A7771",.10)
        ellipse((425,432),42,42,"#E0B18D",.10)
        for p,col,depth in [
            ([(-700,645),(-520,430),(-370,489),(-255,350),(-135,474),(0,405),(119,530),(247,310),(320,455),(415,365),(560,510),(695,347),(810,462),(1010,310),(1350,642)],"#283549",.16),
            ([(-700,715),(-500,580),(-348,490),(-200,602),(-55,448),(70,555),(140,527),(265,620),(375,466),(470,566),(590,480),(710,611),(865,465),(1200,700)],"#344456",.31),
            ([(-700,775),(-450,639),(-300,565),(-150,666),(-35,580),(110,675),(240,533),(320,653),(455,575),(570,665),(690,549),(890,669),(1200,780)],"#1E2C3A",.52)
        ]:
            poly(p+[(1350,1500),(-700,1500)],col,depth)
    # Chasm: layered rock faces, bright edge, fractured slabs and visual depth.
    gap=gap_for(data)
    for left,right in ([(-650,gap[0]),(gap[1],1450)] if gap else [(-650,1450)]):
        poly([(left,GROUND),(right,GROUND),(right-9,GROUND+36),(right-27,GROUND+98),
              (right-3,GROUND+185),(right-35,GROUND+500),(left,GROUND+650)],"#111922")
        poly([(left,GROUND),(right,GROUND),(right-8,GROUND+18),(left,GROUND+18)],"#495059")
        line([(left,GROUND),(right,GROUND)],"#D5A785",2.5)
        poly([(right-8,GROUND+18),(right-27,GROUND+98),(right-3,GROUND+185),(right-35,GROUND+500),
              (right-50,GROUND+500),(right-24,GROUND+130),(right-37,GROUND+62)],"#252E36")
        for x in range(int(left)+12,int(right)-8,37):
            line([(x,GROUND+22),(x-8,GROUND+40),(x+5,GROUND+66),(x-7,GROUND+107)],"#303B45",1.7)
            line([(x+8,GROUND+9),(x+16,GROUND+13)],"#69727A",1.4)
    # Sparse deterministic airborne motes; no flicker from new random draws.
    rand=random.Random(638)
    for j in range(29):
        px=rand.uniform(-200,850); py=rand.uniform(350,690)
        ellipse((px+t*(2+j%4),py+math.sin(t*.7+j)*3),.9,.9,"#BE9A7D",.67)
    root,s=state(data,t)
    x=root["x"];lift=root["lift"]
    if not gap or x<=gap[0] or x>=gap[1]:
        shadow=max(.25,1-lift/165)
        ellipse((x,GROUND+3),26*shadow,4*shadow,"#070C13")
    # Story event driven particles: takeoff, touchdown, first recovery step.
    for c in data["clips"]:
        if c["name"] not in {"jump","land"}: continue
        age=t-c["start"]
        if 0<=age<.55:
            ex=state(data,c["start"])[0]["x"]
            rng=random.Random(int(c["start"]*1000)+15)
            for j in range(17):
                vx=rng.uniform(-55,55);vy=rng.uniform(-55,-12)
                xx=ex+vx*age; yy=GROUND-3+vy*age+48*age*age
                r=max(.4,(1-age/.55)*rng.uniform(1,3.2))
                if yy<GROUND+1:ellipse((xx,yy),r,r,"#CAA38B")
    # Rounded articulated segments with a dark separation contour.
    # A second inner stroke and warm edge create depth while preserving
    # the constant-length skeleton and clean stick-figure silhouette.
    def limb(chain,base,light,width,shoe=False):
        points=[chain.root,chain.joint,chain.tip]
        line(points,"#211C24",width+3.7)
        for p in points: ellipse(p,(width+3.6)/2,(width+3.6)/2,"#211C24")
        line(points,base,width)
        for p in points:ellipse(p,width/2,width/2,base)
        line([chain.root,chain.joint],light,max(1,width*.27))
        if shoe:
            a=chain.tip; b=(a[0]+7,a[1])
            line([a,b],"#211C24",width+2);line([a,b],base,width)
            line([a,b],light,1.7)
        else:
            ellipse(chain.tip,width*.56,width*.56,light)
    limb(s.far_leg,"#A84D2B","#EA8749",7.1,True)
    limb(s.far_arm,"#A84D2B","#EA8749",6.5)
    line([s.hip,s.shoulder],"#211C24",15)
    line([s.hip,s.shoulder],"#EF7A28",11)
    line([s.hip,s.shoulder],"#FFD08A",3)
    limb(s.near_leg,"#FA862E","#FFD08A",7.2,True)
    limb(s.near_arm,"#FA862E","#FFD08A",6.7)
    ellipse(s.head,14,14,"#211C24")
    ellipse(s.head,12,12,"#FF9237")
    ellipse((s.head[0]-3,s.head[1]-4),7.5,5.5,"#FFBB6D")
    # Directional expressive face; eye is intentionally simple.
    eye=(s.head[0]+5,s.head[1]-1+s.gaze*2)
    line([(eye[0]-2,eye[1]-2),(eye[0]+3,eye[1]-3)],"#4D2B28",2)
    ellipse(eye,2.2,2.7,"#201A22")
    ellipse((eye[0]+.4,eye[1]-.7),.8,.9,"#FFF1CE")
    return im
