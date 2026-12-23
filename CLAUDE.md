# CLAUDE.md

This repository is the **design-bible framework**: a template and method for the visual,
UX and audio bible of a game. It is not a game and holds no game-specific content. Three games adopt
it as a git submodule at `docs/design-bible/framework`: `rpg-engine`, `northward`, `drd-game`
(all under `C:\projects\` on the author's main machine; see `adoption.md`).

## Rules

- **Everything here is English**, including prompts, YAML and comments. Talk to the author in
  Czech if they do.
- The framework **prescribes structure, never style**. A chapter template says what to decide
  and how to record it; it never says "use muted colours". Style examples are marked as examples.
- Every chapter template has two parts: prose for humans and a machine-readable block (YAML in
  `tokens.yaml` or a fenced block) that Claude can compose prompts and UI tokens from.
- A new topic enters the framework only through `process/propagation.md`: add it to the
  template chapter, to `checklists/topics.md`, to `CHANGELOG.md` under a new version, and to
  `adoption.md` with state *pending* for every game. Bump `VERSION`.
- Default asset types (images and audio) live in `defaults/asset-types.yaml`. Bibles override,
  never fork.
- Audio has no generator in `tools/` yet. Records for sounds follow `process/generation-record.md`
  (audio section) and are written by the game's script or by hand; do not invent a tool.
- `tools/cut-icon-sheet/` needs Pillow; it is post-processing, not generation.
- `tools/video_bakeoff.py` is stdlib plus ffmpeg on PATH. It reads the fal.ai key from `FAL_KEY` or
  `<Dropbox>/.secrets/fal.json`; never print or copy the key. It spends money per clip: show the
  `--dry-run` estimate and wait for the author before `run`. Clips go to a gitignored `scratch/`;
  only manifests, metrics, records and small review images are committed under `docs/bakeoff/`.
- Motion assets (loops, settle clips, layers, depth maps, shader recipes) are derivatives of a
  committed still: record them per `process/generation-record.md` (*Motion*), hash of the still in
  the file name, reduced-motion fallback always defined.
- `tools/generate.py` is stdlib-only and must run on Windows and Linux. It reads the API key
  from `OPENAI_API_KEY` or `<Dropbox>/.secrets/openai.json`; never print or copy the key.
  `tools/generate_audio.py` is the same for sound (`STABILITY_API_KEY` or `stability.json`).
- `tools/generate_nb.py` (Nano Banana 3 through fal.ai, `FAL_KEY` or `fal.json`) is the second
  image generator, same rules. Its edits have two routes that do not mix: a cut-out is edited
  without a mask and with `--background transparent`; `--mask` needs an opaque base and returns
  an opaque picture (an RGBA base is refused with HTTP 422). The script's docstring has the
  measured details.
- Commit only when the author asks.

## When working inside a game that uses this framework

- The bible is `docs/design-bible/`. Read its README (`framework_version`, topic states) before
  generating any image or designing any screen.
- Generate images with `docs/design-bible/framework/tools/generate.py` using the bible's
  `style-block.md` (`--style-file`) and canonical references from `canon/` (`--ref`). Keep the
  `.gen.json` record next to the image and commit both. Sounds follow `11-audio.md`,
  `audio-style-block.md` and the canon cue or voice sample of the same type; same record.
- When a screen or feature needs a UI/UX pattern or an asset type the bible does not cover,
  do not improvise silently: decide it in the bible, and if the topic is generic, propose
  adding it to the framework and propagating it to the sister games (`process/propagation.md`).
