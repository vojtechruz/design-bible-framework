# Topic checklist

Every bible gives each topic one state in its README: `decided` (link to the chapter section),
`n/a` (one-line reason) or `deferred` (what triggers the decision). Unlisted topics are gaps.
A new topic is added here through `process/propagation.md` and gets a changelog entry.

## Visual

- [ ] V01 Vision sentence and three mood words (00)
- [ ] V02 Genre lineage, references with notes, anti-references (00)
- [ ] V03 Legal: protected entities, artist names, tool licence, no text in images (00)
- [ ] V04 Stylization level (01)
- [ ] V05 Rendering technique: medium, line, shading, edges, texture (01)
- [ ] V06 Light and atmosphere defaults (01)
- [ ] V07 Materials library (01)
- [ ] V08 Characters: proportions, faces, silhouettes, equipment on body (01)
- [ ] V09 Creatures and enemies: threat signalling, readability (01)
- [ ] V10 Environments: camera, depth, clutter, location types (01)
- [ ] V11 Family resemblance test written down (01)
- [ ] V12 Base palette with roles in tokens (02)
- [ ] V13 Illustration palette and saturation/value rule (02)
- [ ] V14 Semantic colours: positive/negative, feedback levels, rarity, damage types, factions, health (02)
- [ ] V15 Dark/light modes (02)
- [ ] V16 Asset types used, dropped, added (03)
- [ ] V17 Per-type size, background, composition, naming, folder (03)
- [ ] V18 Icon families and construction rules (04)
- [ ] V19 Icon states and backgrounds (04)
- [ ] V20 Typography scale and faces (05)
- [ ] V21 Surfaces, frames, elevation, radius (05)
- [ ] V22 Control looks and states (05)
- [ ] V23 Illustration meets UI (05)
- [ ] V24 Spacing scale and decoration budget (05)
- [ ] V25 Empty, loading, error visuals (05)

## UX

- [ ] U01 Screen skeleton: zones and their contents (06)
- [ ] U02 Screen list with skeleton variant per screen (06)
- [ ] U03 Navigation model, back and escape per screen type (06)
- [ ] U04 Modality rules (06)
- [ ] U05 Breakpoints and what collapses (06)
- [ ] U06 Density and layout persistence (06)
- [ ] U07 Dialog types, button placement, Enter/Escape (07)
- [ ] U08 Default and destructive actions (07)
- [ ] U09 Feedback hierarchy and channels, message log (07)
- [ ] U10 Input validation timing and presentation (07)
- [ ] U11 Tooltips: trigger, delay, size; persistent tooltips; hyperlinks between topics; glossary source (07)
- [ ] U12 Undo vs confirmation (07)
- [ ] U13 Selection model (07)
- [ ] U14 Empty, loading, error states behaviour (07)
- [ ] U15 Save and autosave (07)
- [ ] U16 Help and rules access (07)
- [ ] U17 Primary input and supported devices (08)
- [ ] U18 Keyboard shortcuts, focus order, focus ring (08)
- [ ] U19 Mouse semantics and context menus (08)
- [ ] U20 Drag and drop scope, previews, targets, keyboard alternative (08)
- [ ] U21 Touch targets and gestures (08)
- [ ] U22 Text input places and submit behaviour (08)
- [ ] U23 Contrast minimums and colour independence audit (09)
- [ ] U24 Text scaling (09)
- [ ] U25 Reduced motion and timing controls (09)
- [ ] U26 Screen reader scope, alt text source (09)
- [ ] U27 Motion language (09)

## Audio

- [ ] A01 Audio vision: role of sound, three mood words, silence policy (11)
- [ ] A02 Legal: no existing compositions or motifs, no "in the style of", voice likeness consent, generator licence (11)
- [ ] A03 Music identity: instrumentation, tempo, tonality, texture, production; family resemblance test for tracks (11)
- [ ] A04 Music state map: states → cues, transitions, stingers (11)
- [ ] A05 Loops, length, repetition and variation strategy (11)
- [ ] A06 Ambience per location type and its relation to music (11)
- [ ] A07 SFX families, material palette, variants per action (11)
- [ ] A08 UI sounds as the audio twin of feedback levels and semantic meanings (02, 07, 11)
- [ ] A09 Voice: narrator, NPC voice, source, voice identity per speaker, language, captions (11)
- [ ] A10 Mix: loudness targets, ducking, channels, default volumes, mute memory (11)
- [ ] A11 Platform: start after first gesture, formats, size budget, preload (11)
- [ ] A12 Audio accessibility: visual twin for every informative cue, muted play possible (09, 11)
- [ ] A13 Audio asset types, folders, naming, records, canon tracks and voice samples (03, 10, 11)
- [ ] A14 Audio calibration round done and documented (process/calibration.md)

## Production

- [ ] P01 Tool, model, licence, cost notes (10)
- [ ] P02 Style block exists and is dated (10)
- [ ] P03 Prompt template and asset-type additions (10)
- [ ] P04 Canon index with IDs and ref mapping (10, canon/)
- [ ] P05 Folders, naming, what is committed (10)
- [ ] P06 Regeneration policy (10)
- [ ] P07 Acceptance checklist in use (10)
- [ ] P08 Allowed post-processing (10)
- [ ] P09 Calibration round done and documented (process/calibration.md)
- [ ] P10 `framework_version` recorded; adoption.md row exists
- [ ] P11 Per-type style exceptions declared inside the style block, or none (10)
