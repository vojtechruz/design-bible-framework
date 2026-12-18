# 03 Asset types

Every image and motion asset in the game belongs to exactly one asset type. Types are predefined in
`framework/defaults/asset-types.yaml`; this chapter lists which ones the game uses and what it
overrides. Audio asset types (`music_track`, `stinger`, `ambience`, `sfx`, `ui_sound`,
`voice_line`) come from the same file; which of them the game uses is decided in 11 and
listed under `asset_types` as well.

## Decide

- Which default types are used, which are dropped, which new ones are needed (a new type is a
  propagation candidate).
- Per type: size and aspect ratio, transparent or opaque background, composition rule
  (cropping, view angle, margin), what must *not* appear (text, borders, multiple subjects),
  how many variants per subject, where the files live and how they are named.
- Which types share a camera or lighting so they can sit side by side (items next to portraits
  in an inventory, enemies next to the party in combat).
- **Scene paintings** (`scene`, 0.4.0): whether panel screens (title, settings, prologue,
  chapter breaks) sit on a full-bleed painting, which screens use one, where the panel sits and
  therefore which region of the painting stays quiet, and whether each screen draws from a pool.
- **Shipped files** (0.4.0): the format and pixel size the game actually loads per type, as
  opposed to the generation size; whether the generator's master is committed or only the
  record that can regenerate it; what the game shows when a declared file is missing.
- **Focus scenes** (0.8.0, V29): whether rule elements get a painting of the element at work
  that takes the portrait's place on a stage while the element is in focus (`ability_scene` for
  attributes, skills or spells, `item_scene` for items); which elements have one and which fall
  back to the small picture; the figure rule that lets one picture serve every character (seen
  from behind, face hidden); the quiet corner for the medallion; the order icon first, then the
  scene with the icon as its reference.
- **Location marks** (0.8.0, V30): whether the marks on a location painting are drawn glyphs
  (04) or painted objects (`hotspot_mark`), one per kind of mark; how a set is kept matching;
  which states the UI shows over one picture (spent, glimpsed) instead of extra pictures.
- **Motion types** (0.5.0): which of `location_ambience` (shader recipe over the untouched
  still), `location_loop` (image-to-video living painting), `location_settle` (one-shot clip
  ending on the still), `location_layers` (parallax planes) and `depth_map` the game uses, on
  which stills (title, selected locations, every location), and what each kind falls back to
  under reduced motion. A motion asset is a derivative of one committed still and carries its
  hash in the file name; the default policy is shader ambience everywhere and video only where
  the bible names the screen (09 decides the budget, 10 the production).

## Prose

<!-- Per used type: one paragraph plus a canon example link. -->

## Machine block

`tokens.yaml` → `asset_types` lists the used types as `name: {inherit: default, overrides…}`.
