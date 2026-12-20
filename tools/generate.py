#!/usr/bin/env python3
"""Generate or edit an image with the OpenAI Images API (stdlib only; Windows and Linux).

Usage:
  generate.py --prompt-file subject.txt --out item-longsword.png --style-file docs/design-bible/style-block.md
  generate.py --prompt "..." --out x.png --size 1536x1024 --quality medium
  generate.py --prompt-file fix.txt --out v2.png --ref v1.png            # edit / keep style
  generate.py --prompt "..." --out x.png --dry-run                        # show the request, no cost

Without --ref it calls /v1/images/generations, with --ref /v1/images/edits (reference images
keep the style or serve as the base for an edit).

Next to every output it writes <out>.gen.json (model, full prompt, params, refs with hashes,
timestamp, usage) so the image can be regenerated later. Disable with --no-record.
Schema: process/generation-record.md.

API key: env OPENAI_API_KEY, else <Dropbox>/.secrets/openai.json {"api_key": "sk-..."}.
"""
import argparse
import base64
import datetime as dt
import hashlib
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://api.openai.com/v1/images"
DEFAULT_MODEL = "gpt-image-2.5-sunburst"
DEFAULT_MODERATION = "low"
STYLE_MARKS = ("<!-- STYLE-START -->", "<!-- STYLE-END -->")
LEGACY_MARKS = ("<!-- STYL-START -->", "<!-- STYL-END -->")


def find_secrets_dir():
    """<Dropbox>/.secrets; Dropbox root from DROPBOX_ROOT or the client's info.json."""
    roots = []
    if os.environ.get("DROPBOX_ROOT"):
        roots.append(Path(os.environ["DROPBOX_ROOT"]).expanduser())
    infos = [Path(os.environ[v]) / "Dropbox" / "info.json" for v in ("APPDATA", "LOCALAPPDATA") if os.environ.get(v)]
    infos.append(Path.home() / ".dropbox" / "info.json")
    for info in infos:
        try:
            data = json.loads(info.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        roots += [Path(a["path"]) for a in (data.get("personal"), data.get("business")) if a and a.get("path")]
    roots.append(Path.home() / "Dropbox")
    for r in roots:
        if (r / ".secrets").is_dir():
            return r / ".secrets"
    return None


def api_key():
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    secrets = find_secrets_dir()
    if secrets and (secrets / "openai.json").is_file():
        key = json.loads((secrets / "openai.json").read_text(encoding="utf-8")).get("api_key")
        if key:
            return key
    sys.exit("Missing OpenAI key: set OPENAI_API_KEY or create <Dropbox>/.secrets/openai.json "
             '{"api_key": "sk-..."}')


def load_style(path):
    """Style block: the whole file, or only the part between STYLE-START / STYLE-END."""
    text = path.read_text(encoding="utf-8")
    for start, end in (STYLE_MARKS, LEGACY_MARKS):
        if start in text and end in text:
            return text.split(start, 1)[1].split(end, 1)[0].strip()
    return text.strip()


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def multipart(fields, files):
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    for name, path in files:
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"; filename="{path.name}"\r\n'
                     f"Content-Type: {ctype}\r\n\r\n".encode() + path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--prompt", help="subject prompt")
    src.add_argument("--prompt-file", type=Path, help="file with the subject prompt (UTF-8)")
    p.add_argument("--out", type=Path, required=True, help="output file (.png / .jpg / .webp)")
    p.add_argument("--ref", type=Path, action="append", default=[], help="reference image (repeatable)")
    p.add_argument("--style-file", type=Path, help="style block file, prepended to the subject")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--size", default="1024x1024", help="1024x1024 | 1536x1024 (landscape) | 1024x1536 (portrait) | auto")
    p.add_argument("--quality", default="high", help="low | medium | high | auto")
    p.add_argument("--background", help="transparent | opaque | auto (transparent only for png/webp)")
    p.add_argument("--moderation", default=DEFAULT_MODERATION, help="auto | low (less restrictive content filter; default low)")
    p.add_argument("--n", type=int, default=1, help="number of variants")
    p.add_argument("--force", action="store_true", help="overwrite existing files")
    p.add_argument("--no-record", action="store_true", help="do not write <out>.gen.json")
    p.add_argument("--dry-run", action="store_true", help="print the request and exit (no cost)")
    args = p.parse_args()

    subject = (args.prompt if args.prompt is not None else args.prompt_file.read_text(encoding="utf-8")).strip()
    style = load_style(args.style_file) if args.style_file else None
    prompt = subject
    if style:
        prompt = f"{style}\n\n--- SUBJECT ---\n{subject}"
        if args.ref:
            prompt += ("\n\nThe attached images are STYLE REFERENCES ONLY: match their visual style "
                       "(rendering, palette, line, lighting) but do NOT copy their content.")

    fmt = args.out.suffix.lower().lstrip(".") or "png"
    fmt = "jpeg" if fmt == "jpg" else fmt
    if fmt not in ("png", "jpeg", "webp"):
        sys.exit(f"Unsupported output format: {args.out.suffix}")
    if args.background == "transparent" and fmt == "jpeg":
        sys.exit("Transparent background needs .png or .webp")

    outs = [args.out] if args.n == 1 else [
        args.out.with_name(f"{args.out.stem}_{i + 1}{args.out.suffix}") for i in range(args.n)]
    existing = [str(o) for o in outs if o.exists()]
    if existing and not args.force:
        sys.exit(f"File exists: {', '.join(existing)} (use --force)")
    missing = [str(r) for r in args.ref if not r.is_file()]
    if missing:
        sys.exit(f"Reference image not found: {', '.join(missing)}")

    params = {"model": args.model, "prompt": prompt, "size": args.size, "quality": args.quality,
              "n": args.n, "output_format": fmt, "moderation": args.moderation}
    if args.background:
        params["background"] = args.background
    endpoint = "edits" if args.ref else "generations"

    if args.dry_run:
        print(json.dumps({"endpoint": endpoint, **params, "ref": [str(r) for r in args.ref],
                          "out": [str(o) for o in outs]}, ensure_ascii=False, indent=2))
        return 0

    headers = {"Authorization": f"Bearer {api_key()}"}
    if args.ref:
        body, ctype = multipart([(k, str(v)) for k, v in params.items()], [("image[]", r) for r in args.ref])
    else:
        body, ctype = json.dumps(params).encode("utf-8"), "application/json"
    headers["Content-Type"] = ctype

    req = urllib.request.Request(f"{API}/{endpoint}", data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            result = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        try:
            detail = json.loads(detail)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        sys.exit(f"OpenAI API error {e.code}: {detail}")

    record = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "tool": "openai-images-api",
        "endpoint": endpoint,
        "model": args.model,
        "params": {k: v for k, v in params.items() if k not in ("model", "prompt", "n")},
        "style_file": str(args.style_file) if args.style_file else None,
        "style": style,
        "subject": subject,
        "prompt": prompt,
        "refs": [{"path": str(r), "sha256": sha256(r)} for r in args.ref],
        "usage": result.get("usage"),
        "notes": "",
    }
    for out, item in zip(outs, result.get("data", [])):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(base64.b64decode(item["b64_json"]))
        print(f"Saved:  {out}")
        if not args.no_record:
            rec = out.with_name(out.name + ".gen.json")
            rec.write_text(json.dumps({**record, "output": out.name, "sha256": sha256(out)},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Record: {rec}")
    if result.get("usage"):
        print(f"Usage: {json.dumps(result['usage'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
