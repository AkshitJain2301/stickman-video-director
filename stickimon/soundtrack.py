"""Mix supplied recordings only. No sound synthesis."""
import subprocess,json
from pathlib import Path

def mux(video,out,hits,music=None,impact=None):
    cmd=['ffmpeg','-v','error','-y','-i',str(video)]
    parts=[]
    tracks=[]
    if music:
        cmd+=['-i',str(music)]
        parts.append('[1:a]apad,atrim=duration=26,afade=t=out:st=25:d=1,volume=0.72[bed]')
        tracks.append('[bed]')
    if impact:
        for i,u in enumerate(hits):
            if not .3<=u<26:
                raise ValueError('Impact outside timeline')
            cmd+=['-i',str(impact)]
            parts.append(f'[{i+1+bool(music)}:a]atrim=duration=2,adelay={round(1000*(u-.3))}:all=1,volume=0.85[h{i}]')
            tracks.append(f'[h{i}]')
    if not tracks:
        raise ValueError('No usable recordings')
    parts.append(''.join(tracks)+f'amix=inputs={len(tracks)}:normalize=0,alimiter=limit=0.92,apad,atrim=duration=26[a]')
    cmd+=['-filter_complex',';'.join(parts),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)]
    subprocess.run(cmd,check=True)
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))['streams']
    if not any(s['codec_type']=='audio' and abs(float(s['duration'])-26)<.06 for s in streams):
        raise ValueError('Missing or truncated audio')
