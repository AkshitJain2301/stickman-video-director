"""Original cinematic portrait arena, two rigs, contact-driven effects."""
from __future__ import annotations
import math
import random
from PIL import Image,ImageDraw
from .combat import GROUND,PILLAR_WIDTH,actor_state,camera_state,debris,event_geometry

from .stage import scenery

PALETTES={
    "amber":("#9F4028","#E67538","#FF9C43","#FFD59B"),
    "cyan":("#285773","#438CAC","#81CFE1","#D1F6F0"),
}


def background(w,h):
    im=Image.new("RGB",(w,h));d=ImageDraw.Draw(im)
    for y in range(h):
        q=y/h
        c=tuple(round(a+(b-a)*q) for a,b in zip((11,17,33),(63,48,60)))
        d.line((0,y,w,y),fill=c)
    return im


def frame(data,t,size,bg=None):
    w,h=size
    im=(bg or background(w,h)).copy()
    d=ImageDraw.Draw(im)
    cam=camera_state(data,t);z=cam["zoom"]*w/540
    def tr(p,depth=1.):
        return ((p[0]-270-(cam["x"]-270)*depth)*z+w/2,
                (p[1]-600-(cam["y"]-600)*depth)*z+h/2)
    def poly(points,col,depth=1.):
        d.polygon([tr(p,depth) for p in points],fill=col)
    def line(points,col,width,depth=1.):
        d.line([tr(p,depth) for p in points],fill=col,width=max(1,round(width*z)),joint="curve")
    def ellipse(p,rx,ry,col,depth=1.):
        a=tr((p[0]-rx,p[1]-ry),depth);b=tr((p[0]+rx,p[1]+ry),depth)
        d.ellipse((*a,*b),fill=col)
    def ring(p,r,col,width):
        a=tr((p[0]-r,p[1]-r));b=tr((p[0]+r,p[1]+r))
        d.ellipse((*a,*b),outline=col,width=max(1,round(width*z)))
    def box(x,y,x2,y2,col,depth=1.):
        poly([(x,y),(x2,y),(x2,y2),(x,y2)],col,depth)
    # Atmospheric strata and original industrial temple skyline.
    rng=random.Random(data.get("stage",{}).get("seed",174))
    if "stage" in data:
        scenery(data["stage"],poly,line,ellipse,GROUND)
    else:
        ellipse((385,400),83,83,"#655063",.15)
        ellipse((385,400),65,65,"#A36F76",.15)
        ellipse((385,400),42,42,"#F3C4A2",.15)
        rng=random.Random(174)
        for x in range(-500,1150,58):
            top=rng.randrange(410,565);width=rng.randrange(25,63)
            poly([(x,650),(x,top),(x+width*.7,top-15),(x+width,top),(x+width,650)],"#272E45",.28)
            if x%3==0:box(x+8,top+20,x+11,top+35,"#A77A76",.28)
        # Massive, weathered arches in middle distance.
        for x in range(-460,1350,180):
            box(x,465,x+32,GROUND+15,"#353849",.56)
            box(x-9,460,x+42,476,"#54505D",.56)
            box(x-5,665,x+37,686,"#4A4654",.56)
            poly([(x+26,465),(x+70,420),(x+126,420),(x+174,465),(x+174,479),(x+125,438),(x+72,438),(x+26,480)],"#353849",.56)
            line([(x+4,510),(x+17,525),(x+9,570)],"#272B3C",2,.56)
    # Broad floor and layered side walls; consistent horizon curve.
    poly([(-900,GROUND),(1600,GROUND),(1600,1300),(-900,1300)],"#171E2B")
    box(-900,GROUND,1600,GROUND+11,"#535061")
    line([(-900,GROUND),(1600,GROUND)],"#C39A80",1.5)
    for x in range(-500,1250,48):
        line([(x,GROUND+12),(x-10,GROUND+49),(x+25,GROUND+87)],"#303447",1.3)
    for y in [GROUND+23,GROUND+74,GROUND+145,GROUND+235]:
        line([(-800,y),(1500,y)],"#252B3B",1.5)
    # Original foreground rubble and wall fragments.
    for x in range(-200,950,59):
        r=rng.uniform(3,8)
        poly([(x-r,GROUND+1),(x-r/2,GROUND-r/2),(x+r*.6,GROUND-r),(x+r,GROUND+1)],"#555060")
    pillar=data["pillar_x"]
    break_event=next((e for e in data["events"] if e["kind"]=="break" and t>=e["t"]),None)
    if not break_event:
        a=pillar-PILLAR_WIDTH/2;b=pillar+PILLAR_WIDTH/2
        box(a,GROUND-133,b,GROUND,"#60566A")
        box(a,GROUND-133,a+7,GROUND,"#817180")
        box(b-5,GROUND-133,b,GROUND,"#403C4D")
        box(a-5,GROUND-142,b+5,GROUND-133,"#92818B")
        box(a-5,GROUND-8,b+5,GROUND,"#92818B")
        for y in range(int(GROUND-122),int(GROUND-10),22):
            line([(a,y),(b,y+2)],"#3F3A48",1.2)
        line([(a+7,GROUND-105),(a+16,GROUND-88),(a+11,GROUND-59)],"#3B3346",2.2)
    else:
        poly([(pillar-17,GROUND),(pillar-12,GROUND-18),(pillar-3,GROUND-9),(pillar+7,GROUND-20),(pillar+16,GROUND)],"#62566B")
    # The near wall may overlap particles, never obscure the actor contact.
    for j in range(24):
        px=rng.uniform(-150,850);py=rng.uniform(395,GROUND-15)
        ellipse((px+t*(1+j%3),py+math.sin(t+j)*3),1,1,"#B89481",.70)
    def draw_rig(actor,s,root,ghost=False):
        far,far_light,near,bright=PALETTES[actor["palette"]]
        if ghost:far=far_light=near=bright="#645361" if actor["palette"]=="amber" else "#435365"
        outline="#0E1725"
        face=actor["facing"]
        def limb(c,col,hi,thick,shoe=False):
            points=[c.root,c.joint,c.tip]
            line(points,outline,thick+3)
            for p in points:ellipse(p,(thick+3)/2,(thick+3)/2,outline)
            line(points,col,thick)
            for p in points:ellipse(p,thick/2,thick/2,col)
            line([c.root,c.joint],hi,1.8)
            if shoe:
                end=(c.tip[0]+face*7,c.tip[1])
                line([c.tip,end],outline,thick+2);line([c.tip,end],col,thick);line([c.tip,end],hi,1.4)
            else:
                ellipse(c.tip,thick*.52,thick*.52,col)
                ellipse((c.tip[0]-face,c.tip[1]-1),thick*.29,thick*.29,hi)
        if not ghost:
            shadow=max(.25,1-root["lift"]/180)
            ellipse((root["x"],GROUND+3),25*shadow,3.6*shadow,"#070C14")
        limb(s.far_leg,far,far_light,7.3,True);limb(s.far_arm,far,far_light,6.7)
        line([s.hip,s.shoulder],outline,15)
        line([s.hip,s.shoulder],near,11)
        line([s.hip,s.shoulder],bright,2.7)
        limb(s.near_leg,near,bright,7.6,True);limb(s.near_arm,near,bright,7)
        ellipse(s.head,14,14,outline);ellipse(s.head,12,12,near)
        ellipse((s.head[0]-face*3,s.head[1]-4),7.5,5,far_light)
        ex,ey=s.head[0]+face*5,s.head[1]-1
        if not ghost:
            line([(ex-face*4,ey-4),(ex+face*3,ey-2)],outline,2.3)
            ellipse((ex,ey),2.4,2.8,outline);ellipse((ex+face*.6,ey-.9),.9,.9,bright)
    # Velocity-driven speed lines / short afterimage on the lunging actor.
    for a in data["actors"]:
        root,s=actor_state(data,a["id"],t)
        earlier,older=actor_state(data,a["id"],max(0,t-.055))
        vx=(root["x"]-earlier["x"])/.055
        if abs(vx)>105:
            sign=1 if vx>0 else -1
            # A short graphic trail reads direction but never substitutes for pose motion.
            for j in range(6):
                y=s.hip[1]-52+j*18
                x=root["x"]-sign*(30+j%3*8)
                length=min(45,abs(vx)*.18)
                line([(x-sign*length,y),(x,y)],"#AA805C" if a["palette"]=="amber" else "#63889D",1.1)
            if abs(vx)>200:draw_rig(a,older,earlier,ghost=True)
        draw_rig(a,s,root)
    # Physical debris fragments are sampled independently at the story time.
    for x,y,ang,r,mat in debris(data,t):
        pts=[(x+math.cos(ang+i*math.tau/4)*r,y+math.sin(ang+i*math.tau/4)*r) for i in range(4)]
        poly(pts,["#9B858A","#776576","#4E4A61"][mat])
        line([pts[0],pts[1]],"#B9A2A0",1)
    # Contact-local particles, shock arcs and single brief contrast accents.
    for i,e in enumerate(data["events"]):
        age=t-e["t"]
        if not 0<=age<.44:continue
        point,target,_=event_geometry(data,e)
        if e["kind"]=="miss":
            if age<.2:
                for j in range(3):
                    line([(point[0]-20-j*6,point[1]+j*7),(point[0]+10,point[1]+j*7)],"#A9CBD9",1.4)
            continue
        at=point if e["kind"]!="break" else (data["pillar_x"],point[1])
        if age<.22:
            r=6+age*160
            ring(at,r,"#FFE6A5" if e["kind"]=="hit" else "#C4E4E7",max(.7,3*(1-age/.22)))
        rng=random.Random(624+i)
        for j in range(18):
            a=rng.uniform(0,math.tau);speed=rng.uniform(45,185);r=speed*age+3
            x=at[0]+math.cos(a)*r;y=at[1]+math.sin(a)*r+65*age**2
            length=max(1.5,5*(1-age/.44))
            line([(x,y),(x-math.cos(a)*length,y-math.sin(a)*length)],"#FFD27D" if j%2 else "#FFE4B0",max(1,2.3*(1-age/.44)))
        # An authored impact frame accent lasting ~2 frames at 60fps. Localized,
        # not a repeated full-screen strobe.
        if age<.045:
            spikes=[]
            for j in range(20):
                a=j*math.tau/20;r=(23 if j%2==0 else 5)*(1-age/.08)
                spikes.append((at[0]+math.cos(a)*r,at[1]+math.sin(a)*r))
            poly(spikes,"#FFEBC1");ellipse(at,4.0,4.0,"#FFFFFF")
    # Broad cinematic vignette bars at natural portrait edges, not crop masks.
    edge=max(1,int(w*.012))
    d.rectangle((0,0,edge,h),fill="#121927");d.rectangle((w-edge,0,w,h),fill="#121927")
    return im
