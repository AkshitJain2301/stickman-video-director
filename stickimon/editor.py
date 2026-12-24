"""Launch with python editor.py from the stickimon directory."""
import json
import subprocess
import sys
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from pathlib import Path
from PIL import ImageTk
from studio import ROOT, DURATION
from episodes import plan, make_film
from produce import KINDS, board

class Editor:
    def __init__(self, root):
        self.root=root
        root.title('STICKIMON Studio')
        root.configure(bg='#101827')
        self.preview=tk.Label(root,bg='#101827')
        self.preview.grid(row=0,column=0,padx=14,pady=8)
        panel=ttk.Frame(root,padding=14)
        panel.grid(row=0,column=1,sticky='ns')
        ttk.Label(panel,text='STICKIMON',font=('Arial',18,'bold')).pack(anchor='w')
        def row():
            box=ttk.Frame(panel)
            box.pack(fill='x',pady=4)
            return box
        def button(box,label,fn):
            b=ttk.Button(box,text=label,command=fn)
            b.pack(side='left',fill='x',expand=True)
            return b
        top=row()
        self.kind=ttk.Combobox(top,state='readonly',values=KINDS,width=10)
        self.kind.current(0)
        self.kind.pack(side='left')
        self.seed=tk.StringVar(value='0')
        ttk.Label(top,text=' Seed ').pack(side='left')
        ttk.Entry(top,textvariable=self.seed,width=10).pack(side='left')
        button(top,'Generate',self.generate)
        self.title=ttk.Label(panel,font=('Arial',12,'bold'))
        self.title.pack(anchor='w',pady=6)
        self.cues=ttk.Frame(panel)
        self.cues.pack(fill='x')
        colors=row()
        button(colors,'Lead colour',lambda:self.color('hero'))
        button(colors,'Accent',lambda:self.color('scarf'))
        button(colors,'Apply edits',self.apply)
        self.audio={}
        for key in ('music','impact'):
            src=ROOT/'audio'/(key+'.wav')
            self.audio[key]=tk.StringVar(value=str(src) if src.exists() else '')
            box=row()
            button(box,'Choose '+key,lambda k=key:self.choose(k))
            ttk.Entry(box,textvariable=self.audio[key],width=26).pack(side='left')
            button(box,'Clear',lambda k=key:self.audio[k].set(''))
        files=row()
        button(files,'Open JSON',self.load)
        button(files,'Save JSON',self.save)
        button(files,'Storyboard',self.sheet)
        self.export=button(row(),'Export 1080 × 1920  /  60 fps',self.start)
        self.status=ttk.Label(panel,text='Ready',wraplength=340)
        self.status.pack()
        self.time=tk.DoubleVar(value=1)
        self.playing=False
        controls=ttk.Frame(root)
        controls.grid(row=1,column=0,sticky='ew',padx=14,pady=6)
        self.playbutton=button(controls,'Play',self.toggle)
        ttk.Scale(controls,from_=0,to=DURATION-1/60,variable=self.time,command=self.scrub).pack(side='left',expand=True,fill='x')
        self.clock=ttk.Label(controls,width=7)
        self.clock.pack(side='left')
        self.generate()

    def generate(self):
        try:
            self.install(plan(self.kind.get(),int(self.seed.get())))
        except ValueError as err:
            messagebox.showerror('Invalid seed',str(err))

    def install(self,s):
        f=make_film(s,288)
        f.frame(0)
        self.spec=s
        self.kind.set(s.get('kind','swing'))
        self.seed.set(str(s['seed']))
        self.title.configure(text=s.get('title','One More Swing'))
        for child in self.cues.winfo_children():
            child.destroy()
        self.fields=[]
        for i,(a,b,caption) in enumerate(s['captions']):
            ttk.Label(self.cues,text=f'{a:.1f}–{b:.1f}s').grid(row=i,column=0,sticky='w')
            field=ttk.Entry(self.cues,width=33)
            field.insert(0,caption)
            field.grid(row=i,column=1,padx=7,pady=3)
            self.fields.append(field)
        self.film=f
        self.draw()

    def load(self):
        path=filedialog.askopenfilename(filetypes=[('Episode','*.json')])
        if path:
            try:
                self.install(json.loads(Path(path).read_text(encoding='utf8')))
            except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError) as err:
                messagebox.showerror('Cannot open episode',str(err))

    def choose(self,key):
        path=filedialog.askopenfilename(filetypes=[('Audio','*.wav *.mp3 *.m4a *.flac')])
        if path:
            self.audio[key].set(path)

    def color(self,key):
        value=colorchooser.askcolor(self.spec[key])[1]
        if value:
            self.spec[key]=value
            self.apply()

    def apply(self):
        try:
            for cue,field in zip(self.spec['captions'],self.fields):
                cue[2]=field.get()
            self.film=make_film(self.spec,288)
            self.draw()
            return True
        except ValueError as err:
            messagebox.showerror('Check episode',str(err))
            return False

    def draw(self):
        self.clock.configure(text=f'{self.time.get():.1f}s')
        self.image=ImageTk.PhotoImage(self.film.frame(self.time.get()))
        self.preview.configure(image=self.image)

    def scrub(self,*_):
        self.origin=time.monotonic()-self.time.get()
        self.draw()

    def toggle(self):
        self.playing=not self.playing
        self.playbutton.configure(text='Pause' if self.playing else 'Play')
        if self.playing:
            self.origin=time.monotonic()-self.time.get()
            self.tick()
        else:
            self.root.after_cancel(self.timer)

    def tick(self):
        self.time.set((time.monotonic()-self.origin)%DURATION)
        self.draw()
        self.timer=self.root.after(33,self.tick)

    def sheet(self):
        if self.apply():
            path=filedialog.asksaveasfilename(defaultextension='.jpg',filetypes=[('Sheet','*.jpg')])
            if path:
                board(self.spec,Path(path))

    def save(self):
        if self.apply():
            path=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('Episode','*.json')])
            if path:
                Path(path).write_text(json.dumps(self.spec,indent=2),encoding='utf8')
                return path

    def start(self):
        options=[]
        for key,var in self.audio.items():
            if var.get():
                src=Path(var.get())
                if not src.is_file():
                    messagebox.showerror('Audio file missing',str(src))
                    return
                options.extend(['--'+key,str(src.resolve())])
        path=self.save()
        if not path:
            return
        self.target=Path(path).with_suffix('.mp4')
        if self.target.exists() and not messagebox.askyesno('Replace video?',str(self.target)):
            return
        self.export.configure(state='disabled')
        self.status.configure(text='Rendering and checking frames…')
        self.job=subprocess.Popen([sys.executable,str(ROOT/'studio.py'),path,'--out',str(self.target.parent),*options])
        self.poll()

    def poll(self):
        if self.job.poll() is None:
            self.root.after(500,self.poll)
        else:
            self.export.configure(state='normal')
            self.status.configure(text=str(self.target) if self.job.returncode==0 else 'Export failed. Check terminal.')

if __name__=='__main__':
    app=tk.Tk()
    editor=Editor(app)
    app.mainloop()
