# Canon

Canonical reference images: the images every later image is checked against and generated
from (`--ref`). Only approved images live here, each with its `.gen.json`.

## Folders

- `references/` — external references from 00-overview (with source and what to take from each).
- `style/` — the calibration winners: one per asset type, the definition of the game's look.
- `objects/` — recurring objects (the ship, the party, iconic items, the main villain): one
  entry each, used as `--ref` whenever the object appears again.
- `materials/` — crops showing how each material reads (optional until needed).
- `ui/` — screenshots or mocks that define the UI look and the screen skeleton.

## Index

| ID | Type | File | Description | Use as ref for |
| --- | --- | --- | --- | --- |
| style-portrait | portrait | style/portrait.png | calibration winner, round N | every portrait |
| obj-<name> | item | objects/<name>.png | <what it is, distinguishing details> | any image showing it |

Rules: an object gets an ID the first time it appears in a second image. The description lists
the details that must stay the same (colour, shape, damage, insignia). A canon image is
replaced only by a conscious decision noted in the bible's changelog; old versions live in git.
