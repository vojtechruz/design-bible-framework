# Changelog

Each entry lists the topics added or changed. A bible records the `framework_version` it was
built from; when it updates, every topic added since must be decided (see `adoption.md`).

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
