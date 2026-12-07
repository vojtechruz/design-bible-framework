#!/usr/bin/env python3
"""Generate music or sound with the Stable Audio 3.0 API (stdlib only; Windows and Linux).

Usage:
  generate_audio.py --prompt-file cue.txt --out music/explore.mp3 --style-file docs/design-bible/audio-style-block.md
  generate_audio.py --prompt "..." --out x.wav --duration 90 --seed 42 --cfg-scale 4
  generate_audio.py --prompt "..." --out x.mp3 --n 4                  # four seeds: x_1.mp3 .. x_4.mp3
  generate_audio.py --prompt "..." --out x.mp3 --dry-run             # show the request, no cost
  generate_audio.py --balance                                        # remaining Stability credits

Calls POST /v2beta/audio/stable-audio/text-to-audio (async: 202 with id), then polls
GET /v2beta/audio/results/{id} until the audio arrives. 8 credits (USD 0.08) per successful
generation; failed generations are free. Instrumental only (the model has no vocals).

Every generation gets an explicit seed (random unless --seed), so it can be reproduced; with
--n the seeds are seed, seed+1, ... Next to every output it writes <out>.gen.json (schema:
process/generation-record.md, section Audio). Disable with --no-record. Loop seams, trimming
and loudness normalisation are post-processing outside this script; list them in the record's
post_processing.

API key: env STABILITY_API_KEY, else <Dropbox>/.secrets/stability.json {"api_key": "sk-..."}.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://api.stability.ai"
GENERATE = "/v2beta/audio/stable-audio/text-to-audio"
RESULT = "/v2beta/audio/results/{id}"
BALANCE = "/v1/user/balance"
DEFAULT_MODEL = "stable-audio-3"
CREDITS_PER_GENERATION = 8
USD_PER_CREDIT = 0.01
STYLE_MARKS = ("<!-- AUDIO-STYLE-START -->", "<!-- AUDIO-STYLE-END -->")
CLIENT_ID = "design-bible-framework"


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
    key = os.environ.get("STABILITY_API_KEY")
    if key:
        return key
    secrets = find_secrets_dir()
    if secrets and (secrets / "stability.json").is_file():
        # utf-8-sig: PowerShell 5.1 writes a BOM with -Encoding utf8
        key = json.loads((secrets / "stability.json").read_text(encoding="utf-8-sig")).get("api_key")
        if key:
            return key.strip()
    sys.exit("Missing Stability key: set STABILITY_API_KEY or create <Dropbox>/.secrets/stability.json "
             '{"api_key": "sk-..."}')


def load_style(path):
    """Audio style block: the whole file, or only the part between AUDIO-STYLE-START / -END."""
    text = path.read_text(encoding="utf-8")
    start, end = STYLE_MARKS
    if start in text and end in text:
        return text.split(start, 1)[1].split(end, 1)[0].strip()
    return text.strip()


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def multipart(fields):
    boundary = uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
             for name, value in fields]
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def request(method, path, key, body=None, ctype=None, accept="application/json"):
    headers = {"Authorization": f"Bearer {key}", "Accept": accept, "stability-client-id": CLIENT_ID}
    if ctype:
        headers["Content-Type"] = ctype
    req = urllib.request.Request(API + path, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        try:
            err = json.loads(detail)
            detail = "; ".join(err.get("errors") or []) or err.get("message") or detail
        except ValueError:
            pass
        sys.exit(f"Stability API error {e.code} on {method} {path}: {detail}")


def balance(key):
    _, _, data = request("GET", BALANCE, key)
    return json.loads(data).get("credits")


def generate_one(key, params, out, poll_s=3, max_wait_s=900):
    body, ctype = multipart([(k, str(v)) for k, v in params.items()])
    status, _, data = request("POST", GENERATE, key, body, ctype)
    gen_id = json.loads(data)["id"]
    print(f"  queued {gen_id[:12]}… (seed {params['seed']})", flush=True)
    started = time.monotonic()
    while True:
        time.sleep(poll_s)
        status, headers, data = request("GET", RESULT.format(id=gen_id), key, accept="audio/*")
        if status == 200:
            break
        if time.monotonic() - started > max_wait_s:
            sys.exit(f"Timed out after {max_wait_s} s waiting for {gen_id}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    lower = {k.lower(): v for k, v in headers.items()}
    return {"generation_id": gen_id, "finish_reason": lower.get("finish-reason"),
            "returned_seed": lower.get("seed"), "elapsed_s": round(time.monotonic() - started, 1)}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--prompt", help="cue prompt (English)")
    src.add_argument("--prompt-file", type=Path, help="file with the cue prompt (UTF-8)")
    p.add_argument("--out", type=Path, help="output file (.mp3 or .wav)")
    p.add_argument("--style-file", type=Path, help="audio style block, prepended to the cue prompt")
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--duration", type=float, default=60, help="seconds, 1-380 (default 60)")
    p.add_argument("--seed", type=int, help="1-4294967294; random if omitted (always recorded)")
    p.add_argument("--steps", type=int, default=8, help="sampling steps, 4-8 (default 8)")
    p.add_argument("--cfg-scale", type=float, default=1, help="prompt adherence, 1-25 (API default 1)")
    p.add_argument("--n", type=int, default=1, help="number of variants (consecutive seeds)")
    p.add_argument("--force", action="store_true", help="overwrite existing files")
    p.add_argument("--no-record", action="store_true", help="do not write <out>.gen.json")
    p.add_argument("--dry-run", action="store_true", help="print the request and exit (no cost)")
    p.add_argument("--balance", action="store_true", help="print remaining credits and exit")
    args = p.parse_args()

    if args.balance:
        print(f"Credits: {balance(api_key())}")
        return 0
    if args.prompt is None and args.prompt_file is None:
        p.error("--prompt or --prompt-file is required")
    if args.out is None:
        p.error("--out is required")

    subject = (args.prompt if args.prompt is not None else args.prompt_file.read_text(encoding="utf-8")).strip()
    style = load_style(args.style_file) if args.style_file else None
    prompt = f"{style}\n\n{subject}" if style else subject

    fmt = args.out.suffix.lower().lstrip(".")
    if fmt not in ("mp3", "wav"):
        sys.exit(f"Unsupported output format: {args.out.suffix} (use .mp3 or .wav)")
    if not 1 <= args.duration <= 380:
        sys.exit("--duration must be 1-380 s")
    if not 4 <= args.steps <= 8:
        sys.exit("--steps must be 4-8")
    if not 1 <= args.cfg_scale <= 25:
        sys.exit("--cfg-scale must be 1-25")

    seed0 = args.seed if args.seed else random.randint(1, 4294967294 - args.n)
    outs = [args.out] if args.n == 1 else [
        args.out.with_name(f"{args.out.stem}_{i + 1}{args.out.suffix}") for i in range(args.n)]
    existing = [str(o) for o in outs if o.exists()]
    if existing and not args.force:
        sys.exit(f"File exists: {', '.join(existing)} (use --force)")

    base = {"prompt": prompt, "model": args.model, "duration": args.duration, "steps": args.steps,
            "cfg_scale": args.cfg_scale, "output_format": fmt}
    jobs = [(out, {**base, "seed": seed0 + i}) for i, out in enumerate(outs)]

    if args.dry_run:
        print(json.dumps({"endpoint": GENERATE, **base, "seeds": [j[1]["seed"] for j in jobs],
                          "out": [str(o) for o in outs],
                          "cost_usd": round(len(jobs) * CREDITS_PER_GENERATION * USD_PER_CREDIT, 2)},
                         ensure_ascii=False, indent=2))
        return 0

    key = api_key()
    for out, params in jobs:
        info = generate_one(key, params, out)
        print(f"Saved:  {out}  ({info['elapsed_s']} s, finish {info['finish_reason']})")
        if args.no_record:
            continue
        record = {
            "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "tool": "stability-audio-api",
            "endpoint": GENERATE,
            "model": args.model,
            "params": {k: v for k, v in params.items() if k not in ("model", "prompt")},
            "style_file": str(args.style_file) if args.style_file else None,
            "style": style,
            "subject": subject,
            "prompt": prompt,
            "refs": [],
            "usage": {"credits": CREDITS_PER_GENERATION,
                      "price_estimate_usd": CREDITS_PER_GENERATION * USD_PER_CREDIT},
            "output": out.name,
            "sha256": sha256(out),
            "duration_s": args.duration,
            "post_processing": [],
            "notes": "",
            "response": info,
        }
        rec = out.with_name(out.name + ".gen.json")
        rec.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Cost: {len(jobs) * CREDITS_PER_GENERATION} credits "
          f"(≈ USD {len(jobs) * CREDITS_PER_GENERATION * USD_PER_CREDIT:.2f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
