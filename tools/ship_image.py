#!/usr/bin/env python3
"""Turn a generated master image into the file the game loads (needs Pillow).

A generator's output is rarely the shipped file: Nano Banana paints 832x1248 or 1664x2496 where
the game expects 1024x1536, a full-window painting wants a large and a small copy, and every
painting ships as WebP. This does the resize and re-encode and writes the shipped file's own
<out>.gen.json: the master's record plus a `shipped` block, so the record says what the game
actually got and from which master (process/generation-record.md).

Usage:
  ship_image.py master.png --out scene-shield.webp --size 1024x1536
  ship_image.py master.png --out location-oak.webp --width 1536
  ship_image.py master.png --out location-oak@3072.webp --width 3072     # the large copy
  ship_image.py cutout.png --out item-lantern.webp --width 512 --trim-alpha

--size WxH   exact target. Same aspect ratio as the master (within 1 %): a plain resize.
             Different: the master is cropped around its centre to the target's ratio first
             (--fit cover, the default) or the call stops (--fit exact).
--width N    target width, height from the master's ratio.
Never upscales unless --allow-upscale: a master smaller than the target means the picture
should be generated larger, not stretched.
--trim-alpha crops a transparent cut-out to its content (plus --pad px) before resizing.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("ship_image.py needs Pillow: pip install pillow")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src", type=Path, help="the generated master (PNG, WebP or JPEG)")
    p.add_argument("--out", type=Path, required=True, help="shipped file (.webp | .png | .jpg)")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--size", help="exact target, WxH")
    g.add_argument("--width", type=int, help="target width; height follows the master's ratio")
    p.add_argument("--fit", choices=("cover", "exact"), default="cover",
                   help="with --size and another ratio: crop around the centre (cover) or stop (exact)")
    p.add_argument("--quality", type=int, default=85, help="WebP / JPEG quality (default 85)")
    p.add_argument("--trim-alpha", action="store_true", help="crop a transparent image to its content first")
    p.add_argument("--pad", type=int, default=0, help="px kept around the content with --trim-alpha")
    p.add_argument("--allow-upscale", action="store_true", help="let the target be larger than the master")
    p.add_argument("--force", action="store_true", help="overwrite existing files")
    p.add_argument("--no-record", action="store_true", help="do not write <out>.gen.json")
    args = p.parse_args()

    if not args.src.is_file():
        sys.exit(f"Not found: {args.src}")
    if args.out.exists() and not args.force:
        sys.exit(f"File exists: {args.out} (use --force)")
    fmt = {".webp": "WEBP", ".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}.get(args.out.suffix.lower())
    if not fmt:
        sys.exit(f"Unsupported output format: {args.out.suffix}")

    im = Image.open(args.src)
    has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
    im = im.convert("RGBA" if has_alpha else "RGB")
    if has_alpha and fmt == "JPEG":
        sys.exit("A transparent image cannot ship as JPEG")
    source_size = list(im.size)
    crop = None

    if args.trim_alpha:
        if not has_alpha:
            sys.exit("--trim-alpha needs an image with an alpha channel")
        box = im.getchannel("A").getbbox()
        if not box:
            sys.exit("The image is fully transparent")
        box = (max(0, box[0] - args.pad), max(0, box[1] - args.pad),
               min(im.width, box[2] + args.pad), min(im.height, box[3] + args.pad))
        crop = list(box)
        im = im.crop(box)

    if args.size:
        try:
            tw, th = (int(v) for v in args.size.lower().split("x"))
        except ValueError:
            sys.exit("--size must be WxH, e.g. 1024x1536")
        if abs(im.width / im.height - tw / th) > 0.01 * (tw / th):
            if args.fit == "exact":
                sys.exit(f"Aspect ratio differs: master {im.width}x{im.height}, target {tw}x{th}")
            if im.width / im.height > tw / th:
                w = round(im.height * tw / th)
                box = ((im.width - w) // 2, 0, (im.width - w) // 2 + w, im.height)
            else:
                h = round(im.width * th / tw)
                box = (0, (im.height - h) // 2, im.width, (im.height - h) // 2 + h)
            crop = [box[0] + (crop[0] if crop else 0), box[1] + (crop[1] if crop else 0),
                    box[2] + (crop[0] if crop else 0), box[3] + (crop[1] if crop else 0)]
            im = im.crop(box)
    else:
        tw, th = args.width, round(im.height * args.width / im.width)

    if (tw > im.width or th > im.height) and not args.allow_upscale:
        sys.exit(f"Target {tw}x{th} is larger than the master {im.width}x{im.height}: generate it larger "
                 "(or pass --allow-upscale)")
    if (tw, th) != im.size:
        im = im.resize((tw, th), Image.LANCZOS)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    opts = {"WEBP": {"quality": args.quality, "method": 6}, "JPEG": {"quality": args.quality}, "PNG": {}}[fmt]
    im.save(args.out, fmt, **opts)
    print(f"Saved:  {args.out}  {tw}x{th}  {args.out.stat().st_size // 1024} kB")

    if not args.no_record:
        src_rec = args.src.with_name(args.src.name + ".gen.json")
        record = json.loads(src_rec.read_text(encoding="utf-8")) if src_rec.is_file() else {}
        if not record:
            print(f"Warning: no record next to the master ({src_rec.name}); writing the shipped block alone")
        record["shipped"] = {
            "tool": "tools/ship_image.py",
            "source": args.src.name,
            "source_sha256": sha256(args.src),
            "source_size": source_size,
            "crop": crop,
            "size": [tw, th],
            "format": fmt.lower(),
            "quality": args.quality if fmt != "PNG" else None,
            "resample": "lanczos",
        }
        record["output"] = args.out.name
        record["sha256"] = sha256(args.out)
        rec = args.out.with_name(args.out.name + ".gen.json")
        rec.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Record: {rec}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
