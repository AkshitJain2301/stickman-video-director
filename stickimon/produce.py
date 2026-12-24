"""Create reproducible episode batches with preview sheets and a local history."""
import argparse, json, random
from pathlib import Path
from PIL import Image
from episodes import plan, make_film
from studio import render

KINDS=['duel','rescue','race','swing']

def signature(s):
    # Palette, captions and background alone never qualify as new choreography.
    if s['kind']=='race':
        return '/'.join(['race',*s['course'],str(s['finishes'].index(min(s['finishes'])))])
    return s['kind']+(':'+str(s['seed']%2) if s['kind']=='rescue' else '')

def generate(folder,count,seed,kinds):
    folder.mkdir(parents=True,exist_ok=True)
    seen={signature(json.loads(f.read_text(encoding='utf8'))) for f in folder.glob('ep-*.json')}
    r=random.Random(seed)
    result=[]
    for attempt in range(5000):
        spec=plan(kinds[attempt%len(kinds)],r.randrange(10000000))
        key=signature(spec)
        if key in seen:
            continue
        seen.add(key)
        result.append(spec)
        if len(result)==count:
            return result
    raise ValueError('No more distinct courses or stories in this selection. Reduce count or add new scenes.')

def board(s,path):
    f=make_film(s,180)
    out=Image.new('RGB',(720,640))
    times=[(a+b)/2 for a,b,_ in s['captions']]+[25.5]
    for i,t in enumerate(times):
        out.paste(f.frame(t),(180*(i%4),320*(i//4)))
    out.save(path)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=Path('renders/season'))
    p.add_argument('--count',type=int,default=4)
    p.add_argument('--seed',type=int,default=47)
    p.add_argument('--kinds',nargs='+',choices=KINDS,default=KINDS)
    p.add_argument('--music',type=Path)
    p.add_argument('--impact',type=Path)
    p.add_argument('--width',type=int,default=1080)
    p.add_argument('--plan-only',action='store_true')
    a=p.parse_args()
    if a.count<1: p.error('Count must be positive')
    for s in generate(a.folder,a.count,a.seed,a.kinds):
        path=a.folder/f"ep-{s['kind']}-{s['seed']}.json"
        with path.open('x',encoding='utf8') as out:
            json.dump(s,out,indent=2)
        board(s,path.with_suffix('.jpg'))
        print(path,flush=True)
        if not a.plan_only:
            render(path,path.with_suffix('.mp4'),a.width,a.music,a.impact)
