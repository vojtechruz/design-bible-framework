# Image-to-video bake-off, 2026-12-07

Evidence for the two bake-off rounds described in
[`docs/image-animation-tools-analysis.md`](../../image-animation-tools-analysis.md)
(sections "Bake-off round 1 results", "round 2, part 1" and "round 2, part 2"). The clips
themselves (610 MB of H.264) and the input stills are not in git; they live in
`scratch/video-bakeoff/` and `scratch/video-bakeoff-r2/` on the author's workstation
(`scratch/` is gitignored). Everything needed to re-run or audit the test is here.

| Path | What it is |
|---|---|
| `round1/bakeoff.json`, `round2/bakeoff.json` | Manifests: stills, motion sentences, prompt skeleton and variants, model runs with parameter overrides. Input to `tools/video_bakeoff.py`. |
| `round*/scores.json` | ffmpeg metrics per clip: SSIM of first/last/min frame against the still, median and max frame-to-frame luma step, loop seam, YUV drift, size, resolution, frames. |
| `round*/records/*.mp4.gen.json` | One generation record per clip: endpoint, model, full prompt and negative prompt, parameters (duration, resolution, seed, cfg, end frame), input still with SHA-256, output SHA-256, request id, price estimate, raw fal response. |
| `round*/records/still_*.gen.json` | Records of the stills generated for the test (OpenAI image model, style block of the game). |
| `round*/review/*.grid.jpg` | Five frames (0, 25, 50, 75, 100 %) per run, one row per run, per still. Row order is listed in the analysis and in `bakeoff.json` run order. |
| `round*/review/crop-*.jpg`, `detail-*.jpg` | Region crops across runs and native-pixel details (still vs model output at 2.5 s). JPEG q4 copies of the PNGs in `scratch/`. |

Round 1: 4 stills × 5 runs (MiniMax H3 768P and 480P, Kling 3.0 standard, Wan 3.0, Luma Ray 3.2
loop), 20 clips, USD 7.08. Round 2: 10 stills, 44 clips (Kling 3.0 restrained and strong, Kling
2.6 Pro, Wan 3.0 strong, Kling cfg 0.3/0.7, Kling without end frame, Kling 10 s), USD 18.94.
All via fal.ai queue API; prices are fal list prices at the time.

## Reproduce

```powershell
cd scratch\video-bakeoff-r2
python -I ..\..\tools\video_bakeoff.py run bakeoff.json      # submit (needs FAL_KEY or <Dropbox>\.secrets\fal.json)
python -I ..\..\tools\video_bakeoff.py fetch bakeoff.json    # poll and download, writes clips/*.mp4 + .gen.json
python -I ..\..\tools\video_bakeoff.py score bakeoff.json    # ffmpeg metrics -> scores.json, .first/.last.png, .loop.mp4
python -I ..\..\tools\video_bakeoff.py sheet bakeoff.json    # index.html with looping clips and metrics
python -I ..\..\tools\video_bakeoff.py grid bakeoff.json --width 240   # review/<still>.grid.png
```

Kling 3.0 with the same seed and end frame reproduced round-1 metrics to three decimals in
round 2, so the records are enough to regenerate near-identical clips.
