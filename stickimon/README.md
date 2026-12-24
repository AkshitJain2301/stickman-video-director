# STICKIMON Studio · One More Swing

An offline, silent 26-second animated short and a desktop editor. A climber builds momentum above a flooding gorge. The closer the water gets, the more each failed attempt matters.

## Run from this directory

Use Python 3.10+ with Tk, FFmpeg with libx264 and ffprobe on PATH. No GPU or API key is needed. On Windows with the standard Python installer and FFmpeg installed, open PowerShell here and run

```powershell
python -m pip install -r requirements.txt
python editor.py
```

Drag the slider below the preview to inspect poses. Edit the seven captions, change colours or landscape seed, then choose Apply edits. Export asks where to save the JSON and places the MP4 beside it. Keep the terminal open. Use short captions. The seed changes scenery, while the choreography stays fixed. The desktop editor starts from swing.json each time.

## Command line and saved episodes

```sh
python -m unittest -v
python studio.py swing.json --width 360 --out drafts
python studio.py swing.json --out renders
python studio.py swing.json another.json --out batch
```

The last example assumes you saved a second JSON. Use distinct file stems. Command-line rendering replaces existing same-name outputs after verification. Width must be a multiple of 18. Default output is 1080×1920 AVC at 60 fps. Set STICKIMON_FONT to a local bold TTF for consistent typography across machines. Captions are [start seconds, end seconds, text]. Overlapping cues are rejected.

Each frame is sampled at its own timestamp. The camera cuts to the fraying anchor at 11.4s and back to the swing at 13s. Release and ledge contact are at 16.5s and 18.5s. The motion is authored, including the time-stretched jump. Limb lengths can vary during the pull-up. The solver is an artistic approximation. No audio, automated screenplay creation, integrated asset packs or additional story templates are included.

The exporter checks dimensions, rate and count, then decodes all frames to low-resolution grayscale to flag blank or identical adjacent frames. This does not judge narrative, anatomy or visual quality. Check the full video before posting.
