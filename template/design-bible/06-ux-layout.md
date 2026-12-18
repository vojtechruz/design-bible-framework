# 06 UX layout

The skeleton every screen hangs on. Decide it once; a screen that needs something else is a
propagation candidate or a documented exception.

## Decide

- **Screen skeleton**: the fixed zones and their order (example: status bar top, main window,
  page-specific bar bottom, command buttons in a right rail). For each zone: what belongs
  there, what never does, fixed or scrolling, min/max size.
- **Screen types**: list the screens the game has (main view, inventory, character, map,
  combat, dialogue, settings, menus…) and which skeleton variant each uses.
- **Navigation model**: how the player moves between screens (tabs, stack with back, modal
  overlays, hub and spokes), what "back" and "escape" do on every screen type, where the
  current location is shown.
- **Modality**: what may be modal (blocks the rest) and what is a non-blocking panel.
- **Responsiveness**: breakpoints; for each, what collapses, hides, stacks or moves (rails
  become drawers? side-by-side becomes tabs?). Minimum supported viewport and what happens
  below it.
- **Equipment slots** (0.8.0, U30): whether characters wear things in slots or only carry a
  list; which slots exist and what each takes; one item per slot and what wearing a second does
  (the first goes to the pack); rules between slots (a two-handed weapon puts away the shield);
  how a bought item finds its slot at creation; how slots and the pack are drawn (tiles, an
  empty slot as a dashed frame with its name and a ghost icon from 04's `slot` family); where
  wearing and putting away happen (creation, the sheet, never in combat?) and by which input;
  how content that breaks the rule is reported.
- **Ammunition** (0.9.0, U31): whether ranged weapons count what they fire; whether a weapon
  shoots from the carried stack (a bow) or holds rounds and must be reloaded (a revolver), what
  a reload costs in combat and whether fights begin loaded; which missed rounds are picked up
  after a won fight and which are spent; the order rounds of one type are fired in (plain
  arrows before silver); whether enemies count; where the count is shown (the attack, the fight
  log, the sheet's slot tile); whether an empty weapon leaves the list or stays dimmed with
  why; how rounds are sold (packs) and listed in kits (pieces); the warning at creation and the
  content check for a weapon with nothing to fire.
- **Density**: comfortable vs compact, and whether the player can choose.
- **Persistence**: what layout state survives (open panels, scroll positions, column widths).

## Prose

<!-- Skeleton diagram (ASCII or image in canon/ui/), zone table, screen list, breakpoint table. -->

## Machine block

`tokens.yaml` → `layout` (zones, breakpoints, min viewport).
