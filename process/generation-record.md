# Generation record

Every generated image has a sidecar `<image>.gen.json` written by `tools/generate.py`. It is
committed with the image. Purpose: regenerate later with a better model or an updated style,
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
