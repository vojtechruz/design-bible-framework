# 04 Iconography

Icons (skills, stats, statuses, actions, map markers) follow different rules from illustrations:
they must read at 16–32 px, in a row of twenty, and in two states (normal, disabled). AI
generation is weakest here, so the rules are strict.

## Decide

- **Families**: which icon families exist (stat, status/effect, skill/action, item category,
  map marker, UI control, and `slot`: the ghost of an empty equipment slot, 0.8.0, U30) and
  whether they share one visual language or differ on purpose.
- **Grid and sizes**: design size (e.g. 64 px), display sizes, padding inside the box.
- **Construction**: silhouette-first, stroke width or filled shapes, perspective (flat frontal
  vs 3/4), outline yes/no, maximum number of colours per icon. If icons use a different
  technique from 01, it is declared as an exception in the style block (see 10).
- **Backgrounds**: none, flat disc, framed tile; how rarity or state changes the frame.
- **Colour**: do icons use semantic colours (02) or stay monochrome with colour on the frame?
- **States**: normal, hover, active, disabled, locked, cooldown. What changes.
- **Source of truth**: generated as a sheet and cut, or one per icon? SVG or PNG?
- **Inline placement** next to numbers: which families are *labels* (stand for the name of a
  quantity: before the number, replacing the word or abbreviation, `[str] 2`) and which are
  *units* (stand for a unit: after the number, like a currency sign, `70 [gold]`); never both
  for one icon. Where a row or column already names the quantity in words, the icon precedes
  the name and the value holds only the number. The full word stays in the tooltip and for
  screen readers. Vertical alignment: an icon box in `em` centred on the digits
  (`vertical-align: middle`), with a floor so it does not vanish in small type.

## Prose

<!-- Per family: description, canon sheet link, naming. -->

## Machine block

`tokens.yaml` → `icons` (families, grid, sizes, stroke, max colours).
