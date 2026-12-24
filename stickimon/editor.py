"""Local desktop interface. Launch with python editor.py."""
import json
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from PIL import ImageTk
from studio import Film, ROOT, DURATION

class Editor:
    def __init__(self, root):
        self.root=root
        root.title('STICKIMON   /   One More Swing')
        root.configure(bg='#101827')
        self.preview=tk.Label(root,bg='#101827')
        self.preview.grid(row=0,column=0,padx=16,pady=12)
        panel=ttk.Frame(root,padding=18)
        panel.grid(row=0,column=1,sticky='ns')
        ttk.Label(panel,text='ONE MORE SWING',font=('Arial',18,'bold')).pack(anchor='w')
        self.spec=json.loads((ROOT/'swing.json').read_text())
        self.fields=[]
        for a,b,caption in self.spec['captions']:
            ttk.Label(panel,text=f'{a:g} – {b:g} seconds').pack(anchor='w')
            field=ttk.Entry(panel,width=39)
            field.insert(0,caption)
            field.pack(fill='x',pady=(0,4))
            self.fields.append(field)
        self.seed=tk.StringVar(value=str(self.spec['seed']))
        ttk.Label(panel,text='Landscape seed').pack(anchor='w')
        ttk.Entry(panel,textvariable=self.seed).pack(fill='x')
        row=ttk.Frame(panel)
        row.pack(fill='x',pady=8)
        for key in ('hero','scarf'):
            ttk.Button(row,text=key.title(),command=lambda k=key:self.color(k)).pack(side='left')
        ttk.Button(row,text='Apply edits',command=self.apply).pack(side='right')
        ttk.Button(panel,text='Save episode JSON',command=self.save).pack(fill='x')
        self.export=ttk.Button(panel,text='Export 1080p · 60 fps',command=self.start)
        self.export.pack(fill='x',pady=4)
        self.status=ttk.Label(panel,text='Ready',wraplength=300)
        self.status.pack()
        self.time=tk.DoubleVar(value=1)
        ttk.Scale(root,from_=0,to=DURATION-1/60,variable=self.time,command=self.draw).grid(
            row=1,column=0,sticky='ew',padx=16,pady=12)
        self.apply()

    def color(self,key):
        value=colorchooser.askcolor(self.spec[key])[1]
        if value:
            self.spec[key]=value
            self.apply()

    def apply(self):
        try:
            self.spec['seed']=int(self.seed.get())
            for cue,field in zip(self.spec['captions'],self.fields):
                cue[2]=field.get()
            self.film=Film(self.spec,324)
            self.draw()
            return True
        except ValueError as error:
            messagebox.showerror('Check episode',str(error))
            return False

    def draw(self,*_):
        self.image=ImageTk.PhotoImage(self.film.frame(self.time.get()))
        self.preview.configure(image=self.image)

    def save(self):
        if self.apply():
            path=filedialog.asksaveasfilename(defaultextension='.json',filetypes=[('Episode','*.json')])
            if path:
                with open(path,'w',encoding='utf8') as out:
                    json.dump(self.spec,out,indent=2)
                return path

    def start(self):
        from pathlib import Path
        path=self.save()
        if not path:
            return
        target=Path(path).with_suffix('.mp4')
        if target.exists() and not messagebox.askyesno('Replace video?',str(target)):
            return
        self.target=target
        self.export.configure(state='disabled')
        self.status.configure(text='Rendering and checking frames…')
        self.job=subprocess.Popen([sys.executable,str(ROOT/'studio.py'),path,'--out',str(target.parent)])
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
