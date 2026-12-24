# STICKIMON Studio · Phase 1
Local-first, original motivational-Shorts production foundation for the STICKIMON channel.

This directory is intentionally independent of the upstream directing-stickman-videos Skill.
Its original implementation is not patched. The Phase 1 renderer is a small **2D procedural proof of concept**, not the B6 Studio 62 engine and not a claim of professional animation or publishing readiness.

## Quick start (Windows PowerShell or Unix shell)
Run from the repository root with Python 3.11+ (3.12 recommended), FFmpeg with libx264 and FFprobe on PATH. No API keys or video-model credits are necessary. Optional upstream B6 requires its own dependencies, including Node and a working WebGPU adapter.

```sh
python -m venv .venv
```

Windows: `.\.venv\Scripts\Activate.ps1`  
Unix: `source .venv/bin/activate`

```sh
python -m pip install -r stickimon_studio/requirements.txt
python -m stickimon_studio doctor
python -m unittest discover -s stickimon_studio/tests -v
python -m stickimon_studio init-pilot stickimon_studio/episodes/pilot.json
python -m stickimon_studio validate stickimon_studio/episodes/pilot.json
python -m stickimon_studio render stickimon_studio/episodes/pilot.json --profile preview
python -m stickimon_studio render stickimon_studio/episodes/pilot.json --profile test60
```

Use `init-pilot` once per file; it refuses to overwrite. Output is local at
`stickimon_studio/outputs/<episode-id>/<fingerprint>/film.mp4`, alongside `review.json`.
Preview = 540×960 at 30 fps; test60 = 1080×1920 at true 60 fps, sampled at each frame rather than duplicate frames.
Both are silent engineering clips. Final production remains out of scope.

For multiple local, independently authored manifests:

```sh
python -m stickimon_studio batch stickimon_studio/episodes --profile preview
```

Batch preserves available successful episodes when another fails and exits nonzero if any fail. It is not an automatic story generator.

## Architecture
| Component | Phase 1 |
|---|---|
| CLI / episode orchestration | doctor, init-pilot, validate, render, batch |
| Versioned episode manifest | duration, story beats, motion keys, camera keys, environment and audio policy |
| Motion | time-based interpolation and small two-bone limb rig with authored pose states |
| Art | original orange hero and procedural ravine, depth layers and event-timed particles |
| Camera | interpolated world-space pan, zoom and parallax |
| Encoding | portable local Pillow + FFmpeg; H.264/yuv420p/BT.709, silent |
| Cache | manifest and renderer fingerprint; verified output reuse |
| QA | FFprobe checks codec, dimensions, rate, frame count, duration, pixel format and intentional absence of audio |
| Review | technical success separate from visual review and publishing readiness |

Every episode is a new authored manifest, not a rerender of upstream reference footage. The pilot is a six-second leap across a ravine. Only this environment and the listed pose primitives are implemented today. To make another engineering shot, copy the manifest, give it a new ID, then author a different motion/camera timeline. Time is in seconds, x and lift are in 540×960 logical coordinate units. Motion and camera keys must span the duration; `ease` applies from a key to the next key. See `spec.py` for the validated contract.

## Quality and safety gates
- Render fresh frames at the requested rate; never label upsampled 30 fps footage as native 60 fps.
- No network generation, auto-upload, external media download, music synthesis or paid calls.
- The pilot is silent. Future audio must use approved media with provenance; preserve silence if audio is unavailable.
- Technical QA and a contact sheet do not certify artistic quality. `visual_review` stays pending and `publish_ready` stays false.
- Keep generated episodes, media, credentials and caches untracked. Keep approved reference assets separately with rights records.
- Local projects should not be written inside the upstream installed Skill.
- A partially interrupted render is not automatically trusted or overwritten.

## Next development milestones
1. Verify upstream B6 doctor, runtime, WebGPU and native examples against the target Windows machine. Keep its existing 30 fps contract intact.
2. Decide joint/rig design, physically grounded gait and contact solving; add continuous pose blending and camera shot cuts with tests.
3. Introduce environment, prop and motion registries; author original survival/action scenarios.
4. Prototype a separate B6 adapter if the GPU runtime works. Native B6 60 fps needs changes to sampling, cut validation, captions, probes and audio tolerances, not a changed encoder flag.
5. Add story and shot authoring, script/asset provenance, optional authorized sound, visual/audio review and release approvals.
6. Build a queue with per-episode checkpoint/resume and show a short original pilot to the creator before approving longer production.
7. Generate distinct episodes and publishing metadata. Never publish or claim monetization automatically.

## Phase 1 limitations
The procedural pilot is deliberately simple: flat geometric environment, small manually authored pose library, piecewise interpolation, limited camera control and approximate locomotion. No combat engine, full physics, automatic script-to-video workflow, generated audio, or verified B6/WebGPU execution. Test60 is a separate 2D backend, not an upstream 60 fps patch. Human full-speed creative review is required before it is useful as a publishable episode.

Upstream software remains governed by its existing MIT license; third-party assets have independent terms.
