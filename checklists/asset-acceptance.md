# Asset acceptance checklist

Run before an image, sound or motion asset is committed. The *Content*, *Style*, *Asset type*
sections are for images; audio and motion have their own sections at the end; *Files* applies
to all. A failed item means regenerate or post-process (only the
steps 10-production allows). Note the outcome in the record's `notes`.

## Content

- [ ] Shows exactly the subject requested; nothing extra (hands, scenery, second subject).
- [ ] No text, letters, numbers, logos, watermarks, signatures.
- [ ] No recognisable protected entity or signature design.
- [ ] If the subject is a canon object: every detail listed in its canon entry matches.
- [ ] Open or moving parts (drawers, doors, lids, hatches) come out of their own opening and
      recede to the same vanishing point as the object, on the right side of the eye level
      (10, lessons).

## Style

- [ ] Passes the family resemblance test from 01 next to two canon images.
- [ ] Stylization level, line and shading match the style block.
- [ ] Light direction and atmosphere match the defaults or the stated exception.
- [ ] Colours stay inside the illustration palette rule; accents only where allowed.

## Asset type

- [ ] Size and aspect ratio per `tokens.yaml`.
- [ ] Background as specified (transparent edge clean, no halo; or the stated flat colour).
- [ ] Composition rule met (crop, view angle, margin); nothing important touches the edge.
- [ ] Reads at its smallest display size (icons: 16 px; portraits: list thumbnail).

## Files

- [ ] File name follows the pattern; placed in the type's folder.
- [ ] `.gen.json` present, `notes` filled if anything was unusual.
- [ ] Drafts and rejected variants are not in the repo.
- [ ] If this image becomes canon: canon index updated with ID and description.

## Audio

- [ ] Instrumental unless it is a voice line: no vocals, lyrics or stray speech; no recognisable
      existing motif.
- [ ] Passes the family resemblance test of 11 next to the canon cue of the same type.
- [ ] Instrumentation, tempo and texture inside the music identity; mood words hold.
- [ ] Loop seam inaudible (play the loop three times); length inside the type's range.
- [ ] Loudness measured and inside the channel target of `tokens.yaml → audio.mix`; no clipping;
      tail does not cut off.
- [ ] UI sound: under the length limit, same family as the other UI sounds, direction of pitch
      matches its feedback level.
- [ ] Voice line: matches the speaker's identity words and canon sample; text matches the line;
      no music or effects baked in; caption text present in the game data.
- [ ] A visual twin exists in the game for every informative cue this sound carries.

## Motion

- [ ] The source still is committed, its sha256 is in `refs` and its first eight hex digits are
      in the file name; the record has the `motion` block (`process/generation-record.md`).
- [ ] Loop or settle: frame 0 passes the family resemblance test next to the still (SSIM
      against the still 0.93 or better in `motion.metrics` when measured); brushwork, edges and
      palette hold through the clip; nothing new appears (objects, people, text, marks) and the
      camera does not move.
- [ ] Only the element named in the prompt moves; painted shapes do not morph or melt.
- [ ] Loop: plays three times without a visible seam; a settle ends on the still exactly.
- [ ] Encoded in the shipped formats with the type's colour tags; poster and last frame taken
      from the encoded stream, not from the still; size inside the type's budget.
- [ ] The reduced-motion fallback of the type is in place and the still is painted first.
- [ ] Ambience: the recipe's period and amplitudes are in the record; the untouched still is
      the base texture; the loop is exact (every oscillation an integer fraction of the period).
- [ ] Layers and depth map: no hallucinated fill behind a cut-out, no tearing at painted edges
      at the maximum offset; the depth checkpoint licence allows commercial use.
- [ ] Vendor terms line present (`motion.license`); provenance marks recorded, not stripped.
