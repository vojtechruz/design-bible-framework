---
game: <game name>
framework_version: 0.2.0
status: draft            # draft | calibrated | stable
last_updated: YYYY-MM-DD
---

# Design bible: <game name>

One-paragraph summary of what the game is and what the player should feel. Everything in
this folder follows the [design-bible-framework](framework/README.md); chapters are numbered
and each has a prose half and a machine-readable half (`tokens.yaml`, `style-block.md`,
`audio-style-block.md`).

## Chapters

| # | Chapter | State |
| --- | --- | --- |
| 00 | [Overview](00-overview.md): vision, mood, references, legal | draft |
| 01 | [Visual style](01-visual-style.md): stylization, rendering, light, materials, characters, environments | draft |
| 02 | [Colour](02-color.md): palette, semantic colours | draft |
| 03 | [Asset types](03-asset-types.md): per-type specs | draft |
| 04 | [Iconography](04-iconography.md) | draft |
| 05 | [UI visual](05-ui-visual.md): typography, frames, controls, illustration meets UI | draft |
| 06 | [UX layout](06-ux-layout.md): screen skeleton, zones, navigation, responsiveness | draft |
| 07 | [UX behaviour](07-ux-behavior.md): dialogs, feedback, validation, tooltips, defaults | draft |
| 08 | [Input](08-input.md): keyboard, mouse, touch, drag and drop, focus | draft |
| 09 | [Accessibility and motion](09-accessibility-motion.md) | draft |
| 10 | [Production](10-production.md): prompts, records, naming, acceptance | draft |
| 11 | [Audio](11-audio.md): music, ambience, sound effects, UI sounds, voice, mix | draft |

## Topic states

Copy the list from `framework/checklists/topics.md` and give every topic one of
`decided` (where), `n/a` (why), `deferred` (until what). A bible is *calibrated* when every
visual topic is decided and *stable* when every topic is.

## Canon

Canonical reference images live in [`canon/`](canon/README.md). An object that appears in more
than one image has an entry there; new images of it are generated with its canon image as `--ref`.
Audio winners and one voice sample per speaker live in `canon/audio/`.

## Text for the game's CLAUDE.md

```
## Design bible
The visual and UX rules live in `docs/design-bible/` (framework: `docs/design-bible/framework`,
a submodule). Read its README before generating images or sounds or designing screens. Generate images
with `docs/design-bible/framework/tools/generate.py --style-file docs/design-bible/style-block.md`
plus `--ref` canon images; commit the image together with its `.gen.json`. Audio follows
`docs/design-bible/11-audio.md` and `audio-style-block.md`, with the same record. A UI/UX
pattern or asset type the bible does not cover is decided in the bible first; if it is generic, propose
it for the framework and the sister games (see `framework/process/propagation.md`).
```
