# 08 Input

## Decide

- **Primary input**: mouse and keyboard first? Touch supported? Gamepad?
- **Keyboard**: global shortcuts table (open map, inventory, end turn, escape…), per-screen
  shortcuts, how shortcuts are shown (underlined letter, hint badge), rebinding yes/no, focus
  order and visible focus ring, what Tab, arrows, Enter, Space and Escape do in lists, grids
  and dialogs.
- **Mouse**: left / right / middle click meanings, double click, hover behaviour, scroll and
  zoom, context menus yes/no.
- **Drag and drop**: where it exists (inventory, party order, map tokens), what the drag
  preview looks like, valid and invalid drop targets, and the mandatory keyboard alternative.
- **Touch**: minimum target size, gestures, long press as right click.
- **Text input**: where the player types (names, notes, free-text actions), autocomplete,
  submit key.
- **Conflicts**: how game shortcuts avoid browser shortcuts.
- **Developer console**: the shared convention in `framework/process/dev-console.md` (key,
  `/dev` quick start, `window.gameDev`, core command names, DEV mark) is fixed; decide the
  game's own commands, what the state chips show, the default party and whether content has
  named checkpoints.

## Prose

<!-- Shortcut table, drag-and-drop catalogue, focus rules. -->

## Machine block

`tokens.yaml` → `input` (shortcut map, min touch target, drag thresholds).
