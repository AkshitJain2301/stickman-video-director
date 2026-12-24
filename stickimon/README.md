# STICKIMON Studio

Local Python desktop editor and automated portrait animation renderer. Each project is an editable JSON file. The four story families share a 26-second timeline. Animation is sampled at 60 fps. Default export is 1080 × 1920 H.264.

## Quick start

Install Python 3.10+ with Tk and install FFmpeg with libx264 and ffprobe on PATH. Windows users can double-click Start-Studio.cmd from this directory. It creates a local .venv and installs Pillow on first use. Alternatively, open a terminal here and run

```sh
python -m pip install -r requirements.txt
python editor.py
```

1. Select a story, type a whole-number seed and click Generate. This replaces any unsaved edits. Save JSON first to keep them.
2. Scrub or play the silent preview. Edit the seven captions or colours and apply changes. The seed takes effect when generating. Save a storyboard for review.
3. Choose optional local music and impact recordings you have permission to use. Export asks for a JSON filename and renders the MP4 beside it. Keep the terminal open during export. The JSON excludes local audio paths, so reselect recordings when reopening.
4. Inspect the finished video before publishing. Use short captions. For a different font set STICKIMON_FONT to a local bold TrueType file.

| Story | What varies |
| --- | --- |
| duel | A rooftop fight with two setbacks, a dodge and a counter. Two caption sets, colours and skyline. |
| rescue | A broken lift and a shared escape. Lava or flooding, captions and palette. |
| race | Four runners with different strengths. Three obstacles selected in order from four types, individual delays, calculated placements and winner-specific closing lines. |
| swing | Original rope swing with rising water. Seed changes landscape. Open swing.json to edit the original. |

## Batch workflow

```sh
python produce.py --count 4 --seed 47 --folder renders/first --plan-only
python studio.py renders/first/ep-duel-5903000.json --width 360 --out drafts
python produce.py --count 4 --seed 47 --folder renders/second
python produce.py --kinds race --count 3 --folder renders/league --music audio/music.wav --impact audio/impact.wav
python -m unittest -v
```

The first command writes four JSON projects plus eight-frame JPG contact sheets. Use studio.py with one or more saved JSON paths to render the same plans. The second command assumes the first folder was empty. The third creates and renders a batch. The fourth requires your own audio files. The editor auto-selects audio/music.wav and audio/impact.wav when present. Recordings are excluded from Git. The mixer trims or pads music to 26 seconds, places up to two seconds of the same effect around each cue assuming a peak at 0.3s, and limits the mix before AAC encoding. Previews remain silent.

The planner checks ep-*.json files in the selected folder. It avoids repeats by family, rescue hazard, or race course and winner. Changing captions or colours alone never qualifies. When a family is exhausted it skips it. Large batches therefore favour race variations. Delete no project history if you want to maintain exclusions. CLI renders replace same-stem movies after verification. Avoid simultaneous runs targeting the same filenames.

## Scope and verification

No external generation service is required. Storylines are authored and procedural. This version cannot take arbitrary natural-language plots or invent unlimited original choreography. Pose bending, contacts and momentum are stylized approximations. Review character intersections and text legibility manually. The full export checks metadata, decoded frame count, adjacent grayscale duplicates, low contrast and optional audio duration. Those checks can flag intentionally static scenes. Display and Windows launcher tests require a desktop. See RESEARCH.md for the four source reviews.
