# Asset acceptance checklist

Run before an image or sound is committed. The *Content*, *Style*, *Asset type* sections are for
images; audio has its own section at the end; *Files* applies to both. A failed item means regenerate or post-process (only the
steps 10-production allows). Note the outcome in the record's `notes`.

## Content

- [ ] Shows exactly the subject requested; nothing extra (hands, scenery, second subject).
- [ ] No text, letters, numbers, logos, watermarks, signatures.
- [ ] No recognisable protected entity or signature design.
- [ ] If the subject is a canon object: every detail listed in its canon entry matches.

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
