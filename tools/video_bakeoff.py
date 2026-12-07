#!/usr/bin/env python3
"""Image-to-video bake-off: the same stills through several hosted models, scored with ffmpeg.

Stdlib only (plus ffmpeg/ffprobe on PATH). Hosted models are called through fal.ai's queue
API, so one key covers every model in the table below. Companion of
docs/image-animation-tools-analysis.md ("A bake-off under USD 10").

Usage:
  video_bakeoff.py run   MANIFEST [--models h3,kling3,wan3] [--stills drd-oak,nw-brig] [--dry-run]
  video_bakeoff.py fetch MANIFEST            # resume: poll pending jobs, download, write records
  video_bakeoff.py score MANIFEST            # ffmpeg metrics + loop/poster/last-frame derivatives
  video_bakeoff.py sheet MANIFEST            # contact sheet index.html next to the clips
  video_bakeoff.py grid  MANIFEST            # review/<still>.grid.png: runs x five frames, for a quick look

Manifest (JSON):
  {
    "out": "scratch/video-bakeoff",                  # relative to the manifest's folder
    "duration_s": 5,
    "seed": 12,
    "bibles": { "gouache": { "medium": "...", "negative": "..." }, "oil": { ... } },
    "skeleton": "{motion} This is a finished {medium} painting ...",
    "stills": [ { "name": "drd-oak", "path": "stills/drd-oak.1280.png", "source": "../..canon/location.png",
                  "bible": "gouache", "motion": "The ribbons stir ..." } ],
    "models": ["h3", "kling3", "wan3", "luma-loop"]
  }

Every clip gets a sidecar <clip>.gen.json in the spirit of process/generation-record.md
(tool, endpoint, params, prompt, refs with hashes, output hash, price estimate, raw response).

API key: env FAL_KEY, else <Dropbox>/.secrets/fal.json {"api_key": "<id>:<secret>"}.
"""
import argparse
import datetime as dt
import hashlib
import json
import mimetypes
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

QUEUE = "https://queue.fal.run"
REST = "https://rest.fal.ai"

# Prices read on fal model pages 2026-12-07 (USD); "per_s" for per-second billing, "per_clip" otherwise.
MODELS = {
    "h3": {
        "label": "MiniMax H3 768P",
        "endpoint": "minimax/h3/image-to-video",
        "per_s": 0.06,
        "end_frame": True,
    },
    "h3-480": {
        "label": "MiniMax H3 480P (cheap tier)",
        "endpoint": "minimax/h3/image-to-video",
        "per_s": 0.05,
        "end_frame": True,
    },
    "kling3": {
        "label": "Kling 3.0 standard, no audio",
        "endpoint": "fal-ai/kling-video/v3/standard/image-to-video",
        "per_s": 0.084,
        "end_frame": True,
    },
    "kling26": {
        "label": "Kling 2.6 Pro, no audio",
        "endpoint": "fal-ai/kling-video/v2.6/pro/image-to-video",
        "per_s": 0.07,
        "end_frame": True,
    },
    "wan3": {
        "label": "Wan 3.0 720p, no audio",
        "endpoint": "alibaba/wan-3.0/image-to-video",
        "per_s": 0.10,
        "end_frame": True,
    },
    "luma-loop": {
        "label": "Luma Ray 3.2 720p, native loop (no end frame)",
        "endpoint": "luma/agent/ray/v3.2/image-to-video",
        "per_clip": 0.30,
        "end_frame": False,
    },
}


def build_payload(model, prompt, negative, image_url, duration, seed):
    """Input JSON per endpoint. Field names from the fal llms.txt pages, 2026-12-07."""
    if model in ("h3", "h3-480"):
        return {
            "prompt": prompt,
            "image_url": image_url,
            "end_image_url": image_url,
            "duration": int(duration),
            "resolution": "480P" if model == "h3-480" else "768P",
            "seed": seed,
        }
    if model in ("kling3", "kling26"):
        return {
            "prompt": prompt,
            "start_image_url": image_url,
            "end_image_url": image_url,
            "negative_prompt": negative,
            "duration": str(int(duration)),
            "generate_audio": False,
            **({"cfg_scale": 0.5} if model == "kling3" else {}),
        }
    if model == "wan3":
        return {
            "prompt": prompt,
            "start_image_url": image_url,
            "end_image_url": image_url,
            "duration": int(duration),
            "resolution": "720p",
            "aspect_ratio": "adaptive",
            "audio": False,
            "seed": seed,
        }
    if model == "luma-loop":
        return {
            "prompt": prompt,
            "image_url": image_url,
            "duration": "5s",
            "resolution": "720p",
            "aspect_ratio": "16:9",
            "loop": True,
        }
    raise SystemExit(f"unknown model {model}")


def apply_overrides(payload, overrides):
    """Run overrides: a value replaces the field, null removes it (e.g. "end_image_url": null = first frame only)."""
    for k, v in overrides.items():
        if v is None:
            payload.pop(k, None)
        else:
            payload[k] = v


def price(model, duration):
    m = MODELS[model]
    return round(m["per_clip"] if "per_clip" in m else m["per_s"] * duration, 3)


# --- fal plumbing -------------------------------------------------------------------------

def find_secrets_dir():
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


class HttpError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def http(method, url, key, body=None, headers=None, raw=False, timeout=300):
    hdrs = {"Authorization": f"Key {key}"}
    if headers:
        hdrs.update(headers)
    data = None
    if body is not None and not raw:
        data = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    elif body is not None:
        data = body
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:800]
        raise HttpError(e.code, f"HTTP {e.code} {method} {url}\n{detail}")
    if not payload:
        return {}
    try:
        return json.loads(payload)
    except ValueError:
        return {"_raw": payload.decode("utf-8", "replace")}


def upload(path, key):
    """fal CDN v3 (what fal-client 1.1 does): short-lived token, then POST the bytes; returns the public URL."""
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    tok = http("POST", f"{REST}/storage/auth/token?storage_type=fal-cdn-v3", key, {},
               headers={"Accept": "application/json"})
    base = tok.get("base_url") or "https://v3.fal.media"
    req = urllib.request.Request(f"{base}/files/upload", data=path.read_bytes(), method="POST", headers={
        "Authorization": f"{tok['token_type']} {tok['token']}",
        "Accept": "application/json",
        "Content-Type": ctype,
        "X-Fal-File-Name": path.name,
    })
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            result = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"upload failed HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")
    return result["access_url"]


def find_video_url(result):
    if isinstance(result, dict):
        v = result.get("video")
        if isinstance(v, dict) and v.get("url"):
            return v["url"]
        for val in result.values():
            u = find_video_url(val)
            if u:
                return u
    elif isinstance(result, list):
        for val in result:
            u = find_video_url(val)
            if u:
                return u
    elif isinstance(result, str) and re.search(r"\.(mp4|webm|mov)(\?|$)", result):
        return result
    return None


def download(url, dest):
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=600) as resp, open(dest, "wb") as f:
        shutil.copyfileobj(resp, f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# --- manifest -----------------------------------------------------------------------------

def load_manifest(path):
    man = json.loads(Path(path).read_text(encoding="utf-8"))
    man["_dir"] = Path(path).resolve().parent
    man["_out"] = (man["_dir"] / man.get("out", ".")).resolve()
    return man


def get_variants(man):
    """Prompt variants: name -> {skeleton, motion_key}. Without a `variants` block there is one, `default`."""
    return man.get("variants") or {"default": {"skeleton": man["skeleton"], "motion_key": "motion"}}


def get_runs(man):
    """Runs: [{tag, model, variant, overrides, stills}]. A plain `models` list means one default run per model."""
    runs = man.get("runs")
    if not runs:
        runs = [{"tag": m, "model": m, "variant": "default"} for m in man["models"]]
    for r in runs:
        r.setdefault("tag", r["model"])
        r.setdefault("variant", next(iter(get_variants(man))))
        r.setdefault("overrides", {})
    return runs


def compose_prompt(man, still, variant=None):
    bible = man["bibles"][still["bible"]]
    var = get_variants(man)[variant or next(iter(get_variants(man)))]
    motion = still.get(var.get("motion_key", "motion")) or still["motion"]
    skeleton = var.get("skeleton") or man["skeleton"]
    prompt = skeleton.format(motion=motion.strip(), medium=bible["medium"])
    return " ".join(prompt.split()), bible.get("negative", "")


def jobs_path(man):
    return man["_out"] / "jobs.json"


def load_jobs(man):
    p = jobs_path(man)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def save_jobs(man, jobs):
    jobs_path(man).write_text(json.dumps(jobs, indent=2, ensure_ascii=False), encoding="utf-8")


def clip_base(man, still, tag):
    return man["_out"] / "clips" / f"{still['name']}__{tag}"


# --- run / fetch --------------------------------------------------------------------------

def cmd_run(args):
    man = load_manifest(args.manifest)
    runs = get_runs(man)
    if args.models:
        wanted = set(args.models.split(","))
        runs = [r for r in runs if r["tag"] in wanted or r["model"] in wanted]
    names = set(args.stills.split(",")) if args.stills else None
    stills = [s for s in man["stills"] if not names or s["name"] in names]
    duration = man.get("duration_s", 5)
    seed = man.get("seed", 12)
    (man["_out"] / "clips").mkdir(parents=True, exist_ok=True)

    total = 0.0
    plan = []
    for r in runs:
        r["_duration"] = float(r["overrides"].get("duration", duration))  # a duration override changes the price
        for s in stills:
            if r.get("stills") and s["name"] not in r["stills"]:
                continue
            prompt, negative = compose_prompt(man, s, r["variant"])
            plan.append((s, r, prompt, negative))
            total += price(r["model"], r["_duration"])
    print(f"{len(plan)} clips, estimated USD {total:.2f}")
    if args.dry_run:
        for s, r, prompt, negative in plan:
            print(f"\n--- {s['name']} x {r['tag']} ({MODELS[r['model']]['label']}, variant {r['variant']}) USD {price(r['model'], r['_duration'])}")
            payload = build_payload(r["model"], prompt, negative, "<uploaded " + s["path"] + ">", duration, seed)
            apply_overrides(payload, r["overrides"])
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    key = api_key()
    jobs = load_jobs(man)
    uploaded = {}
    for s, r, prompt, negative in plan:
        m = r["model"]
        jid = f"{s['name']}__{r['tag']}"
        if jid in jobs and jobs[jid].get("status") in ("submitted", "done"):
            print(f"skip {jid}: {jobs[jid]['status']}")
            continue
        still_path = (man["_dir"] / s["path"]).resolve()
        if s["name"] not in uploaded:
            uploaded[s["name"]] = upload(still_path, key)
            print(f"uploaded {s['name']} -> {uploaded[s['name']]}")
        payload = build_payload(m, prompt, negative, uploaded[s["name"]], duration, seed)
        apply_overrides(payload, r["overrides"])
        sub = http("POST", f"{QUEUE}/{MODELS[m]['endpoint']}", key, payload)
        jobs[jid] = {
            "still": s["name"], "model": m, "tag": r["tag"], "variant": r["variant"], "overrides": r["overrides"],
            "status": "submitted",
            "submitted_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "request_id": sub.get("request_id"), "status_url": sub.get("status_url"),
            "response_url": sub.get("response_url"), "payload": payload,
            "prompt": prompt, "negative_prompt": negative,
            "still_path": str(still_path), "still_sha256": sha256(still_path),
            "source": s.get("source"), "bible": s["bible"],
            "price_estimate_usd": price(m, r["_duration"]), "duration_s": r["_duration"],
        }
        save_jobs(man, jobs)
        print(f"submitted {jid}: {sub.get('request_id')} (queue position {sub.get('queue_position')})")
    cmd_fetch(args, man=man, key=key)


def write_record(man, job, clip, result):
    m = MODELS[job["model"]]
    params = {k: v for k, v in job["payload"].items() if not k.endswith("_url")}
    rec = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "tool": "fal-queue",
        "endpoint": m["endpoint"],
        "model": m["label"],
        "params": {**params, "prompt_variant": job.get("variant", "default"), "run_tag": job.get("tag", job["model"])},
        "prompt": job["prompt"],
        "negative_prompt": job["negative_prompt"],
        "refs": [{"path": job["still_path"], "sha256": job["still_sha256"], "role": "first_and_last_frame"
                  if m["end_frame"] else "first_frame", "source": job.get("source")}],
        "output": clip.name,
        "sha256": sha256(clip),
        "duration_s": job["duration_s"],
        "price_estimate_usd": job["price_estimate_usd"],
        "request_id": job["request_id"],
        "raw_response": result,
        "asset_type": "location_loop",
        "bible": job["bible"],
        "notes": "video bake-off; see docs/image-animation-tools-analysis.md",
        # motion block per process/generation-record.md (0.5.0); a bake-off clip is raw, so no
        # loop or encode yet; metrics are filled by `score` into scores.json, not here
        "motion": {
            "kind": "loop",
            "source_still_sha256": job["still_sha256"],
            "end_frame": "end_image_url" in job["payload"],
            "duration_s": job["duration_s"],
            "loop": {"method": "none"},
            "post_processing": [],
            "reduced_motion_fallback": "poster",
            "license": {"terms_url": "https://fal.ai/terms", "terms_date": dt.date.today().isoformat(),
                        "plan": "fal pay-as-you-go", "commercial_ok": None, "provenance_marks": "unknown"},
        },
    }
    Path(str(clip) + ".gen.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")


def cmd_fetch(args, man=None, key=None):
    man = man or load_manifest(args.manifest)
    key = key or api_key()
    jobs = load_jobs(man)
    if getattr(args, "retry_failed", False):
        # e.g. after a balance top-up: poll the original request ids again before paying for a resubmit
        for v in jobs.values():
            if v.get("status") == "failed" and v.get("status_url"):
                v["status"] = "submitted"
                v.pop("error", None)
        save_jobs(man, jobs)
    pending = {k: v for k, v in jobs.items() if v.get("status") == "submitted"}
    print(f"{len(pending)} pending")
    deadline = time.time() + 60 * 40
    while pending and time.time() < deadline:
        for jid, job in list(pending.items()):
            try:
                st = http("GET", job["status_url"] + "?logs=0", key)
                status = st.get("status")
                result = http("GET", job["response_url"], key) if status == "COMPLETED" else None
            except HttpError as e:
                if e.code >= 500 or e.code == 429:
                    continue  # transient, poll again
                # 4xx on a finished request = the model rejected it (moderation, bad input); keep the body
                job["status"] = "failed"
                job["error"] = str(e)[:800]
                print(f"FAILED {jid}: {str(e).splitlines()[0]}")
                del pending[jid]
                save_jobs(man, jobs)
                continue
            if status == "COMPLETED":
                url = find_video_url(result)
                if not url:
                    job["status"] = "failed"
                    job["error"] = json.dumps(result)[:800]
                    print(f"FAILED {jid}: no video url in result")
                else:
                    clip = Path(str(clip_base(man, {"name": job["still"]}, job.get("tag", job["model"]))) + ".mp4")
                    clip.parent.mkdir(parents=True, exist_ok=True)
                    download(url, clip)
                    job["status"] = "done"
                    job["output"] = str(clip)
                    job["finished_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                    write_record(man, job, clip, result)
                    print(f"done {jid}: {clip.name} ({clip.stat().st_size // 1024} kB)")
                del pending[jid]
                save_jobs(man, jobs)
            elif status in ("IN_QUEUE", "IN_PROGRESS"):
                pass
            else:
                job["status"] = "failed"
                job["error"] = json.dumps(st)[:800]
                print(f"FAILED {jid}: {status} {job['error'][:200]}")
                del pending[jid]
                save_jobs(man, jobs)
        if pending:
            time.sleep(15)
    if pending:
        print(f"still pending after timeout: {', '.join(pending)}; run `fetch` again later")


# --- score ---------------------------------------------------------------------------------

def ff(*cmd, capture=False):
    r = subprocess.run(list(cmd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg failed: {' '.join(cmd)}\n{r.stderr[-1500:]}")
    return r.stdout + r.stderr if capture else None


def probe(clip):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames,codec_name:format=duration,size",
                          "-of", "json", str(clip)], capture_output=True, text=True).stdout
    d = json.loads(out)
    s = d["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    dur = float(d["format"]["duration"])
    frames = int(s.get("nb_frames") or round(dur * fps))
    return {"width": s["width"], "height": s["height"], "fps": round(fps, 3), "frames": frames,
            "duration_s": round(dur, 3), "codec": s["codec_name"], "size_kb": int(d["format"]["size"]) // 1024}


def ssim_series(clip, still, w, h, dur):
    """Per-frame SSIM (All channel) of the clip against the still scaled to the clip size."""
    # stats_file=- prints per-frame lines to stdout (a Windows path with ':' would break the filter string);
    # the looped still is cut to the clip length and ssim stops with the shorter input, else ffmpeg never ends.
    out = ff("ffmpeg", "-v", "error", "-y", "-i", str(clip), "-loop", "1", "-t", f"{dur + 1:.3f}", "-i", str(still),
             "-filter_complex",
             f"[1:v]scale={w}:{h}:flags=lanczos,format=yuv420p[s];[0:v]format=yuv420p[c];[c][s]ssim=stats_file=-:shortest=1",
             "-f", "null", "-", capture=True)
    vals = []
    for line in out.splitlines():
        m = re.search(r"^n:\d+.*All:([0-9.]+)", line)
        if m:
            vals.append(float(m.group(1)))
    return vals


def yavg_series(clip, tmp):
    """Mean absolute luma difference between consecutive frames (frame 0 skipped)."""
    out = ff("ffmpeg", "-v", "info", "-i", str(clip), "-vf",
             "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
             "-f", "null", "-", capture=True)
    vals = [float(m.group(1)) for m in re.finditer(r"lavfi\.signalstats\.YAVG=([0-9.]+)", out)]
    return vals[1:]


def frame_png(clip, dest, last=False):
    if last:
        ff("ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", str(clip), "-update", "1", "-frames:v", "1", str(dest))
    else:
        ff("ffmpeg", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1", str(dest))


def diff_pngs(a, b):
    out = ff("ffmpeg", "-v", "info", "-i", str(a), "-i", str(b), "-filter_complex",
             "[0:v][1:v]blend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
             "-f", "null", "-", capture=True)
    m = re.search(r"YAVG=([0-9.]+)", out)
    return float(m.group(1)) if m else None


def mean_yuv(path):
    out = ff("ffmpeg", "-v", "info", "-i", str(path), "-vf", "format=yuv420p,signalstats,metadata=print:file=-",
             "-f", "null", "-", capture=True)
    got = {}
    for k in ("YAVG", "UAVG", "VAVG"):
        m = re.search(rf"lavfi\.signalstats\.{k}=([0-9.]+)", out)
        got[k] = float(m.group(1)) if m else None
    return got


def make_loop(clip, dest, fade_s=0.5):
    """Seamless loop: the clip from fade_s on, with its last fade_s cross-faded into a copy of its head."""
    info = probe(clip)
    d = info["duration_s"]
    offset = max(d - 2 * fade_s, 0.01)
    ff("ffmpeg", "-v", "error", "-y", "-i", str(clip), "-filter_complex",
       f"[0:v]trim=start={fade_s},setpts=PTS-STARTPTS[main];[0:v]trim=duration={fade_s},setpts=PTS-STARTPTS[head];"
       f"[main][head]xfade=transition=fade:duration={fade_s}:offset={offset},format=yuv420p[v]",
       "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", str(dest))


def cmd_score(args):
    man = load_manifest(args.manifest)
    jobs = load_jobs(man)
    tmp = man["_out"] / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    scores = {}
    for jid, job in jobs.items():
        if job.get("status") != "done":
            continue
        clip = Path(job["output"])
        still = Path(job["still_path"])
        base = clip.with_suffix("")
        info = probe(clip)
        w, h = info["width"], info["height"]
        first_png = Path(str(base) + ".first.png")
        last_png = Path(str(base) + ".last.png")
        frame_png(clip, first_png)
        frame_png(clip, last_png, last=True)
        still_scaled = tmp / f"{job['still']}.{w}x{h}.png"
        if not still_scaled.is_file():
            ff("ffmpeg", "-v", "error", "-y", "-i", str(still), "-vf", f"scale={w}:{h}:flags=lanczos", str(still_scaled))
        ssim = ssim_series(clip, still, w, h, info["duration_s"])
        steps = yavg_series(clip, tmp)
        seam = diff_pngs(last_png, first_png)
        step_med = statistics.median(steps) if steps else None
        yuv_still = mean_yuv(still_scaled)
        yuv_last = mean_yuv(last_png)
        drift = None
        if all(yuv_still.values()) and all(yuv_last.values()):
            drift = {k: round(yuv_last[k] - yuv_still[k], 2) for k in yuv_still}
        loop_mp4 = Path(str(base) + ".loop.mp4")
        if job["model"] != "luma-loop":
            make_loop(clip, loop_mp4)
        else:
            shutil.copyfile(clip, loop_mp4)
        scores[jid] = {
            **info,
            "ssim_first": round(ssim[0], 4) if ssim else None,
            "ssim_last": round(ssim[-1], 4) if ssim else None,
            "ssim_min": round(min(ssim), 4) if ssim else None,
            "ssim_mean": round(statistics.fmean(ssim), 4) if ssim else None,
            "step_yavg_median": round(step_med, 3) if step_med is not None else None,
            "step_yavg_max": round(max(steps), 3) if steps else None,
            "seam_yavg": round(seam, 3) if seam is not None else None,
            "seam_over_step": round(seam / step_med, 2) if seam is not None and step_med else None,
            "palette_drift_yuv": drift,
            "price_estimate_usd": job["price_estimate_usd"],
        }
        print(f"{jid}: ssim first {scores[jid]['ssim_first']} last {scores[jid]['ssim_last']} min {scores[jid]['ssim_min']}"
              f" | step {scores[jid]['step_yavg_median']} seam {scores[jid]['seam_yavg']} (x{scores[jid]['seam_over_step']})"
              f" | drift {drift} | {info['size_kb']} kB")
    (man["_out"] / "scores.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")
    print(f"wrote {man['_out'] / 'scores.json'}")


# --- sheet ---------------------------------------------------------------------------------

def cmd_sheet(args):
    man = load_manifest(args.manifest)
    jobs = load_jobs(man)
    scores_p = man["_out"] / "scores.json"
    scores = json.loads(scores_p.read_text(encoding="utf-8")) if scores_p.is_file() else {}
    out = man["_out"]
    runs = get_runs(man)
    models = [r["tag"] for r in runs]
    rows = []
    for s in man["stills"]:
        still_rel = os.path.relpath((man["_dir"] / s["path"]).resolve(), out).replace("\\", "/")
        prompts = "".join(f'<details><summary>prompt: {name}</summary><p>{compose_prompt(man, s, name)[0]}</p></details>'
                          for name in get_variants(man))
        cells = [f'<td class="still"><img src="{still_rel}"><div class="cap">{s["name"]} · {s["bible"]}</div>{prompts}</td>']
        for r in runs:
            m = r["tag"]
            label = MODELS[r["model"]]["label"] + (f" · {r['variant']}" if r["variant"] != "default" else "") + \
                    (f" · {r['overrides']}" if r["overrides"] else "")
            jid = f"{s['name']}__{m}"
            job = jobs.get(jid)
            if not job or job.get("status") != "done":
                cells.append(f'<td class="missing">{label}<br>{(job or {}).get("status", "not run")}</td>')
                continue
            clip = Path(job["output"])
            loop = clip.with_suffix("").with_suffix(".loop.mp4")
            src = loop if loop.is_file() else clip
            rel = os.path.relpath(src, out).replace("\\", "/")
            raw_rel = os.path.relpath(clip, out).replace("\\", "/")
            poster = Path(str(clip.with_suffix("")) + ".first.png")
            poster_attr = f' poster="{os.path.relpath(poster, out).replace(chr(92), "/")}"' if poster.is_file() else ""
            sc = scores.get(jid, {})
            metrics = "" if not sc else (
                f"<div class=m>SSIM first {sc.get('ssim_first')} · last {sc.get('ssim_last')} · min {sc.get('ssim_min')}</div>"
                f"<div class=m>step {sc.get('step_yavg_median')} · seam {sc.get('seam_yavg')} (×{sc.get('seam_over_step')})</div>"
                f"<div class=m>drift YUV {sc.get('palette_drift_yuv')}</div>"
                f"<div class=m>{sc.get('width')}×{sc.get('height')} @ {sc.get('fps')} fps · {sc.get('size_kb')} kB · USD {sc.get('price_estimate_usd')}</div>")
            cells.append(
                f'<td><div class="cap">{label}</div>'
                f'<video src="{rel}"{poster_attr} muted loop autoplay playsinline controls></video>'
                f'{metrics}<div class=m><a href="{raw_rel}">raw</a> · <a href="{raw_rel}.gen.json">record</a></div>'
                f'<div class="score">fidelity <input size=1> melt <input size=1> drift <input size=1> '
                f'camera <input size=1> restraint <input size=1> seam <input size=1></div></td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    html = f"""<!doctype html><meta charset="utf-8"><title>Video bake-off</title>
<style>
body{{font:14px system-ui;background:#1c1a18;color:#e8e0d0;margin:16px}}
table{{border-collapse:collapse}} td{{vertical-align:top;padding:8px;border:1px solid #3a3530;width:{max(320, int(1500 / (len(models) + 1)))}px}}
img,video{{width:100%;display:block;background:#000}} .cap{{font-weight:600;margin:4px 0}} .m{{font-size:12px;color:#b8b0a0}}
.missing{{color:#8a8070}} details p{{font-size:12px;color:#b8b0a0}} .score{{margin-top:6px;font-size:12px}} .score input{{width:2em;background:#2b2622;color:#e8e0d0;border:1px solid #4a4440}}
a{{color:#e0a044}}
</style>
<h1>Image-to-video bake-off</h1>
<p>Each clip: the same still as first and last frame (Luma: native loop, first frame only), 5 s, no audio.
Looped versions are shown (0.5 s cross-fade of tail into head; Luma as delivered). Score 1–5: fidelity of frame 0,
brushstroke melting / added photoreal detail (5 = none), palette drift (5 = none), camera drift (5 = locked), motion
restraint (5 = only the named elements moved), seam (5 = invisible). SSIM is against the still; step = median luma
change between consecutive frames, seam = luma change across the loop point (×step: 1 ≈ invisible).</p>
<table>{''.join(rows)}</table>"""
    (out / "index.html").write_text(html, encoding="utf-8")
    print(f"wrote {out / 'index.html'}")


# --- grid -----------------------------------------------------------------------------------

def cmd_grid(args):
    """review/<still>.grid.png per still: one row per run (manifest order), five frames at 0, 25, 50, 75, 100 %."""
    man = load_manifest(args.manifest)
    jobs = load_jobs(man)
    out = man["_out"] / "review"
    out.mkdir(parents=True, exist_ok=True)
    w = args.width
    for s in man["stills"]:
        rows = []
        for r in get_runs(man):
            job = jobs.get(f"{s['name']}__{r['tag']}")
            if not job or job.get("status") != "done":
                continue
            clip = Path(job["output"])
            n = probe(clip)["frames"]
            picks = sorted({0, n // 4, n // 2, (3 * n) // 4, n - 1})
            sel = "+".join(f"eq(n\\,{k})" for k in picks)
            row = out / f"_{s['name']}__{r['tag']}.png"
            ff("ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf",
               f"select='{sel}',scale={w}:-2,tile={len(picks)}x1:padding=2,"
               f"drawbox=x=0:y=0:w=iw:h=22:color=black@0.6:t=fill", "-frames:v", "1", str(row))
            rows.append((r["tag"], row))
        if not rows:
            continue
        inputs = []
        for _, p in rows:
            inputs += ["-i", str(p)]
        grid = out / f"{s['name']}.grid.png"
        ff("ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", "".join(f"[{i}]" for i in range(len(rows))) +
           f"vstack={len(rows)}" if len(rows) > 1 else "null", str(grid))
        for _, p in rows:
            p.unlink()
        print(f"{grid}  rows: {', '.join(t for t, _ in rows)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("run", cmd_run), ("fetch", cmd_fetch), ("score", cmd_score), ("sheet", cmd_sheet), ("grid", cmd_grid)):
        p = sub.add_parser(name)
        p.add_argument("manifest")
        if name == "run":
            p.add_argument("--models", help="comma list of run tags or model ids, default all runs")
            p.add_argument("--stills", help="comma list of still names, default all")
            p.add_argument("--dry-run", action="store_true")
        if name == "fetch":
            p.add_argument("--retry-failed", action="store_true",
                           help="poll failed jobs' original request ids again (after a balance top-up) before any resubmit")
        if name == "grid":
            p.add_argument("--width", type=int, default=384, help="tile width in px (default 384)")
        p.set_defaults(fn=fn)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
