#!/usr/bin/env python3
"""Generate an image with Google Nano Banana 3 through fal.ai (stdlib only; Windows and Linux).

The second image generator next to generate.py (OpenAI). Same prompt assembly, same
<out>.gen.json record, so one asset can be made by either and compared.

Usage:
  generate_nb.py --prompt-file subject.txt --out scene-shield.png --style-file docs/design-bible/style-block.md \
                 --ref canon/style/location.png --light-file docs/design-bible/light-block-nb.md \
                 --mood-ref canon/style/scene.png --size 1024x1536
  generate_nb.py --prompt "..." --out x.png --dry-run                     # show the request, no cost

Without any image it calls google/nano-banana-3, with --ref or --mood-ref google/nano-banana-3/edit
(the images are uploaded to fal's CDN first).

Changing one thing about a finished asset (an edit): no --style-file, the asset as the only --ref,
a prompt that names the change and says "keep everything else exactly as it is".
  generate_nb.py --prompt "Change ONLY the cloak to oxblood red. Keep everything else exactly as it is." \
                 --ref enemy.webp --background transparent --resolution 2K --size 1024x1536 --out enemy-red.png
  generate_nb.py --prompt "Replace the sword with a wooden club." --ref scene.png --mask mask.png --out scene-club.png

--background transparent   a true RGBA PNG (soft shadows keep partial alpha), from text alone and
              from an edit. An edit of a cut-out NEEDS it: without it the model paints dark
              streaks into the transparent area.
--mask        binary PNG, white = may change, black = kept, the size of the first --ref. The
              first --ref is then the base image and must be OPAQUE: a base with an alpha
              channel is refused by the model (HTTP 422, no reason given), so flatten a cut-out
              on a flat colour first. The result has the base's own size and is always opaque,
              --background transparent does nothing with a mask and doubles the price. Outside
              the mask the picture comes back visually the same but not pixel-exact (re-encoding
              noise, max 15/255 measured), and within about 24 px of the mask edge it is blended:
              draw the mask with a margin, and composite onto the pristine base when exactness
              matters. So cut-outs are edited WITHOUT a mask, opaque pictures with one.

--light-file  text appended after everything else. Nano Banana follows a style block's
              lighting only loosely (it drifts to even grey daylight), so the lighting and
              mood are restated here, at the end, in the game's own words.
--mood-ref    one finished picture whose lighting and paint handling should be matched; sent
              last, with a sentence that says it is a mood reference and not content. Text
              alone is unreliable (paper borders, daylight leaking in); the two together hold.

Output is PNG. At resolution 1K the picture is 1024x1024, 832x1248 (2:3) or 1248x832 (3:2),
not the OpenAI sizes; --size takes the OpenAI names and maps them to the aspect ratio. An edit
without a mask is repainted at that size too, so a 971x1515 source comes back as 832x1248 at 1K:
use --resolution 2K to keep it sharp.

API key: env FAL_KEY, else <Dropbox>/.secrets/fal.json {"api_key": "<id>:<secret>"}.
"""
import argparse
import datetime as dt
import json
import mimetypes
import os
import struct
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import find_secrets_dir, load_style, sha256  # noqa: E402

QUEUE = "https://queue.fal.run"
REST = "https://rest.fal.ai"
MODEL = "google/nano-banana-3"
ASPECT = {"1024x1024": "1:1", "1536x1024": "3:2", "1024x1536": "2:3"}
STYLE_NOTE = ("\n\nThe attached images are STYLE REFERENCES ONLY: match their visual style "
              "(rendering, palette, line, lighting) but do NOT copy their content.")
MOOD_NOTE = ("\n\nThe LAST attached image is a LIGHTING AND MOOD reference only: match its darkness, "
             "light, contrast and paint handling exactly, but do NOT copy its content or composition.")


def image_info(path):
    """(width, height, has_alpha) of a PNG or WebP from its header; None when it cannot be read."""
    try:
        head = path.read_bytes()[:64]
    except OSError:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        w, h = struct.unpack(">II", head[16:24])
        alpha = head[25] in (4, 6) or (head[25] == 3 and b"tRNS" in path.read_bytes()[:4096])
        return w, h, alpha
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        kind = head[12:16]
        if kind == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            h = int.from_bytes(head[27:30], "little") + 1
            return w, h, bool(head[20] & 0x10)
        if kind == b"VP8L":
            bits = int.from_bytes(head[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1, bool((bits >> 28) & 1)
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", head[26:30])
            return w & 0x3FFF, h & 0x3FFF, False
    return None


def api_key():
    key = os.environ.get("FAL_KEY")
    if key:
        return key
    secrets = find_secrets_dir()
    if secrets and (secrets / "fal.json").is_file():
        # utf-8-sig: PowerShell 5.1 writes a BOM with -Encoding utf8
        key = json.loads((secrets / "fal.json").read_text(encoding="utf-8-sig")).get("api_key")
        if key:
            return key
    sys.exit('Missing fal key: set FAL_KEY or create <Dropbox>/.secrets/fal.json {"api_key": "<id>:<secret>"}')


def http(method, url, headers, data=None, timeout=300):
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"fal API error {e.code} ({method} {url}): {e.read().decode('utf-8', 'replace')[:800]}")


def call(method, url, key, body=None):
    headers = {"Authorization": f"Key {key}", "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    return http(method, url, headers, data)


def upload(path, key):
    """fal CDN v3: short-lived token, then POST the bytes; returns the public URL."""
    tok = call("POST", f"{REST}/storage/auth/token?storage_type=fal-cdn-v3", key, {})
    base = tok.get("base_url") or "https://v3.fal.media"
    ctype = mimetypes.guess_type(path.name)[0] or {".webp": "image/webp", ".png": "image/png"}.get(
        path.suffix.lower(), "application/octet-stream")
    return http("POST", f"{base}/files/upload", {
        "Authorization": f"{tok['token_type']} {tok['token']}", "Accept": "application/json",
        "Content-Type": ctype, "X-Fal-File-Name": path.name}, path.read_bytes())["access_url"]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--prompt", help="subject prompt")
    src.add_argument("--prompt-file", type=Path, help="file with the subject prompt (UTF-8)")
    p.add_argument("--out", type=Path, required=True, help="output file (.png)")
    p.add_argument("--ref", type=Path, action="append", default=[], help="style reference image (repeatable)")
    p.add_argument("--mood-ref", type=Path, help="lighting and mood reference, sent last")
    p.add_argument("--mask", type=Path, help="binary PNG for a masked edit of the first --ref: white = may change, "
                                             "black = kept; the base must be opaque, the result is opaque")
    p.add_argument("--style-file", type=Path, help="style block file, prepended to the subject")
    p.add_argument("--light-file", type=Path, help="lighting and mood text, appended at the very end")
    p.add_argument("--size", default="1024x1024", help="1024x1024 | 1536x1024 | 1024x1536, or an aspect ratio like 16:9")
    p.add_argument("--resolution", default="1K", help="1K | 2K | 4K (price rises with it)")
    p.add_argument("--background", help="transparent (true RGBA PNG) | opaque | auto; not with --mask")
    p.add_argument("--safety-tolerance", default="4", help='"1" (strictest) to "6"; default "4", fal\'s own default')
    p.add_argument("--n", type=int, default=1, help="number of variants")
    p.add_argument("--force", action="store_true", help="overwrite existing files")
    p.add_argument("--no-record", action="store_true", help="do not write <out>.gen.json")
    p.add_argument("--dry-run", action="store_true", help="print the request and exit (no cost)")
    args = p.parse_args()

    subject = (args.prompt if args.prompt is not None else args.prompt_file.read_text(encoding="utf-8")).strip()
    style = load_style(args.style_file) if args.style_file else None
    light = load_style(args.light_file) if args.light_file else None
    prompt = f"{style}\n\n--- SUBJECT ---\n{subject}" if style else subject
    if style and args.ref:
        prompt += STYLE_NOTE
    if light:
        prompt += f"\n\n{light}"
    if args.mood_ref:
        prompt += MOOD_NOTE

    if args.out.suffix.lower() != ".png":
        sys.exit("Output must be .png (convert afterwards)")
    outs = [args.out] if args.n == 1 else [
        args.out.with_name(f"{args.out.stem}_{i + 1}{args.out.suffix}") for i in range(args.n)]
    existing = [str(o) for o in outs if o.exists()]
    if existing and not args.force:
        sys.exit(f"File exists: {', '.join(existing)} (use --force)")
    images = [(r, "base" if args.mask and i == 0 else "style") for i, r in enumerate(args.ref)] + (
        [(args.mood_ref, "mood")] if args.mood_ref else [])
    missing = [str(r) for r, _ in images + ([(args.mask, "mask")] if args.mask else []) if not r.is_file()]
    if missing:
        sys.exit(f"Reference image not found: {', '.join(missing)}")

    params = {"num_images": args.n, "output_format": "png", "safety_tolerance": args.safety_tolerance}
    if args.mask:
        # the model keeps the base image's size, so no resolution or aspect ratio is sent
        if not args.ref:
            sys.exit("--mask needs the image it belongs to as the first --ref")
        if args.background == "transparent":
            sys.exit("--mask with --background transparent: a masked edit always comes back opaque and the "
                     "request costs about twice as much. Edit a cut-out without a mask instead.")
        base, mask = image_info(args.ref[0]), image_info(args.mask)
        if args.mask.suffix.lower() != ".png":
            sys.exit("--mask must be a PNG (binary: white = may change, black = kept)")
        if base and base[2]:
            sys.exit(f"{args.ref[0]} has an alpha channel: the model refuses a masked edit of a transparent base "
                     "(HTTP 422). Flatten it on a flat colour first, or edit the cut-out without a mask and "
                     "with --background transparent.")
        if base and mask and base[:2] != mask[:2]:
            sys.exit(f"Mask is {mask[0]}x{mask[1]}, the base image {base[0]}x{base[1]}: they must match")
    else:
        params["resolution"] = args.resolution
        params["aspect_ratio"] = ASPECT.get(args.size, args.size)
        if args.background != "transparent":
            cut = [str(r) for r, _ in images if (image_info(r) or (0, 0, False))[2]]
            if cut:
                print(f"Warning: {', '.join(cut)} has an alpha channel and --background transparent is not set; "
                      "an edit of a cut-out without it comes back with streaks painted into the transparent area.", file=sys.stderr)
    if args.background:
        params["background"] = args.background
    endpoint = MODEL + ("/edit" if images else "")

    if args.dry_run:
        print(json.dumps({"endpoint": endpoint, "prompt": prompt, **params,
                          "ref": [f"{role}: {r}" for r, role in images],
                          **({"mask": str(args.mask)} if args.mask else {}),
                          "out": [str(o) for o in outs]}, ensure_ascii=False, indent=2))
        return 0

    key = api_key()
    body = {"prompt": prompt, **params}
    if images:
        body["image_urls"] = [upload(r, key) for r, _ in images]
    if args.mask:
        body["mask_url"] = upload(args.mask, key)
    start = time.time()
    job = call("POST", f"{QUEUE}/{endpoint}", key, body)
    while True:
        status = call("GET", job["status_url"] + "?logs=0", key).get("status")
        if status not in ("IN_QUEUE", "IN_PROGRESS"):
            break
        if time.time() - start > 600:
            sys.exit(f"Timed out; the job may still finish: {job['response_url']}")
        time.sleep(3)
    result = call("GET", job["response_url"], key)
    got = result.get("images") or []
    if not got:
        sys.exit(f"No image returned ({status}): {json.dumps(result, ensure_ascii=False)[:800]}")

    record = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "tool": "fal-queue-api",
        "endpoint": endpoint,
        "model": MODEL,
        "params": {k: v for k, v in params.items() if k != "num_images"},
        "style_file": str(args.style_file) if args.style_file else None,
        "style": style,
        "light_file": str(args.light_file) if args.light_file else None,
        "light": light,
        "subject": subject,
        "prompt": prompt,
        "refs": [{"path": str(r), "sha256": sha256(r), "role": role} for r, role in images] + (
            [{"path": str(args.mask), "sha256": sha256(args.mask), "role": "mask"}] if args.mask else []),
        "usage": result.get("usage"),
        "notes": "",
    }
    for out, item in zip(outs, got):
        out.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(item["url"], timeout=300) as resp:
            out.write_bytes(resp.read())
        print(f"Saved:  {out}")
        if not args.no_record:
            rec = out.with_name(out.name + ".gen.json")
            rec.write_text(json.dumps({**record, "output": out.name, "sha256": sha256(out)},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Record: {rec}")
    if len(got) < len(outs):
        print(f"Warning: asked for {len(outs)}, got {len(got)}")
    if result.get("usage"):
        print(f"Usage: {json.dumps(result['usage'])}  ({round(time.time() - start)} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
