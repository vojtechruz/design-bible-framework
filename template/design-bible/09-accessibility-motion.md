# 09 Accessibility and motion

## Decide

- **Contrast**: minimum ratios for text and for UI controls; where decorative low contrast is
  allowed (never on information).
- **Colour independence**: every meaning carried by colour has a second cue (icon, label,
  pattern, position). Audit list of semantic colours from 02.
- **Text size**: minimum body size, whether the player can scale text, what breaks at 150 %.
- **Reduced motion**: which animations are off under `prefers-reduced-motion`; nothing
  essential may be conveyed by motion alone.
- **Screen readers**: how far the game goes (full support, menus only, none) and what that
  means for images (alt text source) and live regions (combat log).
- **Timing**: anything timed (dialog auto-close, turn timers) can be extended or disabled.
- **Audio independence**: no information is carried by sound alone; every informative cue
  has a visual twin, voice has captions, and the game is fully playable muted (details in 11).
- **Motion language**: durations, easing, what animates in the UI (panels, hover, feedback,
  damage numbers) so additions stay consistent.
- **Living stills** (0.5.0): whether location and scene paintings move at all, and how, per
  kind from 03: shader ambience as the default on every still, image-to-video loops only on
  screens the bible names (title, selected locations), settle clips for which events, parallax
  for which scenes. Decide the budget: one decoding video loop on screen at a time, the size
  cap per clip (default 1 MB per 5 to 6 s), the quality setting the player gets (video and
  shaders on, off, quality level) and the target devices it is tuned for, and the fallbacks:
  under reduced motion a loop shows its poster, a settle shows its end still, ambience and
  parallax rest; the still is always the poster and the first thing painted, the video joins
  it with a short crossfade so nothing pops.

## Prose

<!-- Decisions and the audit table. -->

## Machine block

`tokens.yaml` → `accessibility` (contrast minimums, text scale range) and `motion`
(durations, easing names, `living_stills`: default kind, screens with video, one-loop rule,
size cap, quality setting, reduced-motion fallbacks).
