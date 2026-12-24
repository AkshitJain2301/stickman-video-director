# STICKIMON Studio · Phase 3 (v0.3.0)
Local-first, original motivational-Shorts production foundation for the STICKIMON channel.

This directory is intentionally independent of the upstream directing-stickman-videos Skill.
Its original implementation is not patched. Phase 3 adds a two-actor cinematic combat backend while preserving Phase 1 and Phase 2 manifest/render routes. The local 2D backends are not B6 Studio 62 and do not imply publish-ready professional quality.

## Phase 3 quick start (Windows PowerShell or Unix shell)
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
python -m stickimon_studio init-combat stickimon_studio/episodes/combat.json
python -m stickimon_studio validate stickimon_studio/episodes/combat.json
python -m stickimon_studio render stickimon_studio/episodes/combat.json --profile preview
python -m stickimon_studio render stickimon_studio/episodes/combat.json --profile test60
```

Use `init-combat` (v3), `init-action` (v2) or `init-pilot` (legacy v1) once per file; it refuses to overwrite. Output is local at
`stickimon_studio/outputs/<episode-id>/<fingerprint>/film.mp4`, alongside `review.json`.
Preview = 540×960 at 30 fps; test60 = 1080×1920 at true 60 fps, sampled at each frame rather than duplicate frames.
Both are silent engineering clips. Final production remains out of scope.

For multiple local, independently authored manifests:

```sh
python -m stickimon_studio batch stickimon_studio/episodes --profile preview
```

Batch preserves available successful episodes when another fails and exits nonzero if any fail. It is not an automatic story generator.

## Phase 3 combat architecture

| Module | Responsibility |
|---|---|
| `combat.py` | Version 3 two-actor timeline, mirrored facing, authored block/miss/hit/pillar-contact checks, hit impulses, camera cuts, frame diagnostics |
| `physics.py` | Finite friction-braked slide, analytical gravity and exact floor-bounce times with restitution, seeded fragments, point/segment distance |
| `combat_render.py` | Original ruined arena, two palettes, articulated actors, layered parallax, event-timed speed streaks, short local impact accents, shock rings, sparks and dust-like debris |
| `tests/test_combat.py` | 16 new unit and integration-level tests, including prior-version regression suite |

### Version 3 manifest

Start with `init-combat`. The episode is eight seconds, portrait and intentionally silent. Both actors have unique IDs, fixed facing (+1 or -1), separate root motion curves and contiguous clip timelines, and amber/cyan palettes. The arena currently has one floor and one brittle pillar (`pillar_x`).

- `events`: ordered `block`, `miss`, `hit` and `break` entries, with seconds, actor/target and contact radius. Choose `near_arm`, `far_arm`, `near_leg`, or `far_leg` for attack events. A hit adds authored screen-space vx, upward vy and positive deceleration to the target after contact. The strike reaches a segment of the target's rig (guard arms for block, torso/neck for hit/miss); break measures the actor against the near pillar edge. Miss must exceed the supplied radius, hit/block/break must meet it. Bad contacts are rejected. This is contact-checked **authored cinematic choreography**, not an unrestricted autonomous fighting simulator.
- `shots`: contiguous half-open cut intervals with camera x, y and zoom keys spanning each shot; sample shot-local keyframes instead of interpolating across hard cuts. Impacts add decaying, bounded shake.
- Destruction: the single pillar changes state once after the validated break event, spawning 42 deterministic chunks from three vertical bands. Chunks follow analytic gravity, floor bounces and friction-braked horizontal travel. No persistent generic rigid-body scene graph or inter-fragment collision solver.
- Native 60 FPS evaluates all trajectories, poses, physics and effects at each output frame. Short local impact accents are intentionally brief and no full-screen strobe is used.

### Quality gates

The encoder validates dimensions, H.264, frame rate, frame count, duration, yuv420p and intentional silence. Phase 3 also samples each actor at the requested rate to check limb lengths, finite coordinates, floor and frame bounds, root overlap, debris floor bounds and scheduled contacts. These are measurable diagnostics, not full collision physics or artistic acceptance. The review record keeps `visual_review=pending` and `publish_ready=false`.

See [Phase 3 validation](PHASE3_VALIDATION.md) for observed test and render evidence.

## Phase 2 animation architecture

| Module | Responsibility |
|---|---|
| `motion.py` | Normalized pose curves, 13 motion primitives, world-distance stance foot paths, smooth incoming cross-fades, monotonic cubic root interpolation |
| `rig.py` | 2-bone IK, fixed-length arm/leg segments, torso and neck, deterministic joint bend, clamped-target reporting |
| `action.py` | Original eight-second run / jump / land / stumble / recovery story, v2 manifest fixture and frame-wise rig diagnostics |
| `action_render.py` | Layered procedural scenery, outlined rig, warm highlights, ground shadows, event-timed particles and independently animated camera pan/zoom/height |
| `spec.py` | Backward-compatible v1 and v2 validation |
| `render.py` | Dispatch, cache keyed by package source and manifest, native frame sampling and encoded-media technical/rig QA |

**Motion vocabulary (13 clips):** idle, walk, run, brace, jump, land, stumble, recover, dodge, block, punch, kick, victory. Combat clips are solo rehearsal gestures, not interactive fight choreography or collision physics.

### Version 2 authoring contract

Use `init-action` to create a complete valid manifest. Root x/lift keys cover the full duration, sampled by a shape-preserving C1 cubic curve in seconds. The `clips` array is contiguous and covers the whole duration; each clip has `start`, `end`, `name` and `blend` (seconds of incoming crossfade). Noninitial clips need a positive blend, no longer than the clip. Camera keys include x, y and zoom (0.8–2.8); move and compose natively in the 540×960 logical plane. Render at 30 or 60 fps.

`walk` and `run` are distance-driven, with a grounded ankle offset cancelling root displacement during the stance portion. Other clips use smoothstep-interpolated pose keys. Limb IK keeps both segments fixed-length and reports unreachable targets. Direction is right-facing; gait crossfades, shoes, contacts and expressive pose changes still require choreography and creative review. The ravine is the only environment. New stories should use original timelines rather than simply replaying the pilot.

Frame-by-frame validation reports bone-length error, adjusted target count, nonfinite coordinates and grounded root over the gap. The pass condition does **not** certify gameplay physics, all body/prop collisions, all visual foot contacts, audio, or artistic quality. Output reports keep visual review pending and publication false.

The eight-second v2 pilot is silent, with native portrait 1080p at 60 FPS. Run the two profiles and consult `review.json` for diagnostics. See [Phase 2 validation](PHASE2_VALIDATION.md).

## Phase 1 architecture (retained)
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

## Roadmap beyond Phase 3
1. Verify upstream B6 doctor, runtime, WebGPU and native examples against the target Windows machine. Keep its existing 30 fps contract intact.
2. Extend Phase 3 to dynamic facing, richer acting, swept/continuous contact constraints, multiple opponents and destructible props, and a richer collision-aware physics system.
3. Introduce environment, prop and motion registries; author original survival/action scenarios.
4. Prototype a separate B6 adapter if the GPU runtime works. Native B6 60 fps needs changes to sampling, cut validation, captions, probes and audio tolerances, not a changed encoder flag.
5. Add story and shot authoring, script/asset provenance, optional authorized sound, visual/audio review and release approvals.
6. Build a queue with per-episode checkpoint/resume and show a short original pilot to the creator before approving longer production.
7. Generate distinct episodes and publishing metadata. Never publish or claim monetization automatically.

## Known limitations and legacy Phase 1
The legacy procedural pilot is deliberately simple: flat geometric environment, small manually authored pose library, piecewise interpolation, limited camera control and approximate locomotion. No combat engine, full physics, automatic script-to-video workflow, generated audio, or verified B6/WebGPU execution. Test60 is a separate 2D backend, not an upstream 60 fps patch. Human full-speed creative review is required before it is useful as a publishable episode.

Upstream software remains governed by its existing MIT license; third-party assets have independent terms.

Phase 2 adds continuous clip blending, fixed-length expressive limbs, distance-driven gait, cubic motion, art/camera enhancements and 13 tested primitives; it remains a short 2D engineering animation and does not replace the upstream B6 engine. No autonomous story authoring, full rigid-body physics, interacting combat, generated audio, character turnarounds or full-speed creative acceptance yet.

Phase 3 introduces contact-checked two-actor authored combat, real time-based impulse/debris physics, event-timed visual effects and six authored camera shots. It is still a test backend: no autonomous match logic, weapon simulation, complex rigid-body world, designed audio track or final creative approval.

## Phase 4 — offline episode production (v0.4.0)

From the repository root, after installing the existing requirements and FFmpeg:

```bash
python -m stickimon_studio plan stickimon_studio/episodes/season01 --seed 2026 --count 3
python -m stickimon_studio produce stickimon_studio/episodes/season01 --profile preview
python -m stickimon_studio produce stickimon_studio/episodes/season01 --profile test60
```

The `plan` command compiles a deterministic season from a seed (0 to 2^32-1).
It cycles three authored story structures: crossing a gap, overcoming fatigue
on solid ground, and a counterattack duel. Each includes a title, motivational
lesson, logline, timed storyboard, render manifest, clips and camera selection.
Four procedural scenery families (alpine, foundry, city, desert) generate
different silhouettes, colors and layouts. Gap geometry, trajectories,
camera tracking and staging vary within validated bounds. The duel uses the
Phase 3 contact choreography with a translated contact system and varied entry.
The comeback is a new ground-based sequence, not a renamed leap.

To choose one structure, add `--archetype crossing|comeback|duel`. Use
`--start 100 --count 100` to make another range in a different directory; count
is limited to 500 per plan. Generation performs full 60 FPS rig/physics
preflight before saving. Plans are immutable: rerunning the same parameters is
idempotent; changing them requires a new directory. Exact visual signatures
exclude the episode title, ID and descriptive beats and detect identical
render manifests within a plan. This is **not** a semantic similarity detector.
The three authored story structures and finite text banks can recur.

`produce` is sequential and local-first. It validates the plan, renders each
episode using the selected profile, records its status atomically and continues
after an individual failure. Re-running the command checks and reuses valid
content-addressed videos, re-runs QA and retries failures. Do not run multiple
producers against the same directory concurrently. A hard interruption during
encoding may leave a `film.partial.mp4`; inspect/remove only that abandoned
partial before retrying. Plan and checkpoint JSON are intentionally local and
not tracked. The plan embeds the complete manifests and storyboards.

Output within the plan directory:

- `plan.json`: complete immutable storyboards and render manifests with hashes.
- `queue-preview.json` / `queue-test60.json`: per-profile progress, errors and output paths.
- `films/<episode-id>/<fingerprint>/film.mp4`: H.264 silent rendered film.
- `review.json`: FFprobe checks and frame-wise rig / contact diagnostics.
- `contact-sheet.png`: eight sampled decoded frames.
- `production-qa.json`: encoding/rig checks plus decoded sample brightness,
  contrast, temporal change, MP4 checksum and review state.

QA checks technical consistency; it cannot judge acting, semantic originality,
viewer retention, pacing, copyright clearance or publication quality. Success
is `review_pending`, never automatically publish-ready. No automatic uploading,
AI model calls, voice, captions, or music. Story generation is rule-based, not
unrestricted AI screenwriting. These 8-second proof-of-concept films are single
stages with a bounded choreography repertoire, not complete long-form episodes.
For genuine larger-scale diversity, add more authored story grammars, motion
sequences, layouts, multi-scene assembly and creative review before publishing.
