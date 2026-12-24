"""STICKIMON • Tide / frame-time animation renderer."""
import os, random, json, argparse, subprocess, shutil
from pathlib import Path
from math import sin, cos, pi, hypot
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor

FPS, DURATION = 60, 26
INK = '#080f22'
ROOT = Path(__file__).resolve().parent

def clamp(t):
    return max(0, min(t, 1))

def ease(t):
    t = clamp(t)
    return t**3*(10+t*(6*t-15))

def mix(a,b,u):
    return a+(b-a)*u

def ramp(t,a,b):
    return ease((t-a)/(b-a))

def joint(a,b,length,bend):
    x,y = b[0]-a[0], b[1]-a[1]
    d = max(.001,hypot(x,y))
    h = bend*max(0,length**2-d*d/4)**.5
    return a[0]+x/2-y*h/d,a[1]+y/2+x*h/d

def swing(t):
    angle = (.40+.68*ramp(t,0,18))*sin(t*pi/2)
    return 350*sin(angle),110+350*cos(angle)

def hand(t):
    if t<16.5:
        return swing(t)
    x,y = swing(16.5)
    u = clamp((t-16.5)/2)
    return mix(x,376,u), mix(y,336,u)-280*u*(1-u)

def flood(t):
    return 800-198*ramp(t,0,16)-130*ramp(t,18,22)+3*sin(4*t)

@lru_cache(None)
def face(size):
    for font in [os.getenv('STICKIMON_FONT'),'DejaVuSans-Bold.ttf','arialbd.ttf']:
        if font:
            try:
                return ImageFont.truetype(font,size)
            except OSError:
                pass
    return ImageFont.load_default(size)

def sky(w,h,seed):
    pic = Image.new('RGB',(w,h))
    d = ImageDraw.Draw(pic)
    stops = [(0,(7,14,41)),(.36,(52,85,131)),(.54,(246,150,117)),(.66,(255,211,135)),(1,(41,94,126))]
    for (a,c),(b,e) in zip(stops,stops[1:]):
        for y in range(int(h*a),int(h*b)):
            d.line((0,y,w,y),tuple(round(mix(i,j,(y/h-a)/(b-a))) for i,j in zip(c,e)))
    r = random.Random(seed)
    for _ in range(240):
        x,y = r.random()*w,r.random()*h*.4
        d.ellipse((x,y,x+r.random()*3,y+2),'#b4d6ee')
    x,y = .69*w,.51*h
    for i in range(90,0,-1):
        rad=w*i/240
        if i==90:
            glow=ImageDraw.Draw(pic,'RGBA')
        glow.ellipse((x-rad,y-rad,x+rad,y+rad),(255,200,102,4))
    rad=w*.115
    d.ellipse((x-rad,y-rad,x+rad,y+rad),'#fff3c5')
    for _ in range(65):
        x,y = r.random()*w,r.uniform(.29,.59)*h
        glow.ellipse((x-w*.2,y,x+w*.2,y+r.random()*h*.006),(255,213,170,46))
    return pic

class Film:
    def __init__(self,spec,width=1080):
        assert width>0 and width%18==0
        self.s=spec
        for key in ['hero','scarf']:
            ImageColor.getrgb(spec[key])
        last=0
        for a,b,line in spec['captions']:
            if not (last<=a<b<=DURATION and line.strip()):
                raise ValueError('Invalid or overlapping caption')
            last=b
        self.w,self.h=width,width*16//9
        self.bg=sky(self.w,self.h,spec['seed'])

    def frame(self,t):
        r=random.Random(self.s['seed'])
        pic=self.bg.copy()
        d=ImageDraw.Draw(pic)
        k=self.w/540
        hx,hy=hand(t)
        pull=ramp(t,20,22.7)
        land=ramp(t,21.55,22.65)
        zoom=1.02+.46*ramp(t,3,5)-.46*ramp(t,5,7)+.48*ramp(t,8,9)-.48*ramp(t,9,11)
        zoom+=.55*ramp(t,14,15)-.65*ramp(t,15,16.6)+.87*ramp(t,17,19)-.72*ramp(t,21,25)
        z=k*zoom
        kick=max(0,1-abs(t-18.5)*4)
        cx=hx*.69+86+85*pull
        cx=min(cx,hx+190/zoom-45)  # keep the trailing silhouette inside the portrait frame
        cy=hy+45-58*pull+kick*6*cos(t*85)
        if 11.4<=t<13:
            cx,cy,z=10,125,k*(3.8+.35*(t-11.4))
        def pt(x,y):
            return ((x-cx)*z+self.w/2,(y-cy)*z+self.h/2)
        def line(points,c,w):
            d.line([pt(*p) for p in points],c,max(1,round(w*z)),joint='curve')
        def poly(points,c):
            d.polygon([pt(*p) for p in points],c)
        def dot(x,y,rad,c):
            a,b=pt(x,y)
            s=rad*z
            d.ellipse((a-s,b-s,a+s,b+s),c)
        # Successive mountain ridges move at distinct fractions of camera speed.
        for j,color in enumerate(['#99627a','#57476a','#283961','#122744']):
            base=self.h*(.55+j*.065)-(cy-400)*k*.16*j
            dx=cx*k*(j+1)*.095
            ridge=[]
            for i in range(-12,26):
                y=base-self.h*r.uniform(.01,.135)
                for m in range(8):
                    if m==0:
                        x=i*self.w/12-dx
                        if i==-12:
                            prev=y
                    ridge.append((x+m*self.w/96,mix(prev,y,m/8)+r.uniform(-6,6)*k))
                prev=y
            d.polygon(ridge+[(2*self.w,2*self.h),(-self.w,2*self.h)],color)
        # Broken basalt and a summit beacon.
        for x,top in [(376,336),(-800,295)]:
            edge=x if x>0 else -390
            sign=1 if x>0 else -1
            poly([(edge,top),(edge+sign*810,top),(edge+sign*810,1280),(edge,1280)],INK)
            for i in range(18):
                a=edge+sign*i*40
                b=top+(0 if i<5 else r.randint(-30,12))
                poly([(a,b),(a+sign*40,b),(a+sign*33,b+r.randint(40,420)),(a+sign*6,b+66)],r.choice(['#263651','#192846','#344260']))
                line([(a,b),(a+sign*39,b)],'#ffb678',3)
        line([(510,336),(510,246)],INK,5)
        poly([(510,246),(559,253+5*sin(t*5)),(510,268)],self.s['scarf'])
        # Rope frays at the anchor and snaps on release.
        if t<16.5:
            line([(0,-480),(0,110),(hx,hy)],INK,6)
            line([(2,-480),(2,110),(hx+2,hy)],'#efb975',2)
            for j in range(1+int(t/3)):
                line([(0,110),(j*3-8,99+j*4)],'#ffe7a8',2)
        else:
            v=t-16.5
            x,y=swing(16.5)
            line([(0,-480),(0,110-200*v)],INK,5)
            line([(v*110,110+210*v*v),(x+110*v,y+210*v*v)],'#ebaa5e',4)
        if 11.4<=t<13:
            for j in range(9):
                a=(t-11.4-j*.12)
                if a>0:
                    line([(j*4-20,110+a*90),(j*4-17,113+a*90)],'#ffbd62',1)
        # Rolling foam and moving reflections
        water=flood(t)
        for j,col in enumerate(['#5ac9d4','#15839e','#0a506d','#092948']):
            wave=[(x,water+j*15+9*sin(x*.034+t*3+j)+4*cos(.068*x-t*5)) for x in range(-850,1001,6)]
            poly(wave+[(1000,1400),(-850,1400)],col)
            line(wave,'#caf9ef' if not j else '#3ba6b8',2)
        for i in range(270):
            a,b=r.randint(-800,960)+15*sin(i+t*3),water+r.randint(20,460)
            line([(a,b),(a+r.randint(3,45),b)],r.choice(['#195576','#36869a','#86bcc4']),1)
        # Pendulum momentum, tuck, catch, pull-up and stand.
        vx=(hand(t+.01)[0]-hand(t-.01)[0])*50
        lean=-.00065*vx+.12*sin(t*3)*(1-pull)
        tuck=.5+.5*sin(t*pi-.5)
        hip=(hx-26+44*lean+85*land,hy+68-7*tuck*(1-pull)-119*pull)
        x,y=hip
        neck=(x-24*lean+13*sin(pull*pi),y-36+2*sin(4*t))
        nx,ny=neck
        gold=self.s['hero']
        def limb(a,b,L,side,c):
            m=joint(a,b,L,side)
            for color,w in [(INK,13),(c,8)]:
                line([a,m,b],color,w)
                for u in (a,m,b):
                    dot(*u,w/2,color)
        # Wind-blown scarf
        tail=[(nx-i*6,ny+sin(i*.64-t*9)*i*.62-i*.65) for i in range(12)]
        line(tail,self.s['scarf'],7)
        for side,c in [(-1,'#cb6a25'),(1,gold)]:
            foot=(mix(x+side*17+lean*32,435+side*17,land),mix(y+46-15*tuck+side*7*sin(4*t),330,land))
            if t>18.4 and land<1:
                step=ramp(t,21.05 if side==1 else 21.42,22.35 if side==1 else 22.65)
                fy=foot[1]-sin(step*pi)*24
                fx=x+side*17
                foot=(min(fx,362) if fy>331 else fx,fy)
            limb(hip,foot,27,-1,c)
            line([foot,(foot[0]+8,foot[1])],INK,8)
        line([hip,neck],INK,17)
        line([hip,neck],gold,11)
        for side,c in [(-1,'#d07a25'),(1,gold)]:
            rest=ramp(t,20.82,21.75)
            target=(mix(hx+side*4,nx+side*19,rest),mix(hy+side*3,ny+33,rest))
            limb(neck,target,22,side,c)
        dot(nx+3,ny-18,18,INK)
        dot(nx+3,ny-18,15,gold)
        dot(nx+12,ny-19,3,INK)
        line([(nx+7,ny-25),(nx+15,ny-23)],INK,2)
        line([(nx-6,ny-2),(nx+8,ny-2)],self.s['scarf'],7)
        for start,ax,ay in [(16.5,0,110),(18.5,376,336),(22.6,435,334)]:
            u=t-start
            if 0<=u<.8:
                for i in range(30):
                    dot(ax+r.uniform(-120,120)*u,ay-r.uniform(25,170)*u+210*u*u,3*(1-u/.8),'#ffdf98')
        r.seed(123)
        # Slanted rain retreats at the summit.
        for i in range(150):
            a=(r.random()*540-125*t-cx*.12)%560
            b=(r.random()*960+t*510-cy*.16)%980
            length=(1-ramp(t,20,24))*r.uniform(3,19)
            if length:
                d.line((a*k,b*k,(a-length*.26)*k,(b+length)*k),'#9cb5c9',max(1,int(k*.58)))
        def title(txt,pos,size,color):
            f=face(round(size*k))
            if d.textlength(txt,font=f)>self.w*.88:
                f=face(max(1,int(size*k*self.w*.88/d.textlength(txt,font=f))))
            d.text((self.w/2,pos*k),txt,font=f,fill=color,stroke_width=round(2*k),stroke_fill=INK,anchor='mm')
        title('S T I C K I M O N',83,13,'#ffca73')
        for a,b,txt in self.s['captions']:
            if a<=t<b:
                title(txt,156,37,'#fff5de')
        return pic

def render(path,output,width,music=None,impact=None):
    from episodes import make_film
    from soundtrack import mux
    film=make_film(json.loads(path.read_text(encoding='utf8')),width)
    tmp=output.with_suffix('.partial.mp4')
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s',f'{width}x{film.h}','-r',str(FPS),'-i','pipe:0','-c:v','libx264',
             '-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for i in range(DURATION*FPS):
            proc.stdin.write(film.frame(i/FPS).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Encoding failed')
    if music or impact:
        mixed=output.with_suffix('.mixed.mp4')
        mux(tmp,mixed,film.s.get('hits',[16.5,18.5,22.6]),music,impact)
        mixed.replace(tmp)
    verify(tmp,width)
    tmp.replace(output)

def verify(movie,width):
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_streams','-of','json',str(movie)])
    stream=json.loads(raw)['streams'][0]
    if (stream['width'],stream['height'],stream['avg_frame_rate'],int(stream['nb_frames'])) != (
            width,width*16//9,f'{FPS}/1',FPS*DURATION):
        raise ValueError('Wrong output format')
    frames=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(movie),
        '-vf','scale=54:96','-pix_fmt','gray','-f','rawvideo','-'])
    previous=None
    count=54*96
    if len(frames)!=count*FPS*DURATION:
        raise ValueError('Incomplete decode')
    for i in range(0,len(frames),count):
        frame=frames[i:i+count]
        if frame==previous or max(frame)-min(frame)<25:
            raise ValueError(f'Frozen or blank frame at {i//count}')
        previous=frame
    print(movie, 'verified',FPS*DURATION,'frames')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('episodes',nargs='*',type=Path,default=[ROOT/'swing.json'])
    parser.add_argument('--width',type=int,default=1080)
    parser.add_argument('--out',type=Path,default=Path('renders'))
    parser.add_argument('--music',type=Path)
    parser.add_argument('--impact',type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for path in args.episodes:
        render(path,args.out/(path.stem+'.mp4'),args.width,args.music,args.impact)
