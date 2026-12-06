# Changelog

Each entry lists the topics added or changed. A bible records the `framework_version` it was
built from; when it updates, every topic added since must be decided (see `adoption.md`).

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
