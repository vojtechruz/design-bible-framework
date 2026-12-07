# 10 Production

How images get made, recorded, named, stored and accepted.

## Decide

- **Tool and model**: which generator and version; licence terms of its output; cost notes.
- **Style block**: `style-block.md` holds the prompt text that every generation call gets via
  `--style-file`. It is derived from 01 and 02 and changes only when they do. Record the date
  of each change in its header.
- **Per-type style exceptions**: when one asset type needs a different technique from the rest
  (icons as line art under painted illustrations, map tiles as flat vector), declare it as an
  `EXCEPTION for <type>` sentence *inside* the one style block instead of a second style file:
  one source of truth, one `--style-file`, and the record still quotes the whole block. The
  exception names the trigger (what counts as that type in a subject prompt), the technique,
  and what it shares with the main style (palette, light side). Calibrate it in the same round.
- **Prompt template**: how a subject prompt is written (subject, composition, background, the
  "no text" line, asset-type constraints). Keep subject prompts in the `.gen.json` record, not
  in separate files.
- **Canon and references**: which `canon/` image is passed as `--ref` for which asset type or
  recurring object; how a new canon image is approved.
- **Folders and naming**: where each asset type lives in the game repo, file name pattern
  (lowercase, ASCII, hyphens, `<type>-<subject>[-<variant>].png`), what is committed (final
  image + `.gen.json`; drafts stay out).
- **Regeneration policy**: when an image is regenerated (style change, better model, defect),
  and how the old record is kept (git history is enough; do not keep `_old` files).
- **Acceptance**: run `framework/checklists/asset-acceptance.md` before committing; who
  decides (the author); how rejections are noted (`notes` in the record).
- **Post-processing**: allowed steps (crop, resize, background removal, colour correction) and
  the tool used; everything else is a regeneration. `framework/tools/cut-icon-sheet/` (0.4.0)
  holds an alpha threshold for transparent renders and an icon sheet cutter that writes a
  record per tile; say whether the game uses them.
- **Shipped sizes and formats** (0.4.0): per type, the file the game loads. Recommended start:
  paintings (`location`, `map`, `scene`) as WebP quality 85 at 1536 px, portraits and enemies
  as 512 px PNG, items as 256 px PNG, icons as 64 px tiles cut from the sheet.
- **Refusals by the image API** (0.4.0): which subjects the safety filter refuses in this game
  (weapons, wounds, documents with writing) and the retry wording that passes; keep the refused
  prompt in the record's `notes`.
- **Placed objects** (0.4.0): when the game places interactive regions (hotspots) on an image,
  whether positions are set after generation or the prompt places objects at positions decided
  first, and the tolerance accepted.

## Lessons from adopting games

Examples, not rules; a bible decides its own answers.

- **Weapons and the safety filter** (rpg-engine, 2026-12-07, 40 items in three settings):
  describing a firearm or blade as equipment ("grip, magazine latch") was not enough. What
  passed was an *antique-object register*: "a small old six-shot pistol of the kind a town
  constable carried", "a museum display object from a collection of police equipment", "an
  antique collector's piece from a travelling kit", "a locksmith's tool roll" (not "lockpick"),
  a cane that "opens in two parts" (not "blade"). The words service, holster, unloaded, hammer,
  stun and electrode tripped the filter on a lone object, while the same revolver passed inside
  a figure or on an icon sheet. A "stun baton" passed only as "a short insulated crew-control
  rod with a cap". Never add a hand, a target, blood or realism words.
- **Documents**: papers, letters and telegrams need "blank, no handwriting, no lines of script"
  or the model writes on them.
- **Objects at given positions** (rpg-engine, 2026-12-07): when positions are decided before the
  image, the model lands an object within about 0.05 to 0.1 of the requested fraction of the
  frame, never exactly, and pulls an object asked for "about 70 % across" to the edge unless it
  gets its own structure ("on a free-standing pillar, dark wall between it and the right edge").
  Accept the tolerance or move the region after generation; regenerating for exact placement
  cost two or three takes.
- **Icon sheets**: a 3 x 2 sheet at 1024 x 1024 cut into 64 px tiles held across three
  settings; a 2 x 2 sheet for families of four. Run the alpha threshold on every transparent
  render; the model leaves a faint fringe outside the shapes.

## Prose

<!-- Decisions, folder table, naming examples. -->

## Machine block

`tokens.yaml` → `production` (tool, model, folders per asset type, name pattern) and
`asset_types.<type>.shipped` (format and size the game loads).
Generation record schema: `framework/process/generation-record.md`.
