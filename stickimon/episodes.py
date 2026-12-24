"""Seeded story plans and portrait action scenes."""
from math import sin, cos, pi, hypot
import json, random
from PIL import Image, ImageDraw, ImageColor
from studio import ROOT, Film, face, joint, mix, ramp, clamp, INK

STORIES = {
 'duel': [
 ('Read the Strike', ['HE NEVER MISSES.', 'DOWN AGAIN.', 'SAME MOVE. SAME RESULT.', 'WATCH HIS SHOULDER.', 'WAIT FOR IT.', 'NOW.', 'LEARN FROM EVERY HIT.']),
 ('The Open Guard', ['TOO FAST TO BEAT?', 'HE KNOWS MY GUARD.', 'HE KNOWS IT AGAIN.', 'CHANGE THE RHYTHM.', 'LET HIM COMMIT.', 'COUNTER!', 'ADAPT OR REPEAT.'])],
 'rescue': [
 ('The Last Lift', ['TWO LIFTS. ONE EXIT.', 'THE FLOOR IS MELTING.', 'THE CABLE SNAPPED.', 'I CAN STILL REACH YOU.', 'JUMP!', 'PULL TOGETHER.', 'WE BOTH MAKE IT.']),
 ('Leave No One', ['THE SHAFT IS FLOODING.', 'KEEP CLIMBING!', 'MY LIFT IS GONE.', 'TAKE MY HAND.', 'TRUST ME.', 'ALMOST THERE.', 'NO ONE LEFT BELOW.'])]}
TIMES=[0,3.4,7.6,11.5,15.1,18.7,22.5,26]
PAIRS=[('#42f2eb','#ff5469'),('#ffc44d','#86adff'),('#a4fa68','#ff88cd')]

def plan(kind,seed):
    if kind=='race': return race_plan(seed)
    if kind=='swing':
        obj=json.loads((ROOT/'swing.json').read_text())
        obj.update(seed=seed,title='One More Swing',kind=kind,hits=[16.5,18.5,22.6])
        return obj
    title,words=STORIES[kind][seed%2]
    hero,other=PAIRS[(seed//2)%3]
    hits=[3,7.3,16.7,19.2] if kind=='duel' else [7.5,17.4,21]
    return dict(kind=kind,title=title,seed=seed,hero=hero,scarf=other,hits=hits,
                captions=[[a,b-.2,w] for a,b,w in zip(TIMES,TIMES[1:],words)])

def make_film(spec,width):
    if spec.get('kind')=='race': return Race(spec,width)
    if spec.get('kind','swing')=='swing':
        return Film(spec,width)
    if spec['kind'] not in STORIES:
        raise ValueError('Unknown scene')
    return Stage(spec,width)

def scenery(w,h,duel,seed):
    rng=random.Random(seed)
    bg=Image.new('RGB',(w,h))
    d=ImageDraw.Draw(bg)
    k=w/540
    for y in range(h):
        v=y/h
        glow=max(0,1-abs(v-.54)*2)**2
        d.line((0,y,w,y),tuple(int(8+i*glow) for i in ((115,50,169) if duel else (31,92,108))))
    if duel:
        for i in range(110,0,-1):
            rad=i*k*1.42
            d.ellipse((w/2-rad,h*.408-rad,w/2+rad,h*.408+rad),(255,206-i,122))
        for i in range(8):
            y=h*.414+i*14*k
            d.rectangle((0,y,w,y+k*(2+i)),(117,51,144))
        for j,c in enumerate(['#513175','#281e51','#141431']):
            x=-20
            while x<540:
                width=rng.randint(20,64)
                top=rng.randint(240,470)+j*58+100*sin(pi*x/540)
                d.rectangle((x*k,top*k,(x+width)*k,h),c)
                for a in range(x+3,x+width-3,8):
                    for b in range(int(top)+7,650,14):
                        if rng.random()<.22:
                            d.rectangle((a*k,b*k,(a+3)*k,(b+6)*k),rng.choice(['#db8298','#8969bd']))
                x+=width
        d.rectangle((0,636*k,w,h),'#10112a')
        for i in range(-7,8):
            d.line((270*k,510*k,(270+i*162)*k,h),'#3e2b62',max(1,int(k)))
        for y in (636,647,668,703,758,838,950):
            d.line((0,y*k,w,y*k),'#603475',int(k*2))
        d.rectangle((0,634*k,w,638*k),'#fa8ba4')
    else:
        for i in range(4):
            x=[18,72,468,522][i]*k
            d.line((x,0,x,h),'#0a1d2b',int(24*k))
            d.line((x,0,x,h),'#447586',int(3*k))
        for y in range(0,960,100):
            for x in (0,416):
                d.line((x*k,y*k,(x+124)*k,(y+98)*k),'#142a3d',int(k*17))
                d.rectangle((x*k,y*k,(x+124)*k,(y+6)*k),'#497487')
        for i in range(280):
            x,y=rng.randrange(w),rng.randrange(h)
            d.ellipse((x,y,x+2,y+2),'#8eabb1')
    return bg

class Stage(Film):
    def __init__(self,spec,width):
        super().__init__(spec,width)
        self.duel=spec['kind']=='duel'
        self.bg=scenery(self.w,self.h,self.duel,spec['seed'])

    def frame(self,t):
        self.t=t
        im=self.bg.copy()
        self.d=ImageDraw.Draw(im)
        self.k=self.w/540
        self.shake=sum(max(0,1-abs(t-u)*5)*sin(105*(t-u))*7 for u in self.s['hits'])
        if self.duel:
            self.fight()
        else:
            self.lift()
        for u in self.s['hits']:
            if 0<t-u<.075:
                im=Image.blend(im,Image.new('RGB',im.size,'#ffe0ac'),.24*(1-(t-u)/.075))
        self.d=ImageDraw.Draw(im)
        self.shake=0
        self.label(270,78,'S T I C K I M O N',14,'#95c9df')
        for a,b,line in self.s['captions']:
            if a<=t<b:
                self.label(270,148,line,35,'#fff9e6')
        return im

    def p(self,x,y):
        return ((x+self.shake)*self.k,y*self.k)

    def line(self,points,c,w):
        self.d.line([self.p(*p) for p in points],c,max(1,round(w*self.k)),joint='curve')

    def circle(self,x,y,r,c):
        self.d.ellipse([self.p(x-r,y-r),self.p(x+r,y+r)],c)

    def label(self,x,y,s,size,c):
        font=face(round(size*self.k))
        width=self.d.textlength(s,font)
        if width>self.w*.9:
            font=face(max(1,int(size*self.k*self.w*.9/width)))
        self.d.text(self.p(x,y),s,font=font,fill=c,anchor='mm',stroke_width=round(2*self.k),stroke_fill=INK)

    def burst(self,x,y,u):
        dt=self.t-u
        if not 0<=dt<.62:
            return
        r=random.Random(int(100*u))
        for i in range(36):
            a=r.random()*2*pi
            speed=r.uniform(90,420)
            def pos(q):
                return x+cos(a)*speed*q,y+sin(a)*speed*q+280*q*q
            self.line([pos(max(0,dt-.045)),pos(dt)],'#ffe995' if i%2 else '#fffaf0',4-6*dt)
        radius=(12+dt*175)*self.k
        a,b=self.p(x,y)
        self.d.ellipse((a-radius,b-radius,a+radius,b+radius),outline='#fff6bc',width=max(1,int(self.k*(4-6*dt))))

    def actor(self,x,y,f,c,pose=0,duck=0,reach=None,lift=0):
        t=self.t
        stance=25+10*abs(pose)
        hip=(x,y-64+duck*32+2*sin(t*6))
        neck=(x+f*(9+pose*18),hip[1]-47+duck*18)
        def limb(a,b,length,bend,color):
            m=joint(a,b,length,bend)
            for col,w in [(INK,17),(color,10)]:
                self.line([a,m,b],col,w)
                for p in [a,m,b]:
                    self.circle(*p,w/2,col)
        for j in (-1,1):
            foot=(x+j*stance,y-6-lift*(1+j*f)*.5)
            limb(hip,foot,36,-f,c)
            self.line([foot,(foot[0]+f*10,foot[1])],c,8)
        self.line([hip,neck],INK,21)
        self.line([hip,neck],c,13)
        a,b=neck
        limb(neck,(a+f*19,b+7-14*pose),30,f,c)
        target=reach or (a+f*(34+25*pose),b-14+5*sin(t*4))
        limb(neck,target,31,f,c)
        self.circle(*target,8,c)
        self.circle(a,b-24,24,INK)
        self.circle(a,b-24,20,c)
        self.line([(a+f*5,b-31),(a+f*17,b-28)],INK,4)
        self.line([(a-f*i*6,b-4+sin(t*8-i*.56)*i*.58) for i in range(10)],'#fff2d4',5)
        return a,b-24

    def fight(self):
        t=self.t
        hero,enemy=self.s['hero'],self.s['scarf']
        self.label(270,227,'MIDNIGHT   /   ROOFTOP',14,'#f1abb7')
        def pulse(u):
            return ramp(t,u-.48,u)-ramp(t,u,u+.56)
        attack=sum(pulse(u) for u in (3,7.3,16.7))
        recoil=sum(ramp(t,u,u+.38)-ramp(t,u+.85,u+2.25) for u in (3,7.3))
        counter=pulse(19.2)
        dodge=ramp(t,16.06,16.55)-ramp(t,17,17.7)
        defeat=ramp(t,19.2,19.72)
        walk=sin(t*3)*6
        left=158+walk-63*recoil+93*counter-41*dodge
        right=375-walk-98*attack+62*defeat
        for i in range(42):
            y=420+i*6
            x=(i*83+t*180)%640-50
            self.line([(x,y),(x+5+55*(attack+counter),y)],'#c577af',1)
        for x,c in [(left,hero),(right,enemy)]:
            self.d.ellipse([self.p(x-60,630),self.p(x+60,646)],INK)
            for j in range(8):
                a=x+sin(t*6+j)*10
                self.line([(a-25+j*2,652+j*7),(a+25-j*2,652+j*7)],c,1)
        self.actor(left,636,1,hero,counter-recoil,clamp(recoil+dodge))
        self.actor(right,636-55*sin(pi*defeat),-1,enemy,attack-defeat,defeat)
        for u in (3,7.3):
            self.burst(186,510,u)
        self.burst(339,514,19.2)
        if 11.5<t<15:
            self.line([(right-12,513),(right-44,458),(right-80,458)],'#fff7c2',2)
            self.circle(right-12,513,5,'#fff7c2')
        if 16.45<t<17.38:
            self.label(260,400,'MISS',24,hero)

    def lift(self):
        t=self.t
        c,e=self.s['hero'],self.s['scarf']
        lava=self.s['seed']%2==0
        climb=ramp(t,0,8)
        pull=ramp(t,17.4,21)
        a=706-194*climb-127*ramp(t,21,25)
        b=706-194*climb+142*ramp(t,7.5,10)
        y=b-92*ramp(t,10,15)
        self.label(270,226,'S H A F T    0 7',16,'#9ddcde')
        for x,h in [(172,a),(382,b+470*ramp(t,16,18.6))]:
            if x<300 or t<7.5:
                self.line([(x-82,0),(x-82,h)],'#aecdcb',4)
            else:
                self.line([(x-82,0),(x-82,505-100*ramp(t,7.5,8.4))],'#aecdcb',4)
            self.line([(x-92,h+8),(x+92,h+8)],INK,20)
            self.line([(x-92,h),(x+92,h)],'#82b4bf',5)
            for j in range(-80,85,20):
                self.line([(x+j,h+14),(x+j+8,h+5)],'#ffab46',6)
        # A maintenance ledge unfolds to let the stranded climber take off.
        rail=ramp(t,9.6,10.7)*(1-ramp(t,15.9,16.5))
        self.line([(480,y+6),(480-180*rail,y+6)],'#94bfc9',9)
        leap=ramp(t,15.8,17.4)
        x=382-88*leap-64*pull
        foot=mix(y,577,leap)-42*sin(pi*leap)-65*pull+(a-512)*ramp(t,20,21)
        assist=ramp(t,12,15)-ramp(t,20.4,21.65)
        grip=(235,439+14*leap-39*pull)
        def reach(p,q,u):
            return tuple(mix(i,j,u) for i,j in zip(p,q))
        self.actor(159,a,1,c,.6*assist,assist*.75,reach((193,a-112),grip,assist))
        hold=ramp(t,16.95,17.4)-ramp(t,20.45,21.65)
        self.actor(x,foot,-1,e,hold*.5,0,reach((x-38,foot-112),grip,hold),18*sin(pi*leap))
        for x0,y0,u in [(300,505,7.5),(241,459,17.4),(230,512,21)]:
            self.burst(x0,y0,u)
        top=870-270*ramp(t,4,19)-65*ramp(t,21,25)
        colors=['#fff28c','#ff862c','#bb372b','#631d39'] if lava else ['#a1ffff','#22cadd','#147197','#103757']
        for i,color in enumerate(colors):
            edge=[self.p(j,top+14*i+7*sin(j*.04+t*4+i)) for j in range(-10,560,6)]
            self.d.polygon(edge+[self.p(560,970),self.p(-10,970)],color)
        for j in range(64):
            self.circle((j*163+t*12)%540,top+70-(t*80+j*137)%210,1+j%3,colors[j%2])

TRAITS=('FOCUS','POWER','AGILITY','GRIT')
COLORS=('#55e5fe','#ff536d','#ffcb38','#97ed80')
TRAPS=('LASER','WALL','GAP','HEADWIND')
LESSONS=('WATCH THE TIMING.','BREAK THROUGH.','STAY LIGHT.','KEEP MOVING.')

def race_plan(seed):
    rng=random.Random(seed)
    course=rng.sample(TRAPS,3)
    times=[]
    for lane in range(4):
        clock=0
        splits=[]
        for trap in course:
            skill=TRAPS.index(trap)
            delay=.08 if lane==skill else rng.uniform(.48,1.55)
            clock+=4.25
            splits.append([clock,clock+delay])
            clock+=delay
        times.append(splits)
    finishes=[s[-1][1]+4.25 for s in times]
    champ=min(range(4),key=finishes.__getitem__)
    lines=['WHO CLEARS THE GAUNTLET?',*course,'FINAL STRETCH',TRAITS[champ]+' WINS',LESSONS[champ]]
    marks=[0,3.2,7.9,12.7,16.9,round(max(17.6,finishes[champ]),3),22.2,26]
    return dict(kind='race',title='The Gauntlet',seed=seed,hero=COLORS[0],scarf=COLORS[1],
                course=course,splits=times,finishes=finishes,hits=[4.25,9.3,14.5,finishes[champ]],
                captions=[[a,b-.1,s] for a,b,s in zip(marks,marks[1:],lines)])

def distance(splits,t):
    elapsed=t-sum(max(0,min(t,b)-a) for a,b in splits)
    return clamp(elapsed/17)*4

class Race(Stage):
    def __init__(self,spec,width):
        Film.__init__(self,spec,width)
        self.bg=Image.new('RGB',(self.w,self.h),'#091123')
        self.duel=True

    def fight(self):
        t=self.t
        palette=[self.s['hero'],self.s['scarf'],*COLORS[2:]]
        rank=sorted(range(4),key=self.s['finishes'].__getitem__)
        for j in range(55):
            self.circle((t*63+j*137)%540,15+(j*19)%45,1.6,"#69cde3")
        for i,splits in enumerate(self.s['splits']):
            c=palette[i]
            y=326+i*177
            travel=distance(splits,t)
            x=86+travel*75
            self.line([(0,y-65),(540,y-65)],'#111f38',151)
            self.line([(0,y),(540,y)],'#526283',3)
            self.label(87,y-121,TRAITS[i],19,c)
            self.label(457,y-121,f'{int(travel*25)}%',15,'#e2ebff')
            for n in range(12):
                a=(n*48-travel*525)%576-20
                self.line([(a,y+8),(a+20,y+8)],'#526283',3)
            jump=0
            wait=False
            for j,(a,b) in enumerate(splits):
                trap=self.s['course'][j]
                p=x+25+(j+1-travel)*525
                if not -60<p<600:
                    continue
                if a<=t<=b:
                    wait=True
                if abs(t-b)<.68 and t>=a-.13:
                    jump=42*sin(pi*clamp((t-b+.13)/.81))
                if trap=='GAP':
                    self.line([(p-8,y),(p+39,y)],'#080c17',15)
                elif trap=='WALL':
                    self.line([(p,y),(p,y-46*(1-ramp(t,b,b+.16)))],'#fd9168',14)
                elif trap=='LASER':
                    self.line([(p,y),(p,y-82*(1-ramp(t,b-.1,b)))],'#ff477f',5)
                else:
                    for z in range(4):
                        v=p+30-((t*110+z*11)%35)
                        self.line([(v,y-z*15-7),(v+26,y-z*15-7)],'#9bccdf',3)
            done=t>=self.s['finishes'][i]
            phase=0 if done or wait else sin(15*t+i)
            h=y-38-jump+abs(phase)*3+(4*sin(t*9+i) if done else 0)
            lean=0 if done else 8
            self.line([(x,h),(x+lean,h-27)],c,8)
            self.circle(x+lean,h-39,12,c)
            self.circle(x+lean+6,h-41,2,INK)
            for s in (-1,1):
                stride=s*phase
                self.line([(x,h),(x+stride*13+5,h+17),(x+stride*23+s*8,h+35-max(0,-stride)*10)],c,6)
                self.line([(x+lean,h-23),(x+lean-stride*16,h-10),(x+lean-stride*20+s*7,h-(44 if done else 17))],c,6)
            if done:
                for j in range(16):
                    self.circle((t*43+73*j)%540,y-146+(j*17+t*91)%136,2,c)
                self.label(472,y-54,'#'+str(rank.index(i)+1),30,c)
            elif wait:
                self.label(x-46,y-50,'!',28,'#ffbf65')
            for n in range(8):
                self.line([(410,y-11*n),(410,y-11*n-6)],'#d9efff',4)
