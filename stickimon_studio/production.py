"""Single-writer, restartable episode production with immutable plans and QA."""
from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from .story import generate, preflight, digest, visual_signature
from .spec import PROFILES, validate
from .render import render, sha


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            json.dump(value,f,indent=2,allow_nan=False);f.write("\n");f.flush()
        except BaseException:
            tmp.unlink(missing_ok=True);raise
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def create_plan(directory, seed, count, start=0, archetype=None):
    directory=Path(directory)
    if type(count) is not int or not 1<=count<=500:
        raise ValueError("Count must be between 1 and 500")
    if type(start) is not int or not 0<=start<100000 or start+count>100000:
        raise ValueError("Invalid start index")
    entries=[];seen=set()
    for i in range(start,start+count):
        manifest,story=generate(seed,i,archetype)
        sig=story["visual_signature"]
        if sig in seen:raise ValueError("Duplicate visual manifest in plan")
        seen.add(sig)
        preflight(manifest)
        entries.append({"id":manifest["id"],"manifest":manifest,"story":story,"story_sha256":digest(story)})
    plan={"schema":1,"seed":seed,"start":start,"entries":entries}
    path=directory/"plan.json"
    if path.exists():
        if read(path)!=plan:raise ValueError("Plan already exists with different contents; choose another directory")
        return plan
    atomic_json(path,plan)
    return plan


def load_plan(directory):
    plan=read(Path(directory)/"plan.json")
    if not isinstance(plan,dict) or plan.get("schema")!=1 or not isinstance(plan.get("entries"),list) or not plan["entries"]:
        raise ValueError("Invalid production plan")
    ids=set();signatures=set()
    for entry in plan["entries"]:
        d=validate(entry["manifest"]);s=entry["story"];sig=visual_signature(d)
        if (entry["id"]!=d["id"] or s["id"]!=d["id"] or entry["id"] in ids or sig in signatures or
                s["visual_signature"]!=sig or s["manifest_sha256"]!=digest(d) or entry["story_sha256"]!=digest(s)):
            raise ValueError("Plan integrity or duplicate check failed")
        ids.add(entry["id"]);signatures.add(sig)
    return plan


def decoded_qa(path, manifest, profile, sheet_path):
    """Decode samples from the encoded stream, check signal, save contact sheet.

    These inexpensive checks catch frozen/blank samples, not creative quality.
    """
    _,_,fps=PROFILES[profile];n=round(manifest["duration"]*fps)
    indices=[round((n-1)*i/7) for i in range(8)]
    selection="+".join(f"eq(n,{i})" for i in indices)
    w,h=180,320
    result=subprocess.run(["ffmpeg","-v","error","-i",str(path),"-vf",
        f"select='{selection}',scale={w}:{h}","-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","pipe:1"],
        check=True,capture_output=True)
    stride=w*h*3
    if len(result.stdout)!=stride*len(indices):
        raise ValueError("Could not decode all QA samples")
    images=[Image.frombytes("RGB",(w,h),result.stdout[i:i+stride]) for i in range(0,len(result.stdout),stride)]
    brightness=[round(ImageStat.Stat(im.convert("L")).mean[0],3) for im in images]
    contrast=[round(ImageStat.Stat(im.convert("L")).stddev[0],3) for im in images]
    motion=[round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,3) for a,b in zip(images,images[1:])]
    checks={"nonblank_samples":all(8<b<247 and c>5 for b,c in zip(brightness,contrast)),
            "visible_temporal_change":sum(m>1 for m in motion)>=3}
    sheet=Image.new("RGB",(w*4,h*2))
    for i,im in enumerate(images):sheet.paste(im,((i%4)*w,(i//4)*h))
    sheet_path.parent.mkdir(parents=True,exist_ok=True)
    sheet.save(sheet_path,format="PNG")
    return {"checks":checks,"pass":all(checks.values()),"sample_frames":indices,
            "mean_luma":brightness,"luma_stddev":contrast,"adjacent_sample_rgb_delta":motion}


def run_plan(directory, profile="preview"):
    directory=Path(directory)
    if profile not in PROFILES:raise ValueError("Unknown render profile")
    plan=load_plan(directory)
    checkpoint=directory/f"queue-{profile}.json"
    # Revalidate outputs on every invocation via render's content-addressed cache.
    # No stale success is trusted and no output is overwritten by a different plan.
    state={"schema":1,"plan_sha256":digest(plan),"profile":profile,"jobs":{}}
    if checkpoint.exists():
        old=read(checkpoint)
        if old.get("plan_sha256")!=state["plan_sha256"] or old.get("profile")!=profile:
            raise ValueError("Checkpoint belongs to a different plan")
    for entry in plan["entries"]:
        ident=entry["id"];d=entry["manifest"]
        job={"status":"running","publish_ready":False}
        state["jobs"][ident]=job;atomic_json(checkpoint,state)
        try:
            preflight(d,PROFILES[profile][2])
            out,review=render(d,profile,directory/"films")
            sheet=out.parent/"contact-sheet.png"
            decoded=decoded_qa(out,d,profile,sheet)
            qa={"technical":review,"decoded":decoded,"pass":review["technical_pass"] and decoded["pass"],
                "visual_review":"pending","publish_ready":False,"film_sha256":sha(out)}
            atomic_json(out.parent/"production-qa.json",qa)
            job.update(status="review_pending" if qa["pass"] else "failed",
                       technical_pass=qa["pass"],output=str(out),contact_sheet=str(sheet),
                       qa=str(out.parent/"production-qa.json"))
        except (ValueError,OSError,RuntimeError,subprocess.SubprocessError) as exc:
            job.update(status="failed",technical_pass=False,error=str(exc))
        atomic_json(checkpoint,state)
    return state
