# cut-icon-sheet

Post-processing for transparent renders and icon sheets (template `10-production.md`,
"Post-processing" and "Icon sheet cutter"). Python 3 with Pillow (`pip install pillow`); unlike
`generate.py` these scripts are not stdlib-only. Origin: rpg-engine, 2026-12-07.

- `alpha_threshold.py in.png [out.png]`: removes the faint low-alpha fringe the image model
  leaves around shapes on a transparent background (alpha below 40 becomes 0, 200 and above
  becomes 255, the band between is stretched to a 0..255 ramp; colours untouched). Use it on
  every transparent render: items, enemies, icon sheets.
- `cut_icon_sheet.py --sheet <sheet.png> --family <family> --names a,b,c,... --out-dir <dir>`:
  applies the threshold, finds the icons on a 3 x 2 sheet (any `--grid`, e.g. `3x1`, `2x2`) by
  the empty gutters between them (equal cells as the fallback), fits each into a 64 px tile
  (`--size`) with 6 px of margin (`--padding`) and writes `icon-<family>-<subject>.png` with a
  `.gen.json` record that points back at the sheet, its record and hash and the cell it came
  from. Names come in the order the subject prompt listed the icons (left to right, top to
  bottom). `--asset-type` and `--canon-id` go into the record; `--force` overwrites tiles.

The sheet and its record stay committed as the source; the tiles are what the game loads.

Example from a game repo that has the framework as a submodule:

```
python docs/design-bible/framework/tools/cut-icon-sheet/cut_icon_sheet.py \
  --sheet assets/icons/icons-status.png \
  --family status --names shaken,wounded,old-wound,nightmares,aiming,overloaded \
  --out-dir assets/icons
```
