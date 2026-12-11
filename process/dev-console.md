# Developer console

A testing tool every adopting game builds the same way from the outside, so the author and
Claude drive three games with one habit. Each game implements it over its own core; nothing
is shared but this convention. Topic **U29** (chapter 08). Reference implementation:
rpg-engine `packages/core/src/dev.ts` and `apps/game/src/app/dev/` (described in its
`docs/engine.md`, "Developer console").

It is the one place where the framework fixes the answer and not only the question: a testing
tool is worth more when it is identical than when it suits the game. A bible may add to the
convention, never rename what is here.

## Fixed in every game

**When it is on.** Always in a development build. In a built game `?dev=1` in the address
turns it on for that browser (remembered in local storage), `?dev=0` off again. Off means
off: no key, no route, no handle.

**Three ways in, one set of commands.**

1. **Quick start**: the address `/dev` (and `/dev/<content id>` where a game has more than one
   world or adventure) starts a game with a default party and goes straight to play, past the
   menu and character creation. Query parameters: `party=a,b`, `seed` (default `dev`, so two
   quick starts roll the same dice), `do=line;line` (console lines run before the game shows),
   plus the game's own selectors. The default party is taken from content, never hard-coded.
2. **The console**: the key left of 1 (`KeyboardEvent.code === 'Backquote'`, whatever the
   layout prints on it) opens and closes a panel over the lower part of the screen; Escape
   closes it too. A command line with Tab completion and ↑/↓ history; beside it the current
   state as things to click (each click is a command). While the console has the focus no game
   shortcut fires; the key does nothing while the player types in a game field.
3. **Scripts**: `window.gameDev` with `run(line)` (async, resolves to `{ ok, lines }`),
   `state()`, `ids()`, `start(options)` and `help()`. Browser tests use this, not the panel.

**Core command names.** A game implements those that mean something in it, under exactly
these names, and adds its own beside them:

| Command | Meaning |
| --- | --- |
| `goto <place>` | move the party |
| `time <amount>` | advance the game clock in the game's base unit |
| `give <item> [n]`, `take <item> [n]` | inventory |
| `money <n>` | add or remove currency |
| `heal` | everyone back to full and free of conditions |
| `roll <n> [n…]` | queue results for the next rolls of the game's main die; the dice themselves stay untouched |
| `fight <id>`, `win` | start an encounter; end the running one as won, loot included |
| `free` | drop whatever is pending (dialogue, event, fight) |
| `end <id>` | reach an ending |
| `start`, `state`, `ids <kind>`, `help`, `clear` | the app's own: restart, print state, list ids, list commands, empty the panel |

`@2` in front of a line names the acting party member. Where the game has content effects,
the commands are those effects under short names and a generic `effect <json>` takes any of
them, so new content needs no console work.

**Errors.** Ids are checked against the loaded content. A typo is an error naming the close
matches, never a silent no-op.

**The DEV mark.** A game state the console touched says so for good: a flag in the state, a
**DEV** badge in a corner of the game and on the save card. A quick start counts as touched
from its first autosave on. A touched game autosaves into a slot of its own (`autosave-dev`),
never over the player's autosave: testing on the deployed game must not cost a real playthrough.

**Looks.** Outside the skin: one plain dark panel, a monospaced face at a fixed size, no
tokens from the bible, not scaled by the UI scale, English only. It must never pass for part
of the game, and a broken skin must not hide it.

**Where the commands live.** In the core, next to the actions, as pure functions over the
state (parse, run, complete), so unit tests can use them without a browser.

## Left to the game

- The game's own commands (acts, flags, spells, weather, light…) and what the state chips show.
- The meaning of the default party and the extra quick-start selectors.
- Checkpoints: named jump targets in content that level the state (a place plus the effects a
  fair playthrough would have left behind). Recommended once jumps into later content leave
  the state inconsistent; no shared shape yet.

## In the bible

Chapter 08 gets the key in the shortcut table; chapter 05 one paragraph that the console sits
outside the skin; the README marks U29 `decided` with a link to the game's own description of
its commands.
