# Changelog

Each entry lists the topics added or changed. A bible records the `framework_version` it was
built from; when it updates, every topic added since must be decided (see `adoption.md`).

## 0.10.3 — 2026-12-25

- `tools/ship_image.py`: from a generated master to the file the game loads (resize, centre
  crop to another ratio, alpha trim, WebP q85), with a record for the shipped file that adds a
  `shipped` block to the master's record (`process/generation-record.md`). It refuses to
  upscale: a master smaller than the target is to be generated larger. No new topic; it serves
  *Shipped sizes and formats* (10). Why, from drd-game: Nano Banana paints 832x1248 at 1K and
  1664x2496 at 2K where the game loads 1024x1536, the conversion had been done by hand each
  time, and the record said nothing about it. Also measured there: a full-window painting
  shipped at 1536 px is stretched 3.3 times on a 5120x2160 monitor (the UI scale, V28, stops at
  1.75 but a `cover` background does not), and a 3:2 painting loses a third of its height on
  21:9. Nano Banana at `--resolution 4K` gives 6122x2624 for `--size 21:9` and 5440x3060 for
  `16:9`, about USD 0.145 a picture, enough for a 5120 px copy without stretching.

## 0.10.2 — 2026-12-25

- Chapter 10 template, new *Decide* entry **Generation quality by type**, a refinement of
  *Tool and model* and no new topic: which asset types get the generator's higher quality
  setting. From drd-game, whose rule "explore at medium, final at high once approved" had been
  followed for one picture of 758. A test there on the shipped format (WebP q85, full size):
  two locations redone at `high` had visibly finer paint texture than at `medium`, where
  surfaces break into coarse blotches (an edge measure up by a quarter, four times the output
  tokens); a focus scene showed no gain. So big paintings at `high`, the rest at `medium`.

## 0.10.1 — 2026-12-23

- `tools/generate_nb.py`: masked edits work, with a new option `--mask` (binary PNG, white = may
  change, black = kept; uploaded as `mask_url`, the first `--ref` is the base image, recorded with
  `role: base | mask`). No new topic. Tested in drd-game on an enemy cut-out the same day; this
  explains and replaces the 0.9.2 note that a masked edit "failed with HTTP 422 three times":
  - **Cause of the 422**: the base image had an alpha channel. The same prompt and mask passed
    at once on the picture flattened to an opaque colour (grey or RGB mask, 971x1515 or
    832x1248, all the same); every try on the RGBA base failed, with or without
    `background: transparent`. The error text ("Could not generate images") names no reason.
    The script now reads PNG and WebP headers and stops before the upload when the base has
    alpha, when the mask is not the size of the base, and when `--mask` meets
    `--background transparent`.
  - **A masked edit comes back opaque**, at the base's own size (no drop to 1K). With
    `background: transparent` it is still RGB and the request cost USD 0.13 instead of 0.07.
    Outside the mask the picture is visually the same but not pixel-exact: about 4 % of pixels
    differ by more than 1 %, at most 15/255 once 24 px away from the mask edge, up to 91/255
    inside that band. Draw the mask with a margin; composite onto the pristine base when
    exactness matters.
  - **`--background transparent` gives a true RGBA PNG**, from text alone and from an edit, with
    partial alpha in a soft cast shadow (a lantern item: 72 % of the frame fully transparent).
  - **Editing a cut-out goes without a mask**: the asset as the only `--ref`, no `--style-file`,
    "change only X, keep everything else exactly as it is", `--background transparent`. Pose,
    face, weapon and shadow held on the first try. Without `--background transparent` the model
    paints dark streaks into the transparent area (the script warns). The result is repainted at
    the model's size, so a 971x1515 source came back 832x1248 at 1K; `--resolution 2K` gave
    1664x2496 for USD 0.07.
  - So: cut-outs (enemies, items, icons) are edited unmasked and transparent; opaque pictures
    (locations, scenes, portraits on a flat ground) can take a mask. Lesson added to the chapter
    10 template; the skill names both routes.

## 0.10.0 — 2026-12-23

- **P16 Delivery: loading and cache** (10, with 11 *Platform*): a game that loads its pictures
  and sounds over a network decides what the player's device keeps between visits, what is
  fetched ahead of the screen that needs it, what a screen waits for and for how long, whether
  it plays offline, and its size budget. New *Decide* entry and a lesson in the chapter 10
  template, `production.delivery` in `tokens.yaml`. Origin: rpg-engine (2026-12-23), where
  paintings arrived after their screen and a narrator's line after its text; author's request
  to have it settled the same way in all three games.

## 0.9.2 — 2026-12-21

- `tools/generate_nb.py`, a second image generator: Google Nano Banana 3 through fal.ai's queue
  API (key `FAL_KEY` or `<Dropbox>/.secrets/fal.json`, the one `video_bakeoff.py` uses). Same
  options, prompt assembly and `<out>.gen.json` as `generate.py`, plus `--light-file` (lighting
  and mood text appended after everything else), `--mood-ref` (one finished picture sent last as
  a lighting reference; the record marks each reference `role: style | mood`) and
  `--safety-tolerance`. No new topic. Why, from drd-game (2026-12-20): the model passed every
  subject OpenAI's filter refused (crossbows, a flail, a clay fire ball; 16 of 16) and got
  mechanics right at the first try that had taken OpenAI several (a boot in a crossbow's
  stirrup, both hands on the string), but it reads a style block's "low-key, one warm light"
  loosely and paints even grey daylight. Restating the light at the end of the prompt brings
  the mood back for scenes; text alone is unreliable (a paper border, daylight leaking in), text
  plus a mood reference held on three scenes. Not for everything: an icon sheet came out
  smaller, paler and wrong in detail, a location lost its warmth in every wording, and a masked
  edit (`mask_url`) failed with HTTP 422 three times, so icons, locations and doll layers stay
  on `generate.py`. Output is PNG at the model's own sizes (832x1248 for 2:3 at 1K, not
  1024x1536); about USD 0.07 a picture.

## 0.9.1 — 2026-12-20

- `tools/generate.py`: the request carries `moderation` (new option `--moderation auto | low`,
  default `low`, the API's less restrictive content filter), and the record keeps it with the
  other parameters. No new topic. Tested the same day in drd-game on six subjects the filter
  had refused (two crossbows, a flail, a trident, a fused clay ball, an archer aiming at a
  goblin; `gpt-image-2.5-sunburst`, medium, two tries each with `auto` and with `low`): the
  outcome was the same in both modes (the crossbows, the flail and the clay ball refused every
  time as `illicit` or `violence`, the trident and the scene passed every time), so `low` is
  sent because it costs nothing, not because it was shown to help; the antique-object wording
  and plain retries (P13) stay the working answer.

## 0.9.0 — 2026-12-18

- U31 *Ammunition* (06), from drd-game (A18, 2026-12-09: arrows, bolts and sling stones
  bought by tens, one per shot, missed ones picked up after a won fight, silver fired after
  plain, enemies shoot without counting, a warning at creation), adopted by rpg-engine
  (2026-12-18), which added weapons that hold rounds: a revolver shoots from its six, reloading
  in combat costs the turn and every fight begins loaded. Which rounds come back is per round
  (an arrow yes, a bullet no). The two games answer the empty weapon differently: drd-game
  drops shooting from the choice, rpg-engine keeps the attack dimmed with why.

## 0.8.0 — 2026-12-18

Rule elements in pictures and equipment in slots, from drd-game and rpg-engine, which built
the same things a few days apart.

- V29 *Focus scenes* (03), from drd-game (`spell_scene`, `item_scene`, `attribute_scene`,
  2026-12-08 and 2026-12-09), adopted by rpg-engine (`ability_scene` 2026-12-09, `item_scene`
  2026-12-16): a painting of the element at work takes the portrait's place on a stage while
  the element is in focus. Default types `ability_scene` (attributes, skills, spells) and
  `item_scene`: 1:1 like the portrait, an anonymous figure seen from behind or the side so one
  picture serves every character, a quiet corner for the portrait medallion, and for items the
  order icon first, then the scene with the icon as its reference.
- V30 *Location marks* (03, 06), from rpg-engine (2026-12-16): the marks over a location
  painting as painted objects (`hotspot_mark`) instead of drawn glyphs, one picture per kind of
  mark, never per state; the UI greys a mark that has nothing more to give. The first mark is
  generated and the others are edits of it, so the set matches.
- U30 *Equipment slots* (06, 04), from drd-game (2026-12-09), adopted by rpg-engine
  (2026-12-17): which slots, one item each, wearing a second puts the first into the pack, rules
  between slots, creation fills free slots by itself, slots and the pack as tiles with an empty
  slot as a dashed frame with its name and a ghost icon from the new 04 family `slot`, where
  wearing happens, and a content check that reports kits wearing two items of one slot.

## 0.7.2 — 2026-12-12

- U11 *Tooltips* (07), from northward (2026-12-12): **the pin only where there is somewhere to
  go**. The pin, its dwell ring, the lock and pinning belong to tooltips that hold something to
  click: a link in their text or a way into the glossary. A plain note (an estimate, a button's
  hint) has no pin, does not lock on rest, a click on its trigger only shows it at once, and it
  goes on leaving. A followed link still pins, with the levels under it. Built the same day in
  northward, rpg-engine and drd-game (drd-game has no glossary yet, so there only tooltips with
  a link in the text have the pin).

## 0.7.1 — 2026-12-11

- U29, `process/dev-console.md`: a game the console touched autosaves into its own slot
  (`autosave-dev`) and a quick start is touched from its first autosave on, so testing never
  overwrites the player's autosave. Found in rpg-engine and drd-game the day the console landed.

## 0.7.0 — 2026-12-11

Developer console, from rpg-engine: one testing tool built the same way in every game. Also
the tools and lessons gathered since 0.6.0; U11 (tooltips) and V19 (icons, as V19a) gain one
question.

- Topic U29 (08) and `process/dev-console.md`: the shared convention. On in a development
  build and by `?dev=1`; quick start at `/dev` with a default party, a fixed seed and
  `do=line;line`; a panel on the key left of 1 with completion, history and clickable state;
  `window.gameDev` for scripts; core command names (`goto`, `time`, `give`, `take`, `money`,
  `heal`, `roll`, `fight`, `win`, `free`, `end`); typos are errors with close matches; a
  **DEV** mark on every touched game and save; looks outside the skin; commands as pure
  functions in the core. The one topic where the framework fixes the answer: a bible adds its
  own commands and never renames the shared ones. Reference implementation: rpg-engine.
- `adoption.md`: U29 adopted in rpg-engine (origin), pending for northward and drd-game.

- V19a *Inline placement* (04), from drd-game, adopted by northward (2026-12-09): an icon next
  to a number is a *label* (before the number, replaces the word) or a *unit* (after it, like a
  currency sign), never both; rows that name the quantity keep the name after the icon; full
  word in the tooltip and for screen readers; an `em` box centred on the digits with a floor.
  10 *Lessons*: silhouettes at 16 px (what survives and what blurs).

- U11 *Tooltips* (07), from northward and rpg-engine (2026-12-09): **lock and pin**. Shared
  pattern of the three games: *preview* (300 ms, closes on leaving after a short grace),
  *locked* after resting 1 s on the trigger or in the tooltip (not replaced by other triggers,
  waits 500 ms for the pointer, still closes on leaving: the Paradox lock without having to
  close every read tooltip by hand), *pinned* by a click on the trigger, a link, inside the
  tooltip or on the pin (stays until ×, Escape or a press outside). Every unpinned tooltip
  shows a pin top right, the only way to pin a button's tooltip and the clear one on touch;
  a ring round it fills while the pointer rests and is full once locked; pinned, it becomes ×.
  Mouse only, the keyboard pins with Enter on the trigger; reduced motion shows the ring's end
  state. Reference implementation: rpg-engine `apps/game/src/app/tip/`.

- 10 *Lessons from adopting games* (rpg-engine, 2026-12-08): fixing an accepted take as an
  edit with two variants, and how to prompt open parts of objects (the opening they belong
  to, the eye level, the slope of their receding edges). Acceptance checklist: one item for
  open parts. `process/generation-record.md`: optional `previous_take` for a take fixed by
  edits.

- `tools/generate_audio.py`: Stable Audio 3 API (music and fallback SFX), explicit seed always
  recorded, `--n` variants on consecutive seeds, `--dry-run`, `--balance`, `.gen.json` per
  the Audio section of `process/generation-record.md`.
- `tools/make_loop.py`: gapless loop from a generated cue (auto-cut of the model's fade-out,
  4 s equal-power seam crossfade inside the file, Ogg Opus), preview and seam level check.
  Lesson from northward's first cue: the model fades the last seconds out even when the
  prompt says "no ending"; menu cues are prompted to start in their main body (no intro).

## 0.6.0 — 2026-12-07

UI scale, from rpg-engine: on a big monitor the player had to zoom the browser.

- Topic V28 (05): how the interface follows the window like a game's resolution scaling:
  design resolution, sizes in a unit one root value scales (hairlines fixed), curve with
  floor and ceiling, never below the platform default, the player's override, what
  JS-positioned UI must do. *Decide* bullet in template 05, `tokens.yaml -> ui_scale` example.
- `adoption.md`: V28 adopted in rpg-engine (origin), pending for northward and drd-game.

## 0.5.0 — 2026-12-07

Living stills: motion derived from a committed painting, decided by the author after the
research and the two-round image-to-video bake-off in `docs/image-animation-tools-analysis.md`.

- Five motion asset types in `defaults/asset-types.yaml`: `location_ambience` (shader recipe
  over the untouched still, no pixels generated), `location_loop`, `location_settle`,
  `location_layers`, `depth_map`; each names its source still by hash in the file name and a
  reduced-motion fallback that is never "nothing".
- `process/generation-record.md`: *Motion* section with the `motion` block (source hashes,
  loop method, encode, outputs, metrics, licence line) and per-kind rules.
- Topics V27 (which kinds on which stills; 03, 09), U28 (motion budget, quality setting,
  fallbacks, still-to-video join; 09), P15 (motion production: tool and model per kind,
  end-frame policy, loop and encode post-processing, record, vendor terms; 10); *Decide*
  bullets in templates 03, 09 and 10; `tokens.yaml → motion.living_stills` and commented
  motion types under `asset_types`; `production.motion` named in 10.
- Template 10, lessons: what the bake-off showed about painted stills (end frame pins motion,
  Kling 2.6 Pro and 3.0 roles, open-ended clips for fire and water, 2 to 3 levels of darkening).
- `checklists/asset-acceptance.md`: *Motion* section.
- `tools/video_bakeoff.py`: manifest-driven comparison of image-to-video models on a game's
  own stills via fal.ai (submit, fetch, ffmpeg metrics, contact sheet, frame grids), writing
  a record per clip; stdlib plus ffmpeg. Evidence of the 2026-12-07 run under
  `docs/bakeoff/2026-12-07-image-to-video/`.
- `adoption.md`: V27, U28, P15 pending for all three games.


## 0.4.0 — 2026-12-07

What rpg-engine learnt in its first full image round (every asset type, three settings) and
the `scene` type it shares with northward.

- Default asset type `scene` (full-bleed painting behind a panel screen, quiet region for the
  panel, pools per screen, WebP q85); topic V26; *Decide* bullet in template `03-asset-types.md`.
- `shipped` field on the image defaults (paintings WebP q85 at 1536 px, portraits and enemies
  512 px PNG, items 256 px PNG, icons 64 px tiles); topic P12; *Decide* bullets in 03 and 10.
- `tools/cut-icon-sheet/`: alpha threshold for transparent renders and an icon sheet cutter
  writing a `.gen.json` per tile (Pillow); referenced from template 10, README, CLAUDE.md and
  the skill.
- Template 10: *Decide* bullets for refusals by the image API (P13) and objects at decided
  positions (P14); new section "Lessons from adopting games" with the antique-object register
  for weapons, blank documents, the 0.05 to 0.1 placement tolerance and icon sheet layouts.
- `adoption.md`: V26 origin rpg-engine and northward; P12 to P14 origin rpg-engine; pending
  elsewhere.

## 0.3.0 — 2026-12-06

Per-type style exceptions inside the style block (origin: drd-game calibration, where icons are
pen-and-ink under gouache illustrations and one `EXCEPTION for icons` sentence held in round 1).

- Topic P11 in `checklists/topics.md`; *Decide* bullet in template `10-production.md`; optional
  exception sentence in template `style-block.md`; note in template `04-iconography.md` and in
  `process/calibration.md`.
- No tool change: `generate.py` already prepends the whole block, so the record quotes the
  exception too.
- `adoption.md`: P11 origin drd-game (adopted), pending for rpg-engine and northward.

## 0.2.0 — 2026-12-06

Audio joins the bible: music, ambience, sound effects, UI sounds, voice and mix.

- New template chapter `11-audio.md` and `audio-style-block.md`; `tokens.yaml → audio` and
  `production.audio_*`; `canon/audio/` in the canon README.
- Topics A01–A14 in `checklists/topics.md`; audio section in `checklists/asset-acceptance.md`.
- Default asset types `music_track`, `stinger`, `ambience`, `sfx`, `ui_sound`, `voice_line`.
- Generation record: audio fields (`speaker`, `text`, `duration_s`, `loop_points_s`,
  `loudness_lufs`, `post_processing`).
- Calibration: audio round with a listening sheet.
- Cross-references: 03 (audio types), 07 (feedback sounds decided in 11), 09 (audio independence).
- No audio generator in `tools/` yet; records are written by hand or by a project script.
- `adoption.md`: A01–A14 pending for rpg-engine, northward, drd-game.

## 0.1.0 — 2026-12-06

Initial skeleton.

- Template chapters 00–10 (overview, visual style, colour, asset types, iconography, UI visual,
  UX layout, UX behaviour, input, accessibility and motion, production).
- `tokens.yaml` and `style-block.md` as the machine-readable half of a bible.
- `checklists/topics.md`, `checklists/asset-acceptance.md`.
- `defaults/asset-types.yaml`.
- Processes: calibration, propagation, generation record.
- `tools/generate.py` with `--style-file`, `--ref`, `.gen.json` sidecar.
- Skill `design-bible`.
