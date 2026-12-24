# Phase 4 validation (v0.4.0)

- Linux workspace, Python 3.12, Pillow 13, FFmpeg 7.1; not a Windows or upstream GPU certification.
- `python -m unittest discover -s stickimon_studio/tests -v`: **55/55 passed** (41 regression tests + 14 new production tests).
- Seed 2026, indices 0–119: **120/120 native-60-FPS geometric preflight passes**, 120 distinct visual signatures. Only three story archetypes; this is not a guarantee of 120 semantically original stories or of rendered quality for all 120.
- Seed 2026, indices 0–2: full native test60 batch, 3/3 technical and decoded-frame QA passes. Each is 1080×1920, 60/1 FPS, 480 decoded frames, 8 seconds, H.264/yuv420p, silent.
- Actual eight-frame contact sheets inspected for each film: distinct foundry gap, alpine recovery, city duel. Character silhouettes are readable; scene art remains stylized, and full-speed creative review remains pending. All three are `review_pending`, not publish-ready.
- Batch repeated with unchanged inputs, revalidating cached films and QA. Automated tests cover immutable plans, integrity tampering, duplicate signatures, selective failure continuation/retry and QA failure gating.
- Samples use no paid generation services, external assets, narration or music. No source or upstream renderer modified outside the isolated package.

| Episode | Render checksum (SHA-256) |
| --- | --- |
| The Next Step | c9f389ad5095720795feb3f96ef66673f8cf57609c11fe920d987b1f3fab9521 |
| Rise Again | e4c24a1a20b31ec3b35343934d8dbc30071ff63e51e79096cee8421484820949 |
| Earn Your Victory | e45e75fda6938c1b4070bdb6a11bd0881291d3addc9b9c3e53f94d0641cc027e |

Reproduce with the Phase 4 README commands. SHA-256 values may vary across FFmpeg versions and platforms. Scope is an offline, single-writer procedural production foundation, not an unconstrained AI screenwriter, long-form montage editor or publishing service.
