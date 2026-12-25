# design-bible-framework

A template and method for writing a **design bible** for a game: the visual style (art
direction), the UX rules (layout, behaviour, input, feedback) *and* the audio direction
(music, sound effects, voice, mix) in one document set.

The framework does not prescribe any style. Each game fills in its own bible and may look
completely different from the others. What they share is the **structure**, the **checklist
of topics every bible must decide**, the **asset-type defaults**, the **generation record**
format for AI-generated images, sounds and motion, and the **process** for calibrating a style and for
propagating a new pattern from one game back into the framework and on to the others.

Games using it: `rpg-engine`, `northward`, `drd-game` (see [adoption.md](adoption.md)).

## Layout

| Path | What it is |
| --- | --- |
| `template/design-bible/` | Copy into a game as `docs/design-bible/`. Numbered chapters 00–11, `tokens.yaml`, `style-block.md`, `audio-style-block.md`, `canon/`. |
| `checklists/topics.md` | Every topic a bible must mark *decided*, *n/a* or *deferred*. The gap finder. |
| `checklists/asset-acceptance.md` | What to check before an image enters the game. |
| `defaults/asset-types.yaml` | Predefined asset types: images (portrait, item, location, map, scene, enemy, UI, icons) with sizes, cropping and background rules; audio (music, stinger, ambience, sfx, UI sound, voice line) with length, loop and loudness rules; motion derived from a still (shader ambience, loop, settle, parallax layers, depth map) with duration, loop, budget and reduced-motion fallback. Bibles inherit and override. |
| `process/calibration.md` | How to find a style: hypothesis, test set, pick samples, then write the definition from them. |
| `process/propagation.md` | What happens when one game discovers a new need (tooltips, drag and drop, a new asset type). |
| `process/dev-console.md` | The developer console every game builds the same way: `/dev` quick start, the Backquote panel, `window.gameDev`, core command names, the DEV mark. |
| `process/generation-record.md` | Schema of the `<asset>.gen.json` sidecar written next to every generated image, sound or motion asset (`motion` block for clips, layers, depth maps, shader recipes). |
| `adoption.md` | Matrix topic × game: which bible has adopted which framework topic and version. |
| `tools/generate.py` | Image generation via OpenAI Images API, stdlib only, writes the generation record. |
| `tools/generate_nb.py` | The second image generator: Google Nano Banana 3 through fal.ai, stdlib only, same prompt assembly and record. Adds a light block appended last (`--light-file`) and a mood reference (`--mood-ref`), which that model needs to keep a low-key style; `--background transparent` for true RGBA cut-outs and `--mask` for a masked edit of an opaque picture. |
| `tools/ship_image.py` | From a generated master to the file the game loads: resize (never up unless asked), centre crop to another ratio, alpha trim, WebP; writes the shipped file's record with a `shipped` block (needs Pillow). |
| `tools/generate_audio.py` | Music and sound via the Stable Audio 3 API (choice in `docs/audio-tools-analysis.md`), stdlib only: explicit seed, variants, dry run, credit balance, generation record. |
| `tools/make_loop.py` | Turn a generated cue into a gapless loop: cut the model's fade-out, crossfade the seam inside the file, Ogg Opus out, a two-pass preview and the level at the seam (ffmpeg). |
| `tools/cut-icon-sheet/` | Alpha threshold for transparent renders and icon sheet cutter with a record per tile (Pillow). |
| `tools/video_bakeoff.py` | Compare image-to-video models on a game's own stills through fal.ai: submit, fetch, ffmpeg metrics against the still, contact sheet, frame grids, one record per clip (stdlib + ffmpeg). |
| `docs/` | Research behind the defaults: `audio-tools-analysis.md`, `image-animation-tools-analysis.md`, and `bakeoff/` with the manifests, metrics and records of each bake-off run. |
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
