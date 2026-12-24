# Phase 3 validation (v0.3.0)

Executed on the Linux workspace using Python 3.12.16, Pillow 13.0.0 and FFmpeg 7.1.6. Does not certify the creator's Windows setup or upstream B6/WebGPU renderer.

- `python -m unittest discover -s stickimon_studio/tests -v`: **41/41 passed** (25 Phase 1/2 tests plus 16 Phase 3 tests).
- Preliminary 540×960, 30 FPS preview: 240 frames, 8 seconds, technical/rig/contact checks passed. Finalized destruction adds three fragment height bands, 42 pieces and stricter per-foot / all-joint bounds diagnostics.
- Final native test60: H.264/yuv420p, 1080×1920, 60/1 FPS, **480 frames**, 8.000 seconds, silent, all seven encoding checks passed.
- Sampled 960 actor-frames; max limb-length error 1.24e-13 logical px, zero clamped targets, nonfinite coordinates, feet below floor, cropped joint-center frames, root-overlap frames, or below-floor fragment samples.
- Authored contacts: block distance 7.0024 / tolerance 15; miss 48.0886 > 15; hit 13.4164 / 15; pillar contact 5.44 / 20. All passed. These distances are logical animation units, not real-world biomechanics.
- Reviewed eight actual decoded 60 FPS frames at the opening, block, dodge, strike, pillar fracture, fragment flight, recovery and ending. Readable orange/cyan silhouettes and events; scenery is stylized and flat, and full-speed creative review remains pending. No claim of publish-ready professional quality.
- No audio, external generation services, paid credits or upstream renderer changes used. Rendered video remains untracked; reproduce with the documented CLI.
- Scoped limits: authored event checking, not continuous general-purpose collision detection; one fixed arena/floor/prop, two actors with fixed facing, no inter-fragment collision, procedural effects rather than full 3D destruction. Automatic story generation and publishing remain future work.
