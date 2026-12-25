# Generation record

Every generated image has a sidecar `<image>.gen.json` written by `tools/generate.py`. Every
generated sound has the same sidecar, written by `tools/generate_audio.py` (a loop made from it
by `tools/make_loop.py` gets its own record with the source in `refs` and the steps in
`post_processing`). Every motion asset (a loop, settle clip, parallax layer, depth map
or shader recipe derived from a still) has one too, see *Motion* below. It is committed with the asset. Purpose: regenerate later with a better model or an updated style,
and audit why an image looks the way it does.

## Schema

```json
{
  "generated_at": "2026-12-06T18:20:00+00:00",
  "tool": "openai-images-api",
  "endpoint": "generations",
  "model": "gpt-image-2.5-sunburst",
  "params": { "size": "1024x1024", "quality": "high", "output_format": "png", "background": "transparent" },
  "style_file": "docs/design-bible/style-block.md",
  "style": "<text between STYLE-START and STYLE-END at generation time>",
  "subject": "<the subject prompt as written>",
  "prompt": "<the full prompt actually sent>",
  "refs": [ { "path": "docs/design-bible/canon/objects/ship.png", "sha256": "…" } ],
  "usage": { "input_tokens": 0, "output_tokens": 0 },
  "output": "item-longsword.png",
  "sha256": "<hash of the output file>",
  "notes": "",
  "asset_type": "item",
  "canon_id": null,
  "bible_version": "0.1.0"
}
```

`asset_type`, `canon_id` and `bible_version` are filled by hand or by a project skill after
generation; the script leaves them out. `notes` records rejected variants, post-processing
done, or why this variant won. A take fixed by edits may carry `previous_take` (the prompt
and notes of the take it replaced and why that one was rejected, nested for a longer chain),
so the history survives without committing rejected files. `tools/generate_nb.py` marks each
entry of `refs` with a `role`: `style`, `mood`, and for a masked edit `base` (the picture being
edited) and `mask`.

A file made from a master by `tools/ship_image.py` carries the master's record plus `shipped`:
`source` and `source_sha256` (the master), `source_size`, `crop` (box in the master, or null),
`size`, `format`, `quality`, `resample`; `output` and `sha256` then describe the shipped file.
Several shipped copies of one master (a small and a large one) each have their own record.

## Rules

- One record per committed image. Variants that were not chosen are not committed.
- A regenerated image overwrites both files; git history keeps the old pair.
- Keep `style` in the record even though it duplicates `style-block.md`: the block changes,
  the record must show what the image was made with.
- Reference images are identified by path *and* hash; a path alone goes stale.

## Audio

Same schema with these differences. `tool` and `model` name the generator or voice model;
`params` holds what that tool needs to reproduce the output (`duration_s`, `seed`, `voice_id`,
`stability`, `format`, `sample_rate`); `style` is the text between `AUDIO-STYLE-START` and
`AUDIO-STYLE-END`, or the speaker's identity line for a voice; `refs` may point to reference
audio (canon cue, voice sample) with hashes. Added fields:

```json
{
  "asset_type": "music_track",
  "speaker": null,
  "text": null,
  "duration_s": 94.2,
  "loop_points_s": [0.0, 92.8],
  "loudness_lufs": -16.3,
  "post_processing": ["trim", "loop seam crossfade 40 ms", "normalise to -16 LUFS"]
}
```

`speaker` and `text` are for voice lines (`text` is the exact spoken text). `post_processing`
lists every step applied after generation so the file can be rebuilt from the raw output.

## Motion

Added in 0.5.0 for the motion asset types (`location_ambience`, `location_loop`,
`location_settle`, `location_layers`, `depth_map`). Same schema with these differences and one
added block. The source still is the parent: it appears in `refs` with `role`
(`first_frame`, `last_frame`, `first_and_last_frame`, `plate`, `source_still`) and its sha256,
and the first eight hex digits of that hash are in the file name. `tool` names the service or
runtime (`fal-queue`, `runway-api`, `pixi-recipe`, `depth-anything-v2`), `model` the exact
model string, `params` what that tool needs to reproduce the output (`prompt`,
`negative_prompt`, `seed`, `duration`, `resolution`, `cfg_scale`, `end_image` true or false).
`post_processing` lists every step after download. `usage` or `price_estimate_usd` records
the cost.

```json
{
  "asset_type": "location_loop",
  "refs": [ { "path": "assets/locations/location-tavern.png", "sha256": "…", "role": "first_and_last_frame" } ],
  "post_processing": ["drop duplicated last frame", "xfade loop 0.75 s", "colour match to still", "encode vp9 + h264"],
  "motion": {
    "kind": "loop",
    "source_still_sha256": "…",
    "duration_s": 5.0,
    "fps": 24,
    "first_frame_sha256": "…",
    "last_frame_sha256": "…",
    "loop": { "method": "xfade", "overlap_s": 0.75 },
    "encode": { "ffmpeg": "7.1", "color": "bt709/tv", "commands": ["…vp9…", "…h264…"] },
    "outputs": [
      { "path": "assets/locations/motion/tavern__3f9a1c2e__loop.webm", "sha256": "…", "bytes": 812340, "codec": "vp9" },
      { "path": "assets/locations/motion/tavern__3f9a1c2e__loop.mp4", "sha256": "…", "bytes": 1021877, "codec": "h264" },
      { "path": "assets/locations/motion/tavern__3f9a1c2e__loop.poster.webp", "sha256": "…", "role": "poster" }
    ],
    "reduced_motion_fallback": "poster",
    "metrics": { "ssim_first": 0.957, "ssim_min": 0.955, "step_yavg_median": 0.06, "seam_yavg": 0.77, "drift_y": -1.4 },
    "license": { "terms_url": "https://fal.ai/terms", "terms_date": "2026-12-07", "plan": "fal pay-as-you-go", "commercial_ok": true, "provenance_marks": "unknown" }
  }
}
```

Per kind:

- **`loop` and `settle`** (`location_loop`, `location_settle`): everything above; a settle has
  `loop.method: none` and `motion.event` naming when it plays. `metrics` are the ffmpeg
  measures from `tools/video_bakeoff.py score` against the source still (optional but
  cheap; they are what the acceptance checklist reads).
- **`ambience`** (`location_ambience`): no video. `tool: pixi-recipe`, `params.recipe`
  (name and version of the shader recipe in the game), `params.period_s`, `params.amplitudes`
  as playtested; masks and flow maps in `refs` with `role: mask-<element>` or `flow_map`;
  `outputs` is the recipe JSON the game loads.
- **`layers`** (`location_layers`): one record per layer. `motion.depth_factor`,
  `motion.max_offset_px`, `motion.layer_index`; the plate's record is referenced with
  `role: plate`. Each layer is generated through `tools/generate.py`, so the normal image
  fields (`style`, `subject`, `prompt`) are present too.
- **`depth_map`**: `model`, `params.checkpoint` and its licence (`license.checkpoint`, must
  allow commercial use), `params.input_px`, `params.bit_depth`, `post_processing` with the blur.

Rules: a motion asset whose source still is regenerated is orphaned (hash mismatch) and is
regenerated or deleted in the same change; the raw download is kept under the game's
`assets/motion/raw/` or in cold storage with its hash in `motion.raw_sha256`; vendor marks
(C2PA, invisible watermarks) are recorded, never stripped.
