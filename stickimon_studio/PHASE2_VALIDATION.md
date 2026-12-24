# Phase 2 validation (v0.2.0)

Tested on Linux with Python 3.12.16, Pillow 13.0.0 and FFmpeg 7.1.6. This does not certify the creator's Windows, GPU or upstream B6 setup.

- `python -m unittest discover -s stickimon_studio/tests -v`: **25/25 passed** (10 original Phase 1 tests plus 15 new tests). V2 manifest coverage, blend validation, all 13 motion primitives and fixed bone lengths, IK adjustment flags, distance-locked stance ankle, gait-cycle continuity, monotone root interpolation, clip boundary continuity, gap detection and distinct portrait frames.
- V2 eight-second original action study rendered in two profiles:
  - preview: 540×960, 30 fps, 240 frames, H.264, yuv420p, 8.000 s, intentionally silent.
  - test60: 1080×1920, 60 fps, 480 frames, H.264, yuv420p, 8.000 s, intentionally silent.
- Both encoded outputs passed all seven FFprobe checks and rig diagnostics.
- Native 60 FPS: sampled 480 frames; maximum bone-length error 1.28e-13 logical px; zero adjusted limb targets; zero nonfinite coordinates; zero grounded-root-over-gap frames.
- Visually inspected eight sampled poses and eight decoded frames at each output resolution. Character silhouette, leap, touchdown, recovery and end pose are visible; the environment is still stylized and geometric. No full-speed human artistic acceptance was performed. Visual review remains pending, not publish-ready.
- This separate 2D engine has no external media, narration, music, paid API calls, or B6 modifications. Rendered video is not tracked in Git. Full contact physics, interacting combat, rich scene variety, audio and release workflow remain future work.
