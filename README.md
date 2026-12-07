# design-bible-framework

A template and method for writing a **design bible** for a game: the visual style (art
direction), the UX rules (layout, behaviour, input, feedback) *and* the audio direction
(music, sound effects, voice, mix) in one document set.

The framework does not prescribe any style. Each game fills in its own bible and may look
completely different from the others. What they share is the **structure**, the **checklist
of topics every bible must decide**, the **asset-type defaults**, the **generation record**
format for AI-generated images, and the **process** for calibrating a style and for
propagating a new pattern from one game back into the framework and on to the others.

Games using it: `rpg-engine`, `northward`, `drd-game` (see [adoption.md](adoption.md)).

## Layout

| Path | What it is |
| --- | --- |
| `template/design-bible/` | Copy into a game as `docs/design-bible/`. Numbered chapters 00–11, `tokens.yaml`, `style-block.md`, `audio-style-block.md`, `canon/`. |
| `checklists/topics.md` | Every topic a bible must mark *decided*, *n/a* or *deferred*. The gap finder. |
| `checklists/asset-acceptance.md` | What to check before an image enters the game. |
| `defaults/asset-types.yaml` | Predefined asset types: images (portrait, item, location, map, scene, enemy, UI, icons) with sizes, cropping and background rules; audio (music, stinger, ambience, sfx, UI sound, voice line) with length, loop and loudness rules. Bibles inherit and override. |
| `process/calibration.md` | How to find a style: hypothesis, test set, pick samples, then write the definition from them. |
| `process/propagation.md` | What happens when one game discovers a new need (tooltips, drag and drop, a new asset type). |
| `process/generation-record.md` | Schema of the `<asset>.gen.json` sidecar written next to every generated image or sound. |
| `adoption.md` | Matrix topic × game: which bible has adopted which framework topic and version. |
| `tools/generate.py` | Image generation via OpenAI Images API, stdlib only, writes the generation record. No audio tool yet. |
| `tools/cut-icon-sheet/` | Alpha threshold for transparent renders and icon sheet cutter with a record per tile (Pillow). |
| `.claude/skills/design-bible/` | Skill for Claude Code: how to create, extend and audit a bible, and how to run propagation. |
| `CHANGELOG.md`, `VERSION` | Framework versions. A bible records the version it was built from. |

## Adopting the framework in a game

```
git submodule add https://github.com/vojtechruz/design-bible-framework docs/design-bible/framework
mkdir -p docs/design-bible && cp -r docs/design-bible/framework/template/design-bible/* docs/design-bible/
```

Then:

1. Fill `docs/design-bible/README.md` (game name, `framework_version`).
2. Run the calibration process before writing style chapters in detail.
3. Go through `checklists/topics.md`; every topic gets a state in the bible's README.
4. Add a short section to the game's `CLAUDE.md` (see the template README for the text).
5. Register the game in `adoption.md` here.

Updating: `git submodule update --remote docs/design-bible/framework`, read `CHANGELOG.md`
for topics added since your `framework_version`, decide each, bump the version in the bible.

## Language

Everything in this repository and in the bibles is English, including prompts and
generation records. Conversation with the author may be in Czech.
