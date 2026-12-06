# Generation record

Every generated image has a sidecar `<image>.gen.json` written by `tools/generate.py`. Every
generated sound has the same sidecar, written by hand or by a project script until the
framework has an audio tool. It is committed with the asset. Purpose: regenerate later with a better model or an updated style,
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
done, or why this variant won.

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
