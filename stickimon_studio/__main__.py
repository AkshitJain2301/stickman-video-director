"""Command line interface; run from repository root."""
import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

from .spec import PROFILES, load, pilot, validate


def doctor():
    ffmpeg=shutil.which("ffmpeg")
    ffprobe=shutil.which("ffprobe")
    h264=False
    if ffmpeg:
        p=subprocess.run([ffmpeg,"-hide_banner","-encoders"],capture_output=True,text=True)
        h264=p.returncode==0 and "libx264 " in p.stdout
    upstream=Path(__file__).resolve().parent.parent/"skills"/"directing-stickman-videos"
    checks={"python":sys.version.split()[0],"python_3_11_or_newer":sys.version_info>=(3,11),
            "pillow":importlib.util.find_spec("PIL") is not None,"ffmpeg":ffmpeg,
            "ffprobe":ffprobe,"libx264":h264,"node":shutil.which("node"),
            "upstream_skill_present":(upstream/"SKILL.md").is_file(),
            "upstream_b6_runtime_present":(upstream/"assets/b6/studio/studio.py").is_file(),
            "upstream_b6_gpu_test":"not_run"}
    checks["ready_for_local_pilot"]=all([checks["python_3_11_or_newer"],checks["pillow"],ffmpeg,ffprobe,h264])
    return checks


def main(argv=None):
    p=argparse.ArgumentParser(description="STICKIMON Studio local animation engine")
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("doctor")
    init=sub.add_parser("init-pilot")
    init.add_argument("manifest",type=Path)
    action=sub.add_parser("init-action")
    action.add_argument("manifest",type=Path)
    combat=sub.add_parser("init-combat")
    combat.add_argument("manifest",type=Path)
    for name in ["validate","render"]:
        cmd=sub.add_parser(name);cmd.add_argument("manifest",type=Path)
        if name=="render":
            cmd.add_argument("--profile",choices=PROFILES,default="preview")
            cmd.add_argument("--output",type=Path,default=Path("stickimon_studio/outputs"))
    batch=sub.add_parser("batch")
    batch.add_argument("directory",type=Path)
    batch.add_argument("--profile",choices=PROFILES,default="preview")
    batch.add_argument("--output",type=Path,default=Path("stickimon_studio/outputs"))
    plan=sub.add_parser("plan",help="Generate immutable storyboards and render manifests")
    plan.add_argument("directory",type=Path)
    plan.add_argument("--seed",type=int,required=True)
    plan.add_argument("--count",type=int,default=3)
    plan.add_argument("--start",type=int,default=0)
    plan.add_argument("--archetype",choices=("crossing","comeback","duel"))
    produce=sub.add_parser("produce",help="Render a planned batch and run QA")
    produce.add_argument("directory",type=Path)
    produce.add_argument("--profile",choices=PROFILES,default="preview")
    args=p.parse_args(argv)
    try:
        if args.command=="plan":
            from .production import create_plan
            plan=create_plan(args.directory,args.seed,args.count,args.start,args.archetype)
            print(json.dumps({"plan":str(args.directory/"plan.json"),"episodes":[e["id"] for e in plan["entries"]]},indent=2))
            return 0
        if args.command=="produce":
            from .production import run_plan
            results=run_plan(args.directory,args.profile)
            print(json.dumps(results,indent=2))
            return 0 if all(j.get("technical_pass") for j in results["jobs"].values()) else 1
        if args.command=="doctor":
            r=doctor();print(json.dumps(r,indent=2));return 0 if r["ready_for_local_pilot"] else 1
        if args.command in {"init-pilot","init-action","init-combat"}:
            args.manifest.parent.mkdir(parents=True,exist_ok=True)
            with args.manifest.open("x",encoding="utf-8") as f:
                from .action import action_pilot
                from .combat import combat_pilot
                factory={"init-action":action_pilot,"init-combat":combat_pilot,"init-pilot":pilot}[args.command]
                json.dump(validate(factory()),f,indent=2);f.write("\n")
            print(args.manifest);return 0
        if args.command=="batch":
            from .render import render
            manifests=sorted(args.directory.glob("*.json"))
            if not manifests:
                raise ValueError("No episode manifests found")
            results=[]
            for manifest in manifests:
                try:
                    episode=load(manifest)
                    out,review=render(episode,args.profile,args.output)
                    results.append({"manifest":str(manifest),"output":str(out),"technical_pass":review["technical_pass"]})
                except (ValueError,OSError,RuntimeError,subprocess.SubprocessError) as exc:
                    results.append({"manifest":str(manifest),"error":str(exc),"technical_pass":False})
            print(json.dumps(results,indent=2))
            return 0 if all(r["technical_pass"] for r in results) else 1
        data=load(args.manifest)
        if args.command=="validate":
            print(f"Validated {data['id']}: {data['duration']} seconds");return 0
        from .render import render
        out,review=render(data,args.profile,args.output)
        print(json.dumps({"output":str(out),"review":review},indent=2));return 0
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Error: {exc}",file=sys.stderr);return 1


if __name__=="__main__":
    raise SystemExit(main())
