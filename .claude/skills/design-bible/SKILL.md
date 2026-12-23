---
name: design-bible
description: Create, extend, audit or apply a game's design bible (visual style + UX rules + audio direction) built on the design-bible-framework; generate game images in the bible's style with tools/generate.py and record them; decide or check music, sound effects and voice against chapter 11; propagate a new UI/UX pattern or asset type from one game to the framework and sister games. Use when the user asks for an art bible, style guide, design bible, UX rules, "jak má vypadat/chovat se UI", to calibrate a visual style, to generate a portrait/item/location/enemy/icon/UI asset for a game, to check an image or sound against the bible, to define the game's music/SFX/voice direction, or when a screen or asset needs a pattern the bible does not cover.
---

# Design bible

The framework lives in this repo (or at `docs/design-bible/framework` inside a game as a
submodule). A game's bible is `docs/design-bible/` in the game repo. Everything is English.

## Which task

1. **New bible for a game** → copy `template/design-bible/*` into `docs/design-bible/`, fill the
   README front matter, add the CLAUDE.md snippet from the template README, register the game in
   `adoption.md`, then run **Calibration** before writing chapters 01–02 in detail.
2. **Calibrate a style** → follow `process/calibration.md`: hypothesis as a draft style block,
   test set, `--quality medium`, contact sheet, pick winners, promote to `canon/style/`, write
   01–02 from the winners, date `style-block.md`.
3. **Generate an asset** → see below.
4. **Audit a bible** → walk `checklists/topics.md`; every topic needs `decided` / `n/a` /
   `deferred` in the bible README. Report the gaps; do not fill them silently.
5. **Audio** → chapter `11-audio.md`: decide vision, music identity, state map, SFX families, UI
   sounds, voice cast and mix in the bible (`tokens.yaml → audio`, `audio-style-block.md`);
   run the audio round of `process/calibration.md` before producing cues; every produced sound
   gets a `.gen.json` per the audio section of `process/generation-record.md` and is checked
   against the audio section of `checklists/asset-acceptance.md`. The framework has no audio
   generator; use the tool the bible names and record its parameters.
6. **New need found while building a screen or asset** → `process/propagation.md`: decide it
   in this game's bible first; if generic, offer the framework change (template chapter,
   topics checklist, defaults, CHANGELOG + VERSION, adoption matrix) as a follow-up, and name
   the sister games it should bubble to. Never edit another game's bible from here.

## Generating an asset

1. Read the bible README (`framework_version`, status). If status is `draft` and chapters 01–02
   are empty, calibrate first; do not generate production assets from an uncalibrated bible.
2. Pick the asset type in `tokens.yaml → asset_types` (defaults in `defaults/asset-types.yaml`):
   size, background, composition text, folder, name pattern.
3. Find refs: the type's canon style image, plus the canon object image if the subject is a
   recurring object (`canon/README.md` index). Pass each as `--ref`.
4. Write the subject prompt in a scratch file: subject, the type's composition text, background
   per type, the no-text line. Hex colours from tokens where colour matters.
5. Run (from the game repo root):

   ```
   python docs/design-bible/framework/tools/generate.py --prompt-file <subject.txt> \
     --style-file docs/design-bible/style-block.md --ref <canon…> \
     --out <folder>/<name>.png --size <size> [--background transparent] [--quality medium]
   ```

   `python3` on Linux. `--dry-run` shows the request without cost. Key: `OPENAI_API_KEY` or
   `<Dropbox>/.secrets/openai.json`; never print it.
   The second generator, `tools/generate_nb.py` (Google Nano Banana 3 through fal.ai, key
   `FAL_KEY` or `<Dropbox>/.secrets/fal.json`), takes the same options plus `--light-file`,
   `--mood-ref`, `--resolution` and `--mask`. Use it where the bible says so (subjects the
   OpenAI filter refuses, mechanics it gets wrong) and for edits of a finished asset, below.
6. Check the result with Read against `checklists/asset-acceptance.md`. Fix by editing the
   subject prompt and regenerating; small fixes: pass the result as first `--ref` and describe
   only the change. With `generate_nb.py` an edit has two routes that do not mix. A cut-out
   (transparent enemy, item, icon): the asset as the only `--ref`, no `--style-file`, "change
   only X, keep everything else exactly as it is", `--background transparent` (without it the
   transparent area fills with streaks) and `--resolution 2K` (at 1K it comes back smaller than
   the source). An opaque picture (location, scene, portrait on a flat ground): the same, or
   `--mask <binary PNG, white = may change>` when the rest must stay; the base must have no
   alpha channel (an RGBA base is refused with HTTP 422), the result is always opaque, and the
   mask needs a margin of about 24 px around the change. After three failed rounds show what you have and ask. A refused weapon,
   wound or document: see template 10, "Lessons from adopting games" (antique-object register).
   Motion on a still (0.5.0): decide the kind in 03 and 09 first (shader ambience is the default,
   video only on named screens); for clips compare models on the game's stills with
   `tools/video_bakeoff.py` (costs money, dry-run first) and record per the *Motion* section of
   `process/generation-record.md`.
   Transparent renders: run `tools/cut-icon-sheet/alpha_threshold.py`; icon sheets: cut them
   with `tools/cut-icon-sheet/cut_icon_sheet.py` (one record per tile). Ship in the format and
   size of the type's `shipped` field.
7. Keep the image and its `.gen.json` together; add `asset_type`, `canon_id`, `bible_version`
   and `notes` to the record. Drafts stay in the scratchpad. If the image becomes canon, add it
   to the canon index. Commit only when the user asks.

## Rules

- Framework prescribes structure, never style. When editing templates, keep wording neutral.
- Each generation costs money: settle the prompt first, explore with `--quality medium`.
- No text in images; no protected entities or signature designs; no "in the style of <artist>".
  Audio: instrumental unless a voice line, no existing motifs, no "in the style of <composer>",
  no real person's voice without consent.
- A bible value lives in one place (`tokens.yaml`, `style-block.md`, canon index); chapters
  reference it.
