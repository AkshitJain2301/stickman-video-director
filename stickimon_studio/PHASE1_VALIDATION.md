# Phase 1 validation record

Executed on the assistant's Linux workspace (Python 3.12.16, Pillow 13.0.0, FFmpeg 7.1.6, Node 24.24.0). This is not a validation of the creator's Windows machine or the upstream B6 engine.

- `python -m unittest discover -s stickimon_studio/tests -v`: **10 passed** (manifest validation, safe IDs, motion sampling, dimensions, distinct frames, and non-overwriting initialization).
- `python -m stickimon_studio doctor`: local pilot prerequisites present. Upstream sources were not checked out in the test workspace, so B6/WebGPU was not exercised.
- `python -m stickimon_studio render ... --profile preview`: 540×960, 30 fps, 180 frames, 6 seconds, H.264, yuv420p, silent; all seven technical checks pass.
- `python -m stickimon_studio render ... --profile test60`: 1080×1920, 60 fps, 360 frames, 6 seconds, H.264, yuv420p, silent; all seven technical checks pass.
- `python -m stickimon_studio batch ... --profile preview`: completed, reusing verified cached preview.
- Eight rendered-source key poses inspected as a contact sheet. The simple geometry and distant hero are proof-of-concept quality; full-speed creative review is pending. Both encoded outputs remain non-publishable test artifacts.

The test videos are generated locally by the documented commands, not committed to Git.
