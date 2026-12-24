"""Deterministic, silent procedural pilot renderer; no external media or API."""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from . import __version__
from .spec import PROFILES, sample, validate


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def draw_background(w, h):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line((0,y,w,y), fill=(int(13+12*t), int(19+14*t), int(33+19*t)))
    return img


def frame(data, t, size, background=None):
    if data.get("version")==3:
        from .combat_render import frame as combat_frame
        return combat_frame(data,t,size,background)
    if data.get("version")==2:
        from .action_render import frame as action_frame
        return action_frame(data,t,size,background)
    w,h = size
    img = (background or draw_background(w,h)).copy()
    d = ImageDraw.Draw(img)
    cam = sample(data["camera"], t)
    z = cam["zoom"] * w/540
    def pt(x,y,parallax=1):
        return ((x - 270 - (cam["x"]-270)*parallax)*z+w/2,
                (y - 540)*z+h*540/960)
    def poly_points(points, parallax=1):
        return [pt(x,y,parallax) for x,y in points]
    def line(points, color, width, parallax=1):
        d.line(poly_points(points,parallax), fill=color, width=max(1,round(width*z)), joint="curve")
    def oval(x,y,rx,ry,color):
        a,b=pt(x-rx,y-ry),pt(x+rx,y+ry)
        d.ellipse((*a,*b), fill=color)
    # Layered distant cliffs, ravine walls and foreground platforms.
    d.polygon(poly_points([(-500,625),(-200,455),(-30,495),(100,370),(240,480),(360,400),(590,490),(850,375),(1100,625),(1100,1200),(-500,1200)],.22),fill="#233044")
    d.polygon(poly_points([(-500,690),(-150,575),(0,590),(130,500),(230,600),(385,510),(500,570),(700,470),(1000,690),(1000,1200),(-500,1200)],.48),fill="#303D4E")
    ground=680
    for left,right in [(-500,250),(345,1200)]:
        d.polygon(poly_points([(left,ground),(right,ground),(right-8,ground+38),(right+15,ground+125),(right,1200),(left,1200)]),fill="#121923")
        d.polygon(poly_points([(left,ground),(right,ground),(right-3,ground+6),(left,ground+6)]),fill="#5D6F76")
        for xx in range(int(left)+12,int(right),38):
            line([(xx,ground+12),(xx-15,ground+42),(xx-7,ground+75)],"#293640",2)
    m=sample(data["motion"],t)
    x=m["x"]; y=ground-m["lift"]
    pose=m["pose"]
    phase=t*math.tau*2.4
    if pose=="run":
        swing=math.sin(phase)
        foot1=(19*swing,0 if swing<0 else -12*swing)
        foot2=(-19*swing,0 if swing>0 else 12*swing)
        hand1=(-22*swing,-65+4*math.cos(phase))
        hand2=(22*swing,-65-4*math.cos(phase))
        crouch=3+2*math.cos(phase*2); lean=7
    elif pose=="anticipate":
        foot1=(-16,0);foot2=(13,0);hand1=(-28,-51);hand2=(1,-45);crouch=12;lean=10
    elif pose=="jump":
        foot1=(-14,-16);foot2=(22,-10);hand1=(-31,-83);hand2=(30,-66);crouch=5;lean=12
    elif pose=="land":
        foot1=(-17,0);foot2=(12,0);hand1=(-22,-52);hand2=(29,-52);crouch=13;lean=9
    elif pose=="victory":
        foot1=(-14,0);foot2=(14,0);hand1=(-34,-112);hand2=(34,-112);crouch=0;lean=0
    else:
        foot1=(-12,0);foot2=(12,0);hand1=(-22,-45);hand2=(22,-45);crouch=0;lean=0
    hip=(x,y-51+crouch)
    shoulder=(x+lean,y-79+crouch)
    head=(shoulder[0]+2,shoulder[1]-18)
    def target(v): return (x+v[0],y+v[1])
    def limb(a,b,l1,l2,bend,col):
        # Reachable two-bone IK; clamp only tiny pilot rig target excursions.
        dx,dy=b[0]-a[0],b[1]-a[1]; dist=max(.01,math.hypot(dx,dy))
        reach=max(abs(l1-l2)+.01,min(l1+l2-.01,dist))
        ux,uy=dx/dist,dy/dist
        along=(l1*l1-l2*l2+reach*reach)/(2*reach)
        off=math.sqrt(max(0,l1*l1-along*along))*bend
        knee=(a[0]+ux*along-uy*off,a[1]+uy*along+ux*off)
        tip=(a[0]+ux*reach,a[1]+uy*reach)
        line([a,knee,tip],col,6)
        oval(*tip,3,3,col)
    if (x<=250 or x>=345):
        oval(x,ground+4,24*(1-m["lift"]/180),4,"#0A111A")
    # World-space dust at takeoff / landing, driven by real episode time.
    for event,ex in [(1.8,232),(3.0,386)]:
        age=t-event
        if 0<=age<.45:
            for i in range(9):
                u=(i-4)*11
                oval(ex+u*age*3,ground-5-(i%3+1)*age*33,1.5,1.5,"#B68B62")
    limb(hip,target(foot1),27,27,-1,"#BC531D")
    limb(shoulder,target(hand1),20,20,1,"#BC531D")
    line([hip,shoulder],"#FF902D",9)
    limb(hip,target(foot2),27,27,1,"#FF902D")
    limb(shoulder,target(hand2),20,20,-1,"#FF902D")
    oval(*head,12,12,"#FF902D")
    oval(head[0]+4,head[1]-1,2.4,1.7,"#33251E")
    return img


def probe(path):
    result=subprocess.run(["ffprobe","-v","error","-count_frames","-show_streams","-show_format","-of","json",str(path)],check=True,capture_output=True,text=True)
    return json.loads(result.stdout)


def technical_review(path, data, profile):
    from fractions import Fraction
    width,height,fps=PROFILES[profile]
    meta=probe(path)
    streams=meta.get("streams",[])
    video=[s for s in streams if s["codec_type"]=="video"]
    if len(video)!=1:
        raise ValueError("Expected one video stream")
    v=video[0]
    expected=round(data["duration"]*fps)
    checks={
        "codec_h264":v.get("codec_name")=="h264",
        "dimensions":(v.get("width"),v.get("height"))==(width,height),
        "fps":Fraction(v.get("avg_frame_rate","0/1"))==fps,
        "frame_count":int(v.get("nb_read_frames",0))==expected,
        "duration":abs(float(meta["format"]["duration"])-data["duration"])<=1/fps+.01,
        "silent_test":not any(s["codec_type"]=="audio" for s in streams),
        "pixel_format":v.get("pix_fmt")=="yuv420p"
    }
    result={"technical":checks,"technical_pass":all(checks.values()),"visual_review":"pending",
            "audio_review":"not_applicable_silent_test","publish_ready":False,
            "frames":expected,"sha256":sha(path),"profile":profile}
    if data.get("version")==2:
        from .action import rig_report
        result["rig"]=rig_report(data,fps)
        result["technical_pass"] = result["technical_pass"] and result["rig"]["pass"]
    if data.get("version")==3:
        from .combat import combat_report
        result["combat"]=combat_report(data,fps)
        result["technical_pass"] = result["technical_pass"] and result["combat"]["pass"]
    return result


def render(data, profile, output_root):
    validate(data)
    width,height,fps=PROFILES[profile]
    # Include code and manifest hashes; new source creates a new cache location.
    fingerprint=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":")).encode()
        +b"".join(p.read_bytes() for p in sorted(Path(__file__).parent.glob("*.py")))+profile.encode()+__version__.encode()).hexdigest()
    directory=Path(output_root)/data["id"]/fingerprint[:16]
    directory.mkdir(parents=True,exist_ok=True)
    out=directory/"film.mp4"
    report=directory/"review.json"
    if out.exists():
        review=technical_review(out,data,profile)
        if not review["technical_pass"]:
            raise RuntimeError("Existing cached output failed its technical checks")
        review["fingerprint"]=fingerprint
        report.write_text(json.dumps(review,indent=2)+"\n",encoding="utf-8")
        return out,review
    if data.get("version")==3:
        from .combat_render import background as combat_background
        bg=combat_background(width,height)
    elif data.get("version")==2:
        from .action_render import background as action_background
        bg=action_background(width,height)
    else:
        bg=draw_background(width,height)
    temp=directory/"film.partial.mp4"
    count=round(data["duration"]*fps)
    command=["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-n",
             "-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{height}","-r",str(fps),"-i","pipe:0",
             "-an","-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p",
             "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",str(temp)]
    if temp.exists():
        raise RuntimeError("Incomplete prior render: inspect and remove film.partial.mp4 before retrying")
    process=subprocess.Popen(command,stdin=subprocess.PIPE)
    try:
        for i in range(count):
            process.stdin.write(frame(data,i/fps,(width,height),bg).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("FFmpeg encoding failed")
        review=technical_review(temp,data,profile)
        if not review["technical_pass"]:
            raise RuntimeError(f"Technical review failed: {review}")
        temp.replace(out)
        review["fingerprint"]=fingerprint
        report.write_text(json.dumps(review,indent=2)+"\n",encoding="utf-8")
        return out,review
    except BaseException:
        if process.poll() is None:
            process.kill()
            process.wait()
        if temp.exists():
            temp.unlink()
        raise
