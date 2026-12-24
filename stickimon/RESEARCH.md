# Repository review and integration decisions

Scope covers selected implementation files on the four default branches, not an exhaustive dependency or rights audit. The studio uses independently written Python code, standard geometry and drawing primitives. No external characters, footage, fonts, music, prompt packs or source modules were bundled.

| Project and inspected files | What stood out | Pilot decision |
| --- | --- | --- |
| [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) · styles/stick-explainer/demo/index.html and CREDITS | The demo defines a hip-led skeleton, limb targets and spring follow-through. Its procedural drawings are distinct from the fonts it loads. | Use geometric two-segment bends with a fixed hand target, a scarf silhouette and original proportions. Avoid importing the demo cast. |
| [PixelFX](https://github.com/patch-gg/pixelfx) · docs/CATALOG.md, src/fx/moves/arrow-shot.js and src/fx/explosions/dirt-explosion.js | The attack separates release, flight and impact. Debris uses a timed fan and gravity. The pixel grid would stand out against smooth strokes. | Trigger original particles at release, grip and landing. Keep rain independent of burst randomness so it never resets on impact. |
| [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts) · templates/bridge/story.ts, cast.ts and templates/scripts/short_qa.py | Flat actors in depth, timed camera moves, short impact kicks and decoded-frame checks. Its animation depends on a particular bridge story and its narration. | Use camera-relative ridges, a grip kick, an anchor insert and decoded-frame validation. Defer 3D lighting and asset caching until there are more actors. |
| [Manim](https://github.com/ManimCommunity/manim) · manim/utils/rate_functions.py and manim/animation/composition.py | Rate functions separate timing from geometry. Grouping and staggering can coordinate multiple effects. | Use the standard quintic smootherstep for camera and pose blends. Use separate event times for effects. Avoid a second renderer. |

## Licence boundaries

[Opuscar's licence](https://github.com/lemomo-ai/lemo-opuscar/blob/main/LICENSE) separates MIT code, noncommercial docs and prompts, and attribution-licensed demo imagery with exclusions. Check the exact paths, third-party credits and any commercial permission before importing anything. [PixelFX](https://github.com/patch-gg/pixelfx/blob/main/LICENSE), [Claude Animated Shorts](https://github.com/mromidev/claude-animated-shorts/blob/main/LICENSE) and [Manim](https://github.com/ManimCommunity/manim/blob/main/LICENSE) have MIT root notices. Retain applicable notices if code is subsequently incorporated. Check external dependencies and media separately.

## Future production work

Add distinct story solvers for simultaneous rescue and rivalry, then require a different goal, obstacle, choice and consequence in each episode plan. A different landscape seed alone does not count. Assess foot contact and readability across scenes before batch publishing.
