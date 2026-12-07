#!/usr/bin/env python3
"""Turn a generated music cue into a seamless loop (needs ffmpeg and ffprobe on PATH).

Usage:
  make_loop.py cue.mp3                         # cue.loop.ogg + cue.loop-preview.mp3
  make_loop.py cue.mp3 --crossfade 6 --out menu.loop.ogg
  make_loop.py cue.mp3 --skip-intro 2.5        # drop a soft start before looping
  make_loop.py cue.mp3 --trim-end 0            # keep the end (default: auto-cut a fade-out)

How: with crossfade x and length L, the loop is source[x, L-x] followed by the last x seconds
crossfaded (equal power) into the first x seconds. Played end to end, the crossfade ends exactly
where the body begins, so the seam is inside the file, not at its edges. Loop length = L - x.

Output is Ogg Opus by default: unlike MP3 it has no encoder padding at the edges, so a browser
(Web Audio or <audio loop>) repeats it without a gap. The preview MP3 plays the loop twice so
the seam (at loop length) can be checked by ear. Prints the RMS level around the seam against
the median level of the loop; a dip or bump larger than ~3 dB is worth a listen.

Record what was done in the cue's .gen.json post_processing, e.g.
  "loop: crossfade 4 s equal power, skip-intro 0 s, loop length 71.0 s (tools/make_loop.py)".
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def rms_db_per_second(path):
    """Mono RMS in dBFS per 1 s window, decoded with ffmpeg (needs numpy)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    n = len(x) // 8000
    win = x[: n * 8000].reshape(n, 8000)
    return 20 * np.log10(np.sqrt((win ** 2).mean(axis=1)) + 1e-9)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src", type=Path)
    p.add_argument("--crossfade", type=float, default=4.0, help="seconds (default 4)")
    p.add_argument("--skip-intro", type=float, default=0.0, help="seconds cut from the start first")
    p.add_argument("--trim-end", type=float, help="seconds cut from the end; default auto (drops a fade-out)")
    p.add_argument("--out", type=Path, help="default <src>.loop.ogg; .wav also works")
    p.add_argument("--no-preview", action="store_true")
    args = p.parse_args()

    total = probe_duration(args.src)
    s, x = args.skip_intro, args.crossfade
    end = total
    if args.trim_end is None:
        # the model tends to fade out the last seconds even when told not to: cut where the level
        # last stays within 6 dB of the median, so the crossfade blends full-level music
        import numpy as np
        db = rms_db_per_second(args.src)
        ok = np.nonzero(db >= np.median(db) - 6)[0]
        end = min(total, float(ok[-1]) + 1) if len(ok) else total
    else:
        end = total - args.trim_end
    length = end - s
    if length < 4 * x:
        sys.exit(f"Too short: {length:.1f} s left for a {x} s crossfade")
    out = args.out or args.src.with_name(args.src.stem + ".loop.ogg")
    codec = ["-c:a", "libopus", "-b:a", "128k"] if out.suffix.lower() in (".ogg", ".opus") else []

    graph = (f"[0:a]atrim={s}:{end},asetpts=PTS-STARTPTS,asplit=3[a][b][c];"
             f"[a]atrim=0:{x},asetpts=PTS-STARTPTS[head];"
             f"[b]atrim={x}:{length - x},asetpts=PTS-STARTPTS[body];"
             f"[c]atrim={length - x},asetpts=PTS-STARTPTS[tail];"
             f"[tail][head]acrossfade=d={x}:c1=qsin:c2=qsin[seam];"
             f"[body][seam]concat=n=2:v=0:a=1[out]")
    ffmpeg("-i", str(args.src), "-filter_complex", graph, "-map", "[out]", *codec, str(out))
    loop_len = probe_duration(out)
    print(f"Loop:    {out}  ({loop_len:.1f} s, crossfade {x} s, skip-intro {s} s, "
          f"trimmed end {total - end:.1f} s)")

    if args.no_preview:
        return 0
    preview = args.src.with_name(args.src.stem + ".loop-preview.mp3")
    ffmpeg("-stream_loop", "1", "-i", str(out), "-c:a", "libmp3lame", "-q:a", "2", str(preview))
    print(f"Preview: {preview}  (seam at {loop_len:.1f} s)")
    try:
        import numpy as np
        db = rms_db_per_second(preview)
        seam = int(loop_len)
        around = db[max(seam - 2, 0): seam + 2]
        median = float(np.median(db[: seam]))
        print(f"Level:   loop median {median:.1f} dBFS, around seam "
              + " ".join(f"{v:.1f}" for v in around) + " dBFS")
    except ImportError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
