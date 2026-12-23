# Adoption matrix

Which game has taken which framework version and which topics are still open there. Updated by
the game's session after it updates the submodule (see `process/propagation.md`).

States: `adopted` (bible decided, n/a or deferred the topic), `pending` (framework has it, bible
has not looked), `origin` (the game that brought the topic in).

## Games

| Game | Repo | Bible path | framework_version | Bible status |
| --- | --- | --- | --- | --- |
| rpg-engine | `C:\projects\rpg-engine` | `docs/design-bible/` (engine layer) + `docs/design-bible/universes/<id>/` (one skin per universe: lovecraft, drift, gaslight) | 0.10.0 | calibrated (0.10.0 on 2026-12-23, P16 its own; 0.9.2 on 2026-12-21 and 0.9.1 on 2026-12-20, tool changes with no topic; adopted 2026-12-06; engine layer decided, lovecraft and drift skins calibrated the same day; audio decided on paper, audio calibration deferred; 0.4.0 topics are its own, first full image round 2026-12-07; 0.5.0 topics decided 2026-12-07; V28 and U29 its own; 0.7.2 on 2026-12-12 with the U11 pin rule built; 0.8.0 on 2026-12-18, V30 its own; 0.9.0 the same day, U31 adopted from drd-game with loaded weapons added) |
| northward | `C:\projects\northward` | `docs/design-bible/` | 0.5.0 | calibrated (round 1, 2026-12-06; 0.4.0 and 0.5.0 topics decided 2026-12-07; submodule at 0.10.0 (2026-12-23, P16 decided and built; 0.9.2 on 2026-12-21 for `generate_nb.py`; 0.9.1 on 2026-12-20 for the `moderation` option of `generate.py`; at 0.7.2 since 2026-12-12, origin of its U11 pin rule) and U29 built 2026-12-11, `framework_version` stays 0.5.0 until V28 is decided; audio deferred) |
| drd-game | `C:\projects\drd-game` | `docs/design-bible/` | 0.7.2 | calibrated (round 1, 2026-12-06; 0.4.0, 0.5.0 and 0.6.0 topics decided 2026-12-07; 0.7.0 on 2026-12-11 with the developer console built, 0.7.1 the same day with the developer autosave slot; 0.7.2 on 2026-12-12 with the U11 pin rule built; submodule at 0.10.0 (2026-12-23, P16 decided and built; 0.9.2 on 2026-12-21 for `generate_nb.py`, whose light block for scenes is `light-block-nb.md` here; 0.9.1 on 2026-12-20 for the `moderation` option of `generate.py`), `framework_version` stays 0.7.2 until V30 is decided; audio deferred) |

## Topics added after 0.1.0

Topics in 0.1.0 are covered by the bible's own topic list. Every later topic gets a row here.

| Topic ID | Added in | Origin | rpg-engine | northward | drd-game |
| --- | --- | --- | --- | --- | --- |
| A01 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A02 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A03 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A04 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A05 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A06 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A07 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A08 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A09 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A10 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A11 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A12 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A13 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| A14 | 0.2.0 | framework (author request) | pending | adopted (deferred) | adopted (deferred) |
| P11 | 0.3.0 | drd-game (icons as ink line under gouache) | pending | adopted (icons as pen-and-ink under oil) | origin, adopted |
| V26 | 0.4.0 | rpg-engine and northward (title and settings scenes) | origin, adopted | origin, adopted | adopted (deferred until the first main-menu painting) |
| P12 | 0.4.0 | rpg-engine (shipped sizes, first full image round) | origin, adopted | adopted (framework defaults; masters not committed) | adopted (framework defaults; build step not written) |
| P13 | 0.4.0 | rpg-engine (antique-object register for weapons) | origin, adopted | adopted (deferred until the first refusal) | adopted (antique-object register as starting wording) |
| P14 | 0.4.0 | rpg-engine (hotspot objects placed by the prompt) | origin, adopted | adopted (n/a) | adopted (n/a) |
| V27 | 0.5.0 | framework (author request; image-to-video research and bake-off 2026-12-07) | adopted (ambience everywhere, loops on title pool and universe-named locations, none named yet) | adopted (ambience everywhere, loops on title pool and listed locations) | adopted (ambience everywhere, loop on menu and opted-in locations) |
| V28 | 0.6.0 | rpg-engine (UI scale on big monitors) | origin, adopted (rem, 1920 px = 1:1, 1x to 1.75x, Settings override) | pending | adopted (rem, 1920 px = 1:1, 1x to 1.75x, override on the title screen and in the in-game menu) |
| U28 | 0.5.0 | framework (author request; same) | adopted | adopted | adopted |
| P15 | 0.5.0 | framework (author request; same) | adopted (fal, Kling 2.6 Pro loops, Kling 3.0 open fire and water) | adopted (fal, Kling 2.6 Pro loops, Kling 3.0 open fire and water) | adopted (fal, Kling 2.6 Pro loops, Kling 3.0 portraits and open fire) |
| U29 | 0.7.0 | rpg-engine (developer console as a proof of concept, 2026-12-11) | origin, adopted (commands over content effects, forced d100 rolls; checkpoints planned) | adopted (built 2026-12-11: commands over the rules engine plus `effect <json>` for any event outcome, forced d100 through one hook where every resolution takes its dice; `fight` and `win` n/a, no encounters; default crew drawn from content by the fixed seed, `party=` names and `ship=` as selectors; own commands for sailing, the winter and the ice, weather, ship sections, needs, conditions, traits, keepsakes, origins, stations ashore, events; touched games autosave into `autosave-dev`; checkpoints not built) | adopted (built 2026-12-11: commands over the rules core plus `effect <json>`, forced dice of every size through one hook on the dice, `k6:4` / `k%:100` entries wait for their die; default party as a content file; own commands for level, xp, hp, mana, spells, states, light, flags; touched games autosave into `autosave-dev`; checkpoints not built) |
| V29 | 0.8.0 | drd-game (`spell_scene`, `item_scene`, `attribute_scene`) | adopted (`ability_scene` for attributes and skills, `item_scene` for items, in the creation stage and on the sheet) | pending | origin, adopted |
| V30 | 0.8.0 | rpg-engine (brass plaques for clue and area marks, 2026-12-16) | origin, adopted | pending | pending |
| U30 | 0.8.0 | drd-game (four slots, light in the second hand, 2026-12-09) | adopted (hand, ranged, armour; ghost icons per universe; content check; 2026-12-17) | pending | origin, adopted |
| U31 | 0.9.0 | drd-game (A18 arrows, bolts and sling stones, 2026-12-09) | adopted (stack and loaded weapons, reload for a turn, fights begin loaded, recoverable and reserve rounds per item, empty attack dimmed with why, packs in the shop, creation warning, content check; 2026-12-18) | pending | origin, adopted (stack only: no weapon holds rounds; shooting leaves the choice when empty; thrown weapons come back after victory) |
| P16 | 0.10.0 | rpg-engine (paintings and voice lines arriving late, 2026-12-23) | origin, adopted (content-hash addresses served immutable, saves keep plain addresses; the place, the effects and the neighbouring places fetched ahead three at a time, neighbours skipped on a metered or 2G line; a game's first screen and the narrator wait up to 6 s for the painting and the opening lines; no service worker yet) | adopted (built 2026-12-23: one cache header for `assets/`, ten minutes fresh then shown at once and checked behind the screen, no content-hash addresses because the addresses sit in some thirty templates and two style sheets; music, voice, the sea's beds, the places one passage away and the next act fetched ahead; no screen waits) | adopted (built 2026-12-23: content-hash addresses kept 30 days, not immutable because the single-page fallback answers a missing file with `index.html` under the same header, saves keep plain keys; pictures only, the game has no sound files yet; the room, the party, the talks and possible fights, then the neighbouring rooms fetched ahead three at a time, neighbours skipped on a metered or 2G line; no screen waits; no offline play) |
