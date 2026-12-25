# 10 Production

How images get made, recorded, named, stored and accepted.

## Decide

- **Tool and model**: which generator and version; licence terms of its output; cost notes.
- **Generation quality by type** (0.10.2): which asset types are generated at the generator's
  higher quality setting and which at the default. Recommended start: the big paintings shown
  across the screen (`location`, `map`, a title painting) at `high`, composed at `medium`
  first; everything shown small or cut out (scenes on a stage, portraits, figures, items,
  icons) at `medium`. A blanket "final assets at high once approved" tends not to be carried
  out; a rule per type is. Quality buys rendering (finer texture, small detail), not
  understanding of the subject: it does not fix a wrong mechanism or a wrong pose.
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
- **Motion production** (0.5.0): for each motion kind the game uses (03, 09), the tool and
  model (image-to-video service and exact model string, shader runtime and recipe library,
  depth model and checkpoint licence), the prompt recipe for clips (the style block plus a
  static-camera sentence and the one element that moves; whether the still is passed as the
  last frame too, which pins the motion down, or only as the first frame, which frees fire and
  water but needs review), the loop and encode post-processing (ffmpeg xfade overlap, colour
  match, VP9 + H.264 commands, poster from the encoded stream), what the motion record holds
  (`process/generation-record.md`, *Motion*), where the raw download is kept, and the licence
  line per vendor (terms URL and date, plan, commercial use, provenance marks recorded).
  `framework/tools/video_bakeoff.py` runs a comparison of models on the game's own stills and
  writes the records and metrics; run it before choosing a model for a new style.
- **Delivery: loading and cache** (0.10.0): how the shipped pictures and sounds reach the player
  of a game that loads them over a network. Decide: *what is kept* (whether a file's address
  changes with its content so the player's device may keep it without asking again, which
  files that covers, and what a saved game stores so it outlives a release); *what is fetched
  ahead* (how the game knows what the next screens need, in what order and how many at a time,
  which language's voice lines, and what is left out on a slow or metered connection); *what a
  screen waits for* (which screens hold until a named set of files has come, the longest wait,
  what the player sees meanwhile, and that everything else fills in without blocking); *voice
  and picture together* (whether a spoken line may start before its recording is there, see
  11 *Platform*); *offline* (whether the game can be played without a connection or a whole
  chapter downloaded, or not yet); and the *size budget* per release and per first screen.
  Ties to P12 (shipped sizes decide how much there is to fetch) and A11.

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
- **Fixing an accepted take** (rpg-engine, 2026-12-08): fix a defect as an *edit* of the
  take (the current image as reference, "keep everything else exactly as it is", then only
  what changes), not by regenerating from scratch, so the accepted style, light and
  composition stay. Ask for two variants and pick; one variant often drops what the prompt did
  not repeat (handwritten labels went blank), so restate what must stay. Keep the chain of
  rejected takes and why in the record (`previous_take`).
- **Transparency and masks in edits with `generate_nb.py`** (drd-game, 2026-12-23, an enemy
  cut-out and an item): the model returns a true RGBA PNG with `--background transparent`, from
  text and from an edit, soft shadow included. A cut-out is edited *without* a mask: the asset
  as the only reference, "change only X, keep everything else exactly as it is",
  `--background transparent`, `--resolution 2K` (at 1K the repaint is smaller than the source);
  without the transparent setting the empty area fills with dark streaks. A masked edit
  (`--mask`) is for opaque pictures only: a base with an alpha channel is refused with HTTP 422
  and no reason, the result is always opaque, the area outside the mask comes back visually
  the same but not pixel-exact, and a band of about 24 px along the mask edge is blended, so
  draw the mask wide and composite onto the pristine base when exactness matters.
- **Open parts of objects** (rpg-engine, 2026-12-08, a card-index cabinet, four edits): a
  pulled-out drawer, an open door, lid or hatch comes out bolted on beside the grid, at the
  wrong height, or in a perspective of its own. Name the opening it belongs to ("second row,
  second column", same size as its neighbours, between the same rails), **the eye level**
  ("around the third row") and what follows from it (above the eye level the part is seen
  from below: its receding top edge rises towards the viewer and a pulled-out front sits a
  little higher than its opening, never lower; below the eye level the opposite), and point
  at a part of the picture that already recedes correctly ("like the drawer ajar at the top
  right"). "Parallel to the cabinet's edges" alone did not fix a drawer drawn as seen from
  above; naming the eye level and the slope did.
- **Silhouettes at 16 px** (drd-game, 2026-12-09, `currency` and `measure`, 16 icons): every
  icon of a family needs a *different silhouette*, detail inside vanishes at 16 px. Motion arcs
  and impact smudges blur away, a fist or a solid mass survives; two crossed blades read as a
  guard (defence), not as an attack; a thin sword is a line at 16 px, a broad blade survives.
- **Icon sheets**: a 3 x 2 sheet at 1024 x 1024 cut into 64 px tiles held across three
  settings; a 2 x 2 sheet for families of four. Run the alpha threshold on every transparent
  render; the model leaves a faint fringe outside the shapes.
- **Image-to-video on painted stills** (framework bake-off, 2026-12-07, 64 clips on gouache
  and oil stills, `docs/image-animation-tools-analysis.md`): passing the still as first *and*
  last frame keeps the painting (SSIM 0.93 to 0.97 against the still) but pins the motion
  down; prompt strength, `cfg_scale` and a 10 s duration change nothing. Kling 2.6 Pro kept
  the brushwork best and still moved water and fog; Kling 3.0 was the steadiest for portraits
  (blink, breath); dropping the end frame freed candle, torch and stream motion indoors at
  the cost of a loop seam (xfade) and, outdoors, invented objects. Wan 3.0 over-animated and
  shifted contrast, MiniMax H3 softened the strokes, Luma reframed. Every clip darkened by 2
  to 3 luma levels, so the poster must come from the encoded clip, not from the still.
- **Loading and cache** (rpg-engine, 2026-12-23, 695 files, 92 MB): the host's default told
  browsers to ask about every file on every use, so a returning player on a slow line waited on
  each painting again. A build step that copies each file to an address with its content hash,
  served as immutable, fixed that without renaming a single source file; the plain address
  stays as a fallback and is what a save keeps. Fetching ahead needs no hand-kept lists when the
  content is data: walking the loaded scenario for anything that names a picture or a sound
  gave the place, the people and fights met there and the neighbouring places. Holding only the
  first screen of a game (its painting and the opening voice line, six seconds at most) was
  enough; fetching a whole scenario up front would have been tens of megabytes nobody may see.
  A service worker was left for later. A preview browser with its cache switched off cannot
  show whether the cache works: check the response headers instead.

## Prose

<!-- Decisions, folder table, naming examples. -->

## Machine block

`tokens.yaml` → `production` (tool, model, folders per asset type, name pattern),
`asset_types.<type>.shipped` (format and size the game loads), `production.motion` (service,
model per kind, end-frame policy, loop method, encode preset) and `production.delivery` (what is
kept, fetched ahead and waited for).
Generation record schema: `framework/process/generation-record.md`.
