# Calibration

Find the style from samples, then describe it. Writing a long bible first and generating
afterwards produces a bible nobody follows.

## Round

1. **Hypothesis** (half a page): mood words, stylization level, rendering technique guess,
   palette guess with hex values, light. Write it as a draft style block; if one asset type
   needs another technique, put it in the same block as an `EXCEPTION for <type>` sentence
   (10) and include that type in the test set.
2. **Test set**: the same subjects for every candidate style, covering the asset types the
   game needs. Default set, adjust to the game:
   - one portrait (a named character),
   - one item (a weapon or tool),
   - one location (an establishing shot),
   - one enemy or creature,
   - one icon sheet (six status icons on one image),
   - one UI mock prompt (a panel with a portrait and buttons; or a hand-made HTML mock).
3. **Generate** each subject at `--quality medium`, two variants, with the draft style block.
   Store in a scratch folder, never in the repo.
4. **Contact sheet**: put all variants side by side (one HTML page or image grid). Judge:
   - do the six subjects look like one game?
   - does each read at its target size?
   - is anything fighting the mood words?
5. **Pick or adjust**: either choose winners for every subject, or change the hypothesis
   (one variable at a time: palette, line, shading…) and run another round. Two to four
   rounds is normal.
6. **Promote**: winners go to `canon/style/` with their records; write chapters 01 and 02
   *from the winners*; finalise `style-block.md` and date it.
7. **Family resemblance test**: write the sentence that explains why the winners belong
   together. It goes into 01 and into the acceptance checklist.

## Later rounds

Re-run a reduced round (three subjects) whenever the style block changes, or before switching
to a new model version. Compare against the current canon, not against memory.

## Audio round

Same shape as the image round, run once chapter 11 has a hypothesis (draft audio style block
and a draft state map). Test set, adjust to the game:

- one exploration cue and one combat cue (do they belong to the same game?),
- one stinger (victory),
- one ambience bed for the most common location type,
- one SFX family sample (three variants of one action, e.g. a sword hit) and one UI sound
  set (success, warning, error),
- if the game has voice: one line per planned speaker type with two candidate voices each.

Generate at the tool's cheapest setting, two variants each, into a scratch folder. Judge on a
*listening sheet* (one page with players for all variants, played in the order of the state
map): does the soundtrack sound like one game, does every cue read as its state without a
label, do UI sounds sit under the music without fighting it, does the loop seam hold three
times? Winners go to `canon/audio/` with their records; write 11 from the winners, finalise
`audio-style-block.md` and the cast table, date them.
