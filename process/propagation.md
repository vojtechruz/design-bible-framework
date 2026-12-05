# Propagation

What happens when work on one game turns up a need the bible does not cover: a UI pattern
(persistent tooltips, drag and drop), a new asset type (map tiles), a new semantic colour, a
new production rule.

## Steps

1. **Decide locally first.** The game that hit the need decides it in its own bible and ships.
   Nothing waits for the framework.
2. **Classify.** Is it generic (another game could plausibly need the same decision) or
   specific (only makes sense here)? Specific stays local. Generic continues.
3. **Propose to the framework.** In `design-bible-framework`:
   - add the topic to the right template chapter's *Decide* list (neutral wording, no style),
   - add a line to `checklists/topics.md` with the next free ID,
   - if it is an asset type, add it to `defaults/asset-types.yaml`,
   - add a `CHANGELOG.md` entry under a new version and bump `VERSION`,
   - add a column or row in `adoption.md`: the originating game `adopted`, the others `pending`.
4. **Bubble to sister games.** In each other game, when its session next touches the bible or
   the related area: update the submodule, read the changelog, set the topic to `decided`,
   `n/a` or `deferred` in the bible's README, and update `adoption.md` here.
5. **Never force a style.** Propagation carries the *question* ("how do tooltips pin?") and
   the *structure* of the answer, not the answer itself.

## Claude's role

When working in any adopting game and a screen or asset needs something the bible lacks,
Claude says so, proposes the local decision, and offers step 3 as a follow-up in the framework
repo. Claude does not edit a sister game's bible from another game's session.
