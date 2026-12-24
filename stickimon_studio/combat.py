"""Version-three cinematic combat choreography: two actors, impacts and props."""
from __future__ import annotations

import math
from dataclasses import replace
from .motion import CLIP_NAMES,root_sample,timeline_pose
from .rig import articulate,Chain,ARM,LEG
from .physics import slide,bounce,fragments,point_segment_distance

GROUND=695.
PILLAR_WIDTH=26.


def _track(values):
    return [{"t":t,"x":x,"lift":lift} for t,x,lift in values]


def _clips(values):
    return [{"start":a,"end":b,"name":n,"blend":blend} for a,b,n,blend in values]


def _camera(values):
    return [{"t":t,"x":x,"y":y,"zoom":z,"ease":"smooth"} for t,x,y,z in values]


def combat_pilot():
    return {"version":3,"id":"combat-breakthrough","title":"Breakthrough — Combat Study",
            "duration":8,"environment":"arena","audio":"silent","pillar_x":429,
            "actors":[
                {"id":"hero","facing":1,"palette":"amber",
                 "motion":_track([(0,64,0),(.6,139,0),(1.12,221,0),(1.62,249,0),(2.1,241,0),
                                  (2.75,216,0),(3.15,226,0),(3.4,252,0),(3.92,273,0),
                                  (4.4,277,0),(5.25,292,0),(6.5,338,0),(8,338,0)]),
                 "clips":_clips([(0,1.12,"run",0),(1.12,2.12,"punch",.12),(2.12,3.18,"dodge",.12),
                                 (3.18,3.40,"brace",.08),(3.40,4.40,"kick",.10),
                                 (4.40,5.25,"recover",.18),(5.25,6.50,"walk",.22),(6.50,8,"victory",.25)])},
                {"id":"rival","facing":-1,"palette":"cyan",
                 "motion":_track([(0,322,0),(1.12,322,0),(1.62,322,0),(2.12,315,0),(2.3,315,0),
                                  (2.82,300,0),(3.28,322,0),(3.92,331,0),(5.4,331,0),(6.3,331,0),(8,331,0)]),
                 "clips":_clips([(0,1.12,"idle",0),(1.12,2.12,"block",.15),(2.12,3.12,"punch",.10),
                                 (3.12,3.92,"idle",.16),(3.92,4.62,"stumble",.09),
                                 (4.62,5.4,"recover",.18),(5.4,6.50,"idle",.18),(6.50,8,"block",.25)])}
            ],
            "events":[
                {"t":1.64,"kind":"block","actor":"hero","target":"rival","limb":"near_arm","reach":15},
                {"t":2.64,"kind":"miss","actor":"rival","target":"hero","limb":"near_arm","reach":15},
                {"t":3.92,"kind":"hit","actor":"hero","target":"rival","limb":"near_leg","reach":15,
                 "vx":270,"vy":135,"deceleration":450},
                {"t":4.44,"kind":"break","actor":"rival","target":"pillar","reach":20}
            ],
            "shots":[
                {"start":0,"end":1.12,"keys":_camera([(0,200,614,1.35),(1.12,259,611,1.55)])},
                {"start":1.12,"end":2.12,"keys":_camera([(1.12,277,614,2.05),(2.12,277,610,2.12)])},
                {"start":2.12,"end":3.40,"keys":_camera([(2.12,265,617,1.93),(3.40,277,608,1.95)])},
                {"start":3.40,"end":4.44,"keys":_camera([(3.40,302,610,1.96),(3.92,310,607,2.13),(4.44,358,610,1.58)])},
                {"start":4.44,"end":5.40,"keys":_camera([(4.44,356,597,1.69),(5.40,362,612,1.81)])},
                {"start":5.40,"end":8,"keys":_camera([(5.40,350,610,1.79),(6.5,378,607,1.93),(8,378,603,2.04)])}
            ],
            "beats":[{"t":0,"description":"Two rivals face off in a ruined arena."},
                     {"t":1.64,"description":"The opening strike meets a guard."},
                     {"t":2.64,"description":"The orange fighter evades the counter."},
                     {"t":3.92,"description":"A counterkick sends the rival backwards."},
                     {"t":4.44,"description":"A brittle ruined pillar breaks into fragments."},
                     {"t":6.5,"description":"The fighters recover; the orange fighter celebrates."}]}


def actor_by_id(data,actor_id):
    return next(a for a in data["actors"] if a["id"]==actor_id)


def _mirror(s,x):
    def p(a):return (2*x-a[0],a[1])
    def c(a):return Chain(p(a.root),p(a.joint),p(a.tip),p(a.target),a.clamped)
    return replace(s,hip=p(s.hip),shoulder=p(s.shoulder),head=p(s.head),far_leg=c(s.far_leg),
                   near_leg=c(s.near_leg),far_arm=c(s.far_arm),near_arm=c(s.near_arm),gaze=-s.gaze)


def actor_state(data,actor_id,t):
    actor=actor_by_id(data,actor_id)
    root=root_sample(actor["motion"],t)
    x,lift=root["x"],root["lift"]
    # Scheduled impulses are validated against the actual rig contact first.
    for e in data["events"]:
        if e["kind"]=="hit" and e["target"]==actor_id and t>=e["t"]:
            age=t-e["t"];dx,_=slide(age,e["vx"],e["deceleration"])
            height,_=bounce(age,0,e["vy"],gravity=760,restitution=.14)
            x+=dx;lift+=height
    pose=timeline_pose(actor["clips"],t,root["x"]*actor["facing"])
    s=articulate(x,GROUND-lift,pose)
    return {"x":x,"lift":lift},s if actor["facing"]==1 else _mirror(s,x)


def event_geometry(data,event):
    t=event["t"];_,src=actor_state(data,event["actor"],t)
    if event["kind"]=="break":
        point=max((src.hip,src.shoulder),key=lambda p:p[0])
        # Pillar collision measured to the near edge of the prop, with torso radius.
        pillar=(data["pillar_x"]-PILLAR_WIDTH/2,point[1])
        return point,pillar,abs(point[0]-pillar[0])
    _,dst=actor_state(data,event["target"],t)
    point=getattr(src,event["limb"]).tip
    if event["kind"]=="block":
        segs=[(dst.near_arm.root,dst.near_arm.joint),(dst.near_arm.joint,dst.near_arm.tip),
              (dst.far_arm.root,dst.far_arm.joint),(dst.far_arm.joint,dst.far_arm.tip)]
    else:
        segs=[(dst.hip,dst.shoulder),(dst.shoulder,dst.head)]
    distance=min(point_segment_distance(point,a,b) for a,b in segs)
    return point,dst.shoulder,distance


def event_report(data):
    report=[]
    for e in data["events"]:
        _,_,d=event_geometry(data,e)
        ok=d>e["reach"] if e["kind"]=="miss" else d<=e["reach"]
        report.append({"t":e["t"],"kind":e["kind"],"distance":round(d,4),"tolerance":e["reach"],"pass":ok})
    return report


def debris(data,t):
    for i,e in enumerate(data["events"]):
        if e["kind"]=="break" and t>=e["t"]:
            age=t-e["t"]
            if age>4:continue
            for f in (fragments(data["pillar_x"],32,1103+i,14) +
                      fragments(data["pillar_x"],75,2103+i,14) +
                      fragments(data["pillar_x"],116,3103+i,14)):
                x,y,angle=f.at(age)
                yield x,GROUND-y-f.size,angle,f.size,f.material


def camera_state(data,t):
    from .spec import sample
    shot=next((s for s in data["shots"] if s["start"]<=t<s["end"]),data["shots"][-1])
    cam=sample(shot["keys"],t)
    shake_x=shake_y=0.
    for e in data["events"]:
        age=t-e["t"]
        if e["kind"]!="miss" and 0<=age<.28:
            amp={"block":3,"hit":6,"break":8}[e["kind"]]*(1-age/.28)**2
            shake_x+=math.sin(age*math.tau*24)*amp
            shake_y+=math.sin(age*math.tau*19)*amp*.5
    return {**cam,"x":cam["x"]+shake_x,"y":cam["y"]+shake_y}


def combat_report(data,fps):
    frames=round(data["duration"]*fps);max_error=0.;clamped=0;nonfinite=0;below=0;out_of_frame=0;body_out_of_frame=0;interpenetration=0
    for i in range(frames):
        t=i/fps;cam=camera_state(data,t)
        roots=[]
        for a in data["actors"]:
            root,s=actor_state(data,a["id"],t)
            roots.append(root["x"])
            for chain,lengths in ((s.far_leg,LEG),(s.near_leg,LEG),(s.far_arm,ARM),(s.near_arm,ARM)):
                max_error=max(max_error,abs(math.dist(chain.root,chain.joint)-lengths[0]),abs(math.dist(chain.joint,chain.tip)-lengths[1]))
                nonfinite+=sum(not math.isfinite(v) for p in (chain.root,chain.joint,chain.tip) for v in p)
                clamped+=int(chain.clamped)
            if max(s.far_leg.tip[1],s.near_leg.tip[1])>GROUND+1:below+=1
            px=(s.head[0]-cam["x"])*cam["zoom"]+270
            py=(s.head[1]-cam["y"])*cam["zoom"]+480
            out_of_frame+=int(not (12<=px<=528 and 12<=py<=948))
            joints=[s.head,s.hip,s.shoulder]+[p for c in (s.far_leg,s.near_leg,s.far_arm,s.near_arm) for p in (c.joint,c.tip)]
            body_out_of_frame+=int(any(not (0<=(x-cam["x"])*cam["zoom"]+270<=540 and 0<=(y-cam["y"])*cam["zoom"]+480<=960) for x,y in joints))
        interpenetration+=int(abs(roots[0]-roots[1])<24)
    contact=event_report(data)
    fragments_below=sum(1 for i in range(frames) for _,y,_,r,_ in debris(data,i/fps) if y+r>GROUND+1e-6)
    return {"frames_sampled":frames,"actor_frames":frames*len(data["actors"]),"max_bone_error":max_error,
            "clamped_targets":clamped,"nonfinite_coordinates":nonfinite,"any_foot_below_floor_actor_frames":below,
            "head_out_of_frame_actor_frames":out_of_frame,"body_joint_out_of_frame_actor_frames":body_out_of_frame,"root_overlap_frames":interpenetration,
            "fragments_below_floor":fragments_below,"contacts":contact,
            "pass":max_error<1e-5 and not any([nonfinite,below,out_of_frame,body_out_of_frame,interpenetration,fragments_below]) and all(e["pass"] for e in contact)}


def validate_combat(data):
    """Strict manifest contract; shared id/duration/audio checked by spec.validate."""
    from .spec import number
    duration=data["duration"]
    if data.get("environment")!="arena":raise ValueError("Version 3 requires the arena environment")
    number(data.get("pillar_x"),"pillar_x",380,650)
    actors=data.get("actors")
    if not isinstance(actors,list) or len(actors)!=2:raise ValueError("Exactly two actors required")
    ids=set()
    def track(keys,channels,start,end):
        if not isinstance(keys,list) or len(keys)<2:raise ValueError("Track requires at least two keys")
        ts=[]
        for k in keys:
            if not isinstance(k,dict):raise ValueError("Invalid key")
            ts.append(number(k.get("t"),"key time",start,end))
            for name,lim in channels.items():number(k.get(name),name,*lim)
            if k.get("ease","linear") not in ("linear","smooth"):raise ValueError("Unknown easing")
        if ts[0]!=start or ts[-1]!=end or any(b<=a for a,b in zip(ts,ts[1:])):raise ValueError("Track must span interval in order")
    for a in actors:
        if not isinstance(a,dict) or not isinstance(a.get("id"),str) or not a["id"] or a["id"] in ids or a["id"]=="pillar":raise ValueError("Invalid actor id")
        ids.add(a["id"])
        if a.get("facing") not in (-1,1) or isinstance(a.get("facing"),bool) or a.get("palette") not in ("amber","cyan"):raise ValueError("Invalid actor facing/palette")
        track(a.get("motion"),{"x":(-500,1000),"lift":(0,400)},0,duration)
        clips=a.get("clips")
        if not isinstance(clips,list) or not clips:raise ValueError("Actor clips required")
        previous=0.
        for i,c in enumerate(clips):
            if not isinstance(c,dict) or not isinstance(c.get("name"),str) or c["name"] not in CLIP_NAMES:raise ValueError("Invalid clip")
            start=number(c.get("start"),"clip.start",0,duration);end=number(c.get("end"),"clip.end",0,duration)
            if abs(start-previous)>1e-8 or end<=start:raise ValueError("Clips must be contiguous")
            blend=number(c.get("blend",.12),"clip.blend",0,end-start)
            if i and not blend:raise ValueError("Clip transitions require positive blend")
            previous=end
        if previous!=duration:raise ValueError("Clips must span episode")
    events=data.get("events")
    if not isinstance(events,list) or not events:raise ValueError("Events required")
    prev=-1.;broken=False
    for e in events:
        if not isinstance(e,dict) or e.get("kind") not in ("block","hit","miss","break"):raise ValueError("Invalid event kind")
        t=number(e.get("t"),"event.t",0,duration)
        if t<=prev or t==duration:raise ValueError("Events must be strictly ordered inside runtime")
        prev=t
        if not isinstance(e.get("actor"),str) or e["actor"] not in ids:raise ValueError("Unknown event actor")
        number(e.get("reach"),"event.reach",1,30)
        if e["kind"]=="break":
            if e.get("target")!="pillar" or broken:raise ValueError("Single pillar destruction supported")
            broken=True
        else:
            if not isinstance(e.get("target"),str) or e["target"] not in ids or e["target"]==e["actor"] or e.get("limb") not in ("near_arm","far_arm","near_leg","far_leg"):raise ValueError("Invalid combat target or limb")
        if e["kind"]=="hit":
            number(e.get("vx"),"hit.vx",-450,450);number(e.get("vy"),"hit.vy",0,350);number(e.get("deceleration"),"hit.deceleration",50,1000)
    shots=data.get("shots")
    if not isinstance(shots,list) or not shots:raise ValueError("Camera shots required")
    prev=0.
    for s in shots:
        if not isinstance(s,dict):raise ValueError("Shot must be object")
        start=number(s.get("start"),"shot.start",0,duration);end=number(s.get("end"),"shot.end",0,duration)
        if start!=prev or end<=start:raise ValueError("Shots must be contiguous")
        track(s.get("keys"),{"x":(-500,1000),"y":(350,760),"zoom":(.8,2.8)},start,end)
        prev=end
    if prev!=duration:raise ValueError("Shots must span episode")
    beats=data.get("beats")
    if not isinstance(beats,list) or not beats:raise ValueError("Story beats required")
    prev=-1
    for b in beats:
        if not isinstance(b,dict) or not isinstance(b.get("description"),str) or not b["description"].strip():raise ValueError("Invalid beat")
        t=number(b.get("t"),"beat.t",0,duration)
        if t<=prev:raise ValueError("Beats must be ordered")
        prev=t
    for e in event_report(data):
        if not e["pass"]:raise ValueError(f"Choreographed contact mismatch: {e}")
    return data
