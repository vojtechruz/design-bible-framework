# Bringing static illustrations to life in the three games: analysis and recommendation

Status: analysis, 2026-12-06. Decides how the location stills generated under the gouache
bible (drd-game) and the oil-on-canvas bible (northward) get ambient motion, one-shot
animations and parallax in the Vite + React clients, which tools the framework's future
`tools/animate_*` scripts should target, and what the `.gen.json` record must hold for those
derived assets (see `defaults/asset-types.yaml`, `process/generation-record.md`). Every fact
below was read on official pages on **2026-12-06** unless a page date is given; items marked
*(unverified)* rest on secondary sources or could not be confirmed; figures marked ≈ are
arithmetic from cited per-second rates. Prices in USD, excluding VAT. Where the sources had
no number, the gap is stated rather than filled.

## Summary

The short answer: **most ambient motion should not be generated at all.** A painted still
plus a 300 KB MIT runtime (PixiJS 8 and its filters) does water shimmer, heat haze, fog
drift, candle flicker and embers with zero extra asset bytes and a mathematically exact
loop, which is also how Disco Elysium and Sunless Sea did it over hand-painted backgrounds.
AI image-to-video is worth buying for the few "hero" moments where pixels really must move
(trees bending, waves, a title screen) and for one-shot animations that settle back into the
still; in December 2026 that costs **USD 0.20–0.50 per 5 s clip** on MiniMax H3, Kling 3.0,
Luma Ray 3.2 or Wan 3.0, all of which accept the same image as first and last frame (the bake-off narrowed this to Kling 2.6 Pro and 3.0; an identical end frame also pins the motion down, so visibly moving fire or water means dropping it and looping in post). Parallax
is cheapest when the layers are generated separately with the existing image pipeline rather
than cut out of a finished painting. Everything baked ships as VP9 WebM + H.264 MP4 under
1 MB, one decoding loop per screen, with the still as poster and as the
`prefers-reduced-motion` fallback.

| Asset kind | Primary | Fallback | Why |
|---|---|---|---|
| Idle ambience on any location still (water shimmer, heat haze, fog drift, candle glow, embers, dust) | **Runtime shader + particles in PixiJS 8** over the untouched PNG: `DisplacementFilter` driven by a tiling noise or flow map, additive glow sprite with scripted flicker, `ParticleContainer`; all oscillations derived from one master period so the scene loops exactly | Baked VP9/H.264 loop from image-to-video (next row) | Zero extra bytes, no video decoder, exact loop, trivially honours reduced motion, keeps the painter's pixels; the documented recipe of painted-background games |
| Hero "living painting" loops (trees in wind, real rippling water, title screen) | **Image-to-video with the same still as first and last frame: Kling 2.6 Pro via fal, no audio, restrained prompt** for both bibles (bake-off rounds 1–2, 2026-12-07: fidelity equal to Kling 3.0, closest palette, more inherent motion, cheaper); Kling 3.0 standard with end frame for portraits and scenes that must barely move | Kling 3.0 standard *without* the end frame plus the xfade loop when fire, torches or running water must visibly move (review each clip, outdoors expect re-rolls); locally Wan 2.2 FLF2V (Apache-2.0) or LTX-2.5 FLF2V (Community licence) | End-frame support, ≈ USD 0.35–0.45 per 5 s, hosted output rights clean in the EU; an identical end frame suppresses almost all motion in Kling regardless of prompt, `cfg_scale` or 10 s (round 2), so motion must come from the scene or from dropping the end frame |
| One-shot animation that settles back into the still | Same models, 4–5 s, first frame = last frame = still, no loop; Veo 3.1 Fast through Runway when a `seed` matters | Hand-keyed timeline in Rive for simple reveals | The first frame of image-to-video output is a near copy of the input, so the still underneath and a 150 ms crossfade hide the join |
| 2.5D parallax of a location | **Generate the layers, do not split**: background plate + 1–3 foreground elements as separate transparent generations, 3–5 WebP planes in a CSS `perspective` container moved by one pointer/gyro offset | Single still + depth map (Depth Anything V2 Small, Apache-2.0, runs in Transformers.js; DA3-Mono-Large offline) in a PixiJS/Three.js "fake 3D" shader for hero scenes | Avoids hallucinated fills behind cut-outs; few layers is what shipped games do; CSS path needs no engine; both gated by `prefers-reduced-motion` |
| Rigged secondary motion (hanging lamp, banner, foliage sway) | Shader wobble on a masked layer (sin-driven displacement in PixiJS) | **Rive** raster mesh + bones (MIT runtime, 222 KB brotli `canvas-lite`; Cadet USD 108/seat/yr removes the splash screen) | Nothing to buy for simple sway; Rive only when motion must be stateful or interactive |
| Delivery of baked clips | **VP9 WebM + H.264 MP4**, muted, `playsInline`, poster and last frame extracted from the encoded stream, BT.709/limited-range tags, ≤ 1 MB per 6 s loop, one decoding loop per screen | AV1 (SVT-AV1) as a third `<source>` when bytes matter; HEVC-alpha `.mov` + VP9-alpha WebM, or stacked-alpha WebGL, only if a transparent video overlay is unavoidable | Every browser plays one of the two; alpha video is still fragmented in 2026 |

Ruled out: **Runway Gen-4.5 / Gen-4 Turbo** as the generator (first frame only, no loop; the
Runway *API* stays useful as a broker for Kling, H3, Wan, Seedance and Veo), **OpenAI Sora 2**
(API shut down 2026-09-24), **Veo 3.1 preview on the Gemini API** (shut down 2026-10-22; GA
only on Vertex AI), **MiniMax H3 and HunyuanVideo 1.5 open weights run locally** (community
licences exclude the EU; H3 commercial licence from USD 5,000/month), **Hunyuan3D 2.1** and
**World Labs Marble** (EU exclusion; API discontinued 2027-01-08), **Midjourney and Adobe
Firefly video** (no pay-per-clip API), **consumer cinemagraph apps** (Plotaverse, Motionleap,
PhotoMirage: mobile-first or unmaintained, video-only output), **Live2D, DragonBones,
Creature** (proprietary core or no 2026 signal), **animated AVIF/APNG/WebP and sprite sheets
for 1024² loops** (decoded-frame memory, Safari AVIF bugs), **FLUX.1 Fill dev self-hosted**
(non-commercial weights), **Depth Anything V2 Base/Large and DA3 Large/Giant** (CC BY-NC),
**Stable Video Diffusion / Mochi** (superseded). Luma Ray 3.2 is not ruled out but
deprioritised: commercial use only for clips made during a paid term and a perpetual
training licence on uploaded inputs, i.e. on the games' proprietary art.

## 1. AI image-to-video: the market turned over in 2026, and end frames are now the norm

The field re-shuffled during 2026. **Sora 2's Videos API was shut down on 2026-09-24 with
no one-to-one replacement** ([OpenAI](https://developers.openai.com/api/docs/models/sora-2)),
Google shut the Veo 3.1 *preview* endpoints in the Gemini API on 2026-10-22 and points to
Gemini Omni Flash or to the GA models on Vertex AI
([AI Studio](https://aistudio.google.com/docs/video)), where `veo-3.1-generate-001` and
`-fast-` are GA in `us-central1` until at least 2027-05-04
([Vertex](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate)).
Kling went 3.0 → O3 → 4.0 (2026-10-15, 3–30 s, 720p/1080p, *(secondary)* per
[AIML API](https://aimlapi.com/models/kling-video-v4-image-to-video)), MiniMax replaced
Hailuo 2.3 with **H3** and published open weights with day-0 ComfyUI support
([ComfyUI blog](https://blog.comfy.org/p/minimax-h3-day-0-support-in-comfyui)), Alibaba's
Wan 2.5–3.0 went API-only so **Wan 2.2 (Apache-2.0) remains the last open flagship**
([TNW](https://thenextweb.com/news/alibaba-wan3-video-model-after-share-sale)), Lightricks
is at LTX-2.5 ([GitHub](https://github.com/Lightricks/LTX-2)) and Luma at Ray 3.2
([pricing](https://lumalabs.ai/api/pricing)). The practical consequence for a one-person
pipeline is that **one reseller key covers nearly everything**: Runway's developer API lists
Kling 2.5–4, Wan 3, Seedance 2/2.5, MiniMax H3, Veo 3.1 and Gemini Omni next to its own
Gen-4.5 ([Runway pricing](https://docs.dev.runwayml.com/guides/pricing/)), and fal.ai hosts
the same families plus LTX and Luma on pay-as-you-go.

### Returning to the still: first + last frame, loop switches, motion control

For a clip that must settle back into the painting, the model has to accept an explicit end
frame. That is now near-universal. The Runway API reference lists first *or* first + last
frame for Veo 3.1, Kling 2.5 Turbo Pro, Kling 3.0, Kling O3, MiniMax H3 (keyframes or
references, not both), Seedance 2/2.5, Wan 3 and Gemini Omni Flash; **Kling 4 takes first,
middle and last** plus up to ten reference images; **Runway's own Gen-4.5 and Gen-4 Turbo
take a first frame only** ([Runway API](https://docs.dev.runwayml.com/api/)). Vertex Veo 3.1
documents "generation from first and last frame (interpolation)" at 4, 6 or 8 s, 24 fps
([Vertex](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate));
MiniMax bills first/last-frame tasks at the standard rate
([MiniMax pricing](https://platform.minimax.io/docs/pricing)); fal's Kling 2.6 Pro endpoint
takes `start_image_url` + optional `end_image_url`, a `negative_prompt` and `generate_audio`
(default true, which doubles the price)
([fal](https://fal.ai/models/fal-ai/kling-video/v2.6/pro/image-to-video/llms.txt)); Wan 3.0
on fal takes start + end image at 480p/720p/1080p
([fal](https://fal.ai/models/alibaba/wan-3.0/image-to-video)). Locally, Wan 2.2 14B FLF2V
uses the same files as I2V through the `WanFirstLastFrameToVideo` node
([ComfyUI](https://docs.comfy.org/tutorials/video/wan/wan2_2)), LTX-2.5 ships an FLF2V
template ([ComfyUI](https://docs.comfy.org/tutorials/video/ltx/ltx-2-5)) and H3 has
`first_frame`/`last_frame` inputs
([ComfyUI](https://docs.comfy.org/tutorials/video/minimax/minimax-h3.md)); HunyuanVideo 1.5
is first-frame only
([ComfyUI](https://docs.comfy.org/tutorials/video/hunyuan/hunyuan-video-1-5)).

An explicit **loop switch exists only on Luma and Midjourney**. Luma Ray 3.2's `loop`
boolean generates "a seamless loop", but "only valid for standard-dynamic-range generations
without an end frame or keyframes", and single-anchor image-to-video is capped at 5 s
([fal Ray 3.2](https://fal.ai/models/luma/agent/ray/v3.2/image-to-video/llms.txt)); so you
cannot combine Luma's loop with "return to my exact still". Midjourney has `--loop` and
`--end` but no API ([Midjourney docs](https://docs.midjourney.com/docs/video) *(via search
excerpt; official pages returned 403)*). Everyone else needs the same-image-at-both-ends
trick, and Kling's own guide is honest about it: the identical image in both frames
"produces a clip that repeats without a visible jump, though the motion in between isn't
guaranteed to be perfectly even" ([Kling](https://kling.ai/topics/spotify-canvas-maker)).

**Subtle motion is mostly prompted, not dialled.** Midjourney's "Low Motion (default): is
more likely to result in still scenes, low camera motion, slow motion, or subtle character
movements" is the only true low-motion switch found
([Midjourney docs](https://docs.midjourney.com/docs/video)); LTX-2.5 gives a numeric lever
locally ("load the same image as first and last frame, then set strength on the LTXVAddGuide
node to about 0.3", which "reduces camera drift but does not lock the shot",
[ComfyUI](https://docs.comfy.org/tutorials/video/ltx/ltx-2-5)); Firefly turns its Motion
options *off* as soon as an end frame is added
([Adobe](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-images.html)).
Kling's Motion Brush and Static Brush ("fix pixels in the brushed areas, preventing camera
movement") are app features whose coverage on 3.0/4.0 and in the API could not be read (the
official API reference is JS-only); Replicate hosts a `kling-v2.6-motion-control` endpoint
with brush + static brush ([Replicate](https://replicate.com/kwaivgi/kling-v2.6-motion-control)).
Seeds: the Runway API documents `seed` for Gen-4.5, Veo 3.1, all Seedance 2 variants and
H3 Max (which also needs `promptExpansionMode: disabled` for identical results) but **not
for the Kling or hailuo3 rows** ([Runway API](https://docs.dev.runwayml.com/api/)); Luma has
no seed at all; fal's Wan 2.6 and Seedance 2.5 return a `seed` in the output JSON. For the
record file this means: store the seed when the API gives one, and store the output hash as
the record of truth when it does not, exactly as the audio analysis decided for ElevenLabs
SFX.

### Loop seams are an editing problem, not a model setting

Same-image-as-both-ends does not guarantee a clean seam. A Veo case study with 8 s clips
found that "even when you give the same image as the first and last frame, the clip drifts,
so on a loop it visibly jumps every 8 seconds"; the fix was to pick a loop point where
picture and motion match best, stabilise to a locked camera, cross-dissolve the tail into the
head, interpolate to 60 fps across the seam and crop edge artefacts, which cut the measured
restart jump from 3.4× to 1.1× a normal frame step, while a large rolling-wave clip "visibly
morphed when blended" and had to be regenerated as a calmer scene
([Contra](https://contra.com/p/YgLoLZMR-making-ai-nature-videos-loop-forever)). Practitioner
guides add: plan a returning action (breathing, pendulum, pulse), remove the exact duplicate
endpoint frame so there is no hold, keep crossfades short because long dissolves ghost
edges and pulse brightness, and reserve ping-pong for motion that looks natural reversed,
since it inverts water, smoke and walking "which can look wrong even when endpoints match"
([Magic Hour](https://magichour.ai/blog/how-to-make-seamless-ai-video-loops)). The Wan 2.2
community workflow goes further: generate, bridge the last 15 frames into the first 15 with
Wan 2.1 VACE, upscale, interpolate to 60 fps and **ColorMatch against the reference image
because of colour drift and VAE shift**; users report grey gaps at the seam when blend counts
mismatch and out-of-memory at 12 GB even with Q4 quantisation
([CivArchive](https://civarchive.com/models/1869481/wan-22-perfect-loops)). Colour drift is
the main reason an animated painting stops looking like its own still, so colour-matching
the whole clip to the source PNG belongs in every pipeline, not only in the local one. No
controlled study comparing seam quality across Kling, Veo and H3 exists; evidence is this
one case study plus community reports.

### What it costs

All hosted image-to-video is cheap relative to artist time; a 5 s 720p clip without audio
runs from USD 0.20 to about USD 2.40 depending on the model. The cheapest decent options
are **MiniMax H3-Lite at USD 0.04 per output second (≈ 0.20 per 5 s) and H3 at 0.08/s
(≈ 0.40)**, first/last-frame at the standard rate, no free tier
([MiniMax](https://platform.minimax.io/docs/pricing)); **Luma Ray 3.2 at USD 0.15 (540p) /
0.30 (720p) per 5 s** through fal, billed per 5 s block ([Luma agents
pricing](https://docs.agents.lumalabs.ai/guides/pricing/), [fal](https://fal.ai/models/luma/agent/ray/v3.2/image-to-video/llms.txt));
**Kling 2.6 Pro at USD 0.07/s without audio (0.35 per 5 s)**, 0.14/s with audio
([fal](https://fal.ai/models/fal-ai/kling-video/v2.6/pro/image-to-video/llms.txt)); **Kling
3.0 standard at 9 Runway credits/s without audio (≈ 0.45 per 5 s)**, Kling 4 at 15.7 cr/s
720p (≈ 0.785), Wan 3 at 10 cr/s 720p (≈ 0.50), Veo 3.1 at 20 cr/s without audio (a
minimum 8 s clip ≈ 1.60), Veo 3.1 Fast at 10 cr/s, Seedance 2.5 at 30 cr/s 720p with an
80-credit minimum (≈ 1.50 per 5 s); Runway credits cost USD 0.01, API credits are a separate
wallet from subscription credits ([Runway pricing](https://docs.dev.runwayml.com/guides/pricing/),
[credits](https://help.runwayml.com/hc/en-us/articles/15124877443219-How-do-credits-work)).
LTX-2.5 Fast on fal is USD 0.09/s at 720p (≈ 0.45)
([fal](https://fal.ai/models/lightricks/ltx-2.5/image-to-video/fast)); Wan 3.0 on fal is
0.10/s at 720p ("5s video at 720p costs $0.50", [fal](https://fal.ai/models/alibaba/wan-3.0/image-to-video));
Gemini Omni 1.2 Flash works out at ≈ 0.07/s at 720p, no free tier
([AI Studio pricing](https://aistudio.google.com/docs/pricing)). **No hosted video API offers
a free video tier.** The volume example in the notes, 40 scenes × 3 variants × 5 s at 720p,
comes to roughly USD 24 on H3-Lite, 42–60 on Kling, 36 on Luma, 60 on Wan 3.0 and 120+ on
Veo with audio, so price should not drive the choice; loop quality and licensing should.
Always pick the no-audio variant for ambient loops: it halves the price on Kling 2.6 and
Veo. Gaps: Google's own Vertex per-second Veo price and Kling's official API price list could
not be retrieved; the Runway minimum credit purchase is not in the notes.

### Licences: hosted output is clean, open weights are not (for the EU)

Every major hosted vendor lets you own and use outputs commercially, with conditions. Kling's
paid/API terms are the friendliest read: "the intellectual property rights of the AI-generated
content still belong to you", "use of the AI-generated content for commercial purposes is
not restricted", and "we will not use ... your data to train, retrain, or otherwise improve
the Services" ([Kling paid-service protocol](https://kling.ai/document-api/guides/protocols/paid-service.md)).
Runway's help centre says creations are "yours to use without any non-commercial
restrictions from us", but its ToS retains a licence to use content for model training
except on Enterprise, and free-plan output is watermarked
([Runway help](https://help.runwayml.com/hc/en-us/articles/21668707517587-Can-I-use-the-content-I-made-in-Runway-for-commercial-purposes),
[ToS](https://runwayml.com/terms-of-use)). Luma's ToS (2026-05-14) grants ownership of
Output but "it can only use the Outputs for commercial purposes if the Outputs were produced
during an active Subscription Term", and takes a perpetual, irrevocable training licence on
paid-tier Input and Output ([Luma ToS](https://lumalabs.ai/legal/tos)); the separate API
terms were not read. Veo outputs carry C2PA Content Credentials
([Vertex](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate)).
Among open weights, **Wan 2.2 is Apache-2.0**
([ComfyUI](https://docs.comfy.org/tutorials/video/wan/wan2_2)), **LTX-2.x is free for
companies under USD 10M revenue and "Licensor claims no rights in the Output"**
([LTX licence](https://ltx.io/model/license)), while **MiniMax H3's community licence covers
commercial use only outside the US, EU, UK and Korea**; inside them a commercial licence
starts at USD 5,000/month, though Comfy Cloud and MiniMax's hosted API include output rights
([ComfyUI H3 docs](https://docs.comfy.org/tutorials/video/minimax/minimax-h3.md),
[NYU Shanghai note](https://rits.shanghai.nyu.edu/ai/minimax-ships-h3-weights-with-the-us-and-eu-excluded/)),
and HunyuanVideo 1.5's licence is reported to exclude the EU, UK and South Korea
([HF card](https://huggingface.co/tencent/HunyuanVideo-1.5), [AlphaSignal](https://alphasignal.ai/model/tencent-s-hunyuanvideo-1-5-shrinks-open-video-ai-to-fit-14-gb-gpus)).
Usage rights are not copyright: purely AI-generated footage may not be copyrightable even
where the platform allows commercial use
([HackerNoon checklist](https://hackernoon.com/can-you-use-ai-generated-video-commercially-heres-the-checklist-tool-by-tool)).
Whose terms govern Kling output bought *through* Runway (Kling's no-training clause or
Runway's training licence) is a gap in the notes and an open question below.

### Painterly inputs: no benchmark, only consensus

No head-to-head test of gouache or oil inputs across the 2026 models exists. The nearest
evidence is consistent but secondary: Krea's guide calls Hailuo 2.3 "the best model for
animation on Krea, especially for 2D animation, cartoon styles, and anime"
([Krea](https://www.krea.ai/docs/user-guide/features/video)); a roundup names Hailuo 2.3
"the strongest general model for stylized motion", Vidu Q3 for anime/illustration and Kling
3.0 the "strongest overall pick" with "less 2D-specific finish"
([tryinfer](https://tryinfer.com/best/ai-models-for-anime-video)); Luma is noted for
interpretive drift away from the reference
([Atlas Cloud](https://www.atlascloud.ai/blog/guides/kling-ai-vs-runway-vs-luma)); LTX-2.5
"image quality trails closed models in blind tests" (Arena I2V Elo 918 vs 1128 for H3,
[leaderboard](https://theailiveshow.com/leaderboard/open-models/)). The only painterly-specific
resources are a Wan 14B "Flow Oil" LoRA with separate style-retention builds because style
degrades at other settings ([HF](https://huggingface.co/latentcat/flow-oil-WAN14BT2V)), the
training-free "Every Painting Awakened" framework ([arXiv](https://arxiv.org/abs/2503.23736v1)),
and a fal Wan 3.0 example prompt asking to keep "the reference image's original composition,
palette, and brushwork, with the impasto strokes holding their identity as they move"
([fal](https://fal.ai/models/alibaba/wan-3.0/image-to-video/examples)). That prompt pattern,
plus negative prompts where the API allows them (Kling, Wan, LTX), is the starting point for
both bibles; the bake-off decides the rest.

### Local generation on a 12–24 GB card

The realistic local choices are Wan 2.2 (5B TI2V "should fit well on 8GB vram", 14B
I2V/FLF2V in fp8 or GGUF, [ComfyUI](https://docs.comfy.org/tutorials/video/wan/wan2_2);
a 4090 at fp8 640×640×81 frames used 83 % of 24 GB,
[ComfyUI Fun InP](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-inp.md)); LTX-2.5
(int8 distilled 22B, Gemma-4 12B text encoder, FLF2V template, up to 50 fps with audio,
[ComfyUI](https://docs.comfy.org/tutorials/video/ltx/ltx-2-5)), which "realistically needs
a 24GB card" ([leaderboard](https://theailiveshow.com/leaderboard/open-models/)); and
MiniMax H3 (int8 build 21 GB, 1344×768 at 24 fps, Arena I2V #1, but licence-blocked for EU
commercial use, [ComfyUI](https://docs.comfy.org/tutorials/video/minimax/minimax-h3.md)).
Community reports put Wan 2.2 14B loops on a 12 GB RTX 4070 with the 4-step lightx2v LoRA
([blog](https://yanchen184.github.io/ai-lecturer-bob/blog/rtx-4070-wan22-i2v-loop)), while
the VACE-bridge loop workflow OOMs at 12 GB ([CivArchive](https://civarchive.com/models/1869481/wan-22-perfect-loops)).
No official VRAM tables exist for these builds, and Wan 2.2 14B's 16 fps output
*(unverified)* needs frame interpolation before web playback. Local only pays off if the
user's GPU is already known to have 24 GB and volumes grow; at the volumes above, hosted
generation costs less than a weekend of setup.

## 2. Cinemagraph, procedural and rigging: animate without regenerating a pixel

### Consumer cinemagraph apps bake to video and belong to pre-visualisation at most

The "motion arrows + anchor points + freeze mask" category is alive but mobile-first:
Motionleap (Lightricks) advertises arrows for motion direction, anchor points, a Freeze
brush, "AI water animation" and Live Wallpaper export, with in-app purchases from USD 3.99 to
59.99 ([App Store](https://apps.apple.com/us/app/motionleap-by-lightricks/id1381206010));
Plotaverse is an iPhone/iPad all-access subscription (regional listings EUR 15.99/month,
99.99/year, [App Store NL](https://apps.apple.com/nl/app/plotaverse-pro/id1244669793?uo=4));
Corel PhotoMirage is a USD 69.99 Windows perpetual tool still sold by retailers but stuck on
its 2018 build, and photomirage.com no longer hosts it
([Newegg](https://www.neweggbusiness.com/corel-photomirage/p/9B-32-092-210),
[FileHorse](https://www.filehorse.com/download-corel-photomirage/)). All three use the same
model (sparse velocity field + zero-velocity anchors + mask, advected with a crossfade) and
output MP4, not a runtime asset. The serious desktop routes to a *baked* loop are Procreate
Dreams (USD 12.99 one-time, iPad, PNG sequences with transparency, ProRes/HEVC,
[App Store](https://apps.apple.com/us/app/procreate-dreams/id1595520602)) and After Effects
(USD 22.99/month single app, Puppet pins plus Displacement/Fractal Noise,
[Adobe plans](https://adobe.com/creativecloud/plans.html?a=1),
[Puppet](https://helpx.adobe.com/after-effects/using/animating-puppet-tools.html)). Cavalry,
acquired by Canva in February 2026, is now "Free for Individuals" with Lottie export
([cavalry.studio](https://cavalry.studio/), [TechCrunch](https://www.techcrunch.com/2026/02/23/canva-acquires-startups-working-on-animation-and-marketing/)),
the only tool in this group with a natural web runtime, but Lottie carries raster only as
embedded images with transforms, so its fit for painterly ambient motion is limited
*(inference)*. Adobe Animate was announced discontinued on 2026-02-02 and then moved to
maintenance mode ([TechCrunch](https://techcrunch.com/2026/02/02/adobe-animate-is-shutting-down-as-company-focuses-on-ai/)).

### The runtime shader stack is free, small and exactly what shipped painted games used

Everything needed for candle flicker, water and heat wobble, fog drift and ember or snow
particles exists as MIT, browser-native building blocks. **PixiJS 8.23 is 255 KB gzipped**
(measured 2026-12-06) with built-in `DisplacementFilter` (red channel = horizontal offset,
green = vertical, `scale` a live `Point` you animate per frame,
[PixiJS docs](https://pixijs.download/release/docs/filters.DisplacementFilter.html)), and
the separate `pixi-filters` 6.1.5 collection adds **43 KB gzipped for the whole set,
tree-shakable per filter**: Godray (angle, gain, lacunarity, `time`), Reflection (a water
reflection distortion with amplitude, wavelength, boundary, `time`), Shockwave (ripple),
SimpleLightmap (a cheap multiply-lighting overlay), Adjustment, Glow and others
([pixi-filters](https://pixijs.io/filters/docs/)). Three.js 0.187 is ≈ 195 KB gzipped and its
`Water.js` / `WaterRefractionShader` examples are the minimal "wobble a painted lake" recipe:
a `time` uniform scrolling UV sets over a DuDv map and offsetting the sample by `rg * strength`
([Water.js](https://sources.debian.org/src/three.js/111%2Bdfsg1-3/examples/jsm/objects/Water.js),
[WaterRefractionShader](https://sources.debian.org/src/three.js/111%2Bdfsg1-3/examples/jsm/shaders/WaterRefractionShader.js)).
Flow maps are the right tool for *directional* water or smoke in a painting: a per-pixel 2D
UV offset added as `flow * time`, which must be phased with two offset samples blended by a
triangle wave or a seam appears each cycle ([vfxdoc](https://vfxdoc.readthedocs.io/en/latest/articles/flowmaps/));
free authoring exists in Flowmap Painter and a Blender add-on
([DigitalProduction](https://digitalproduction.com/2021/04/02/flow-map-painter-tool/)).
Omnidirectional shimmer needs only displacement noise.

This is the documented recipe of the games closest to the user's case. ZA/UM wrote that in
Disco Elysium "everything that is animated, is possible to pick up, or appears only in
certain times will be added to the game in realtime instead of being painted into the
background": the sea is a flat plane with a sea shader plus a layer containing "a flow map
that fakes water moving in a chosen direction", weeds and kelp are hand-painted transparent
planes with a distortion effect, and fish, ripples, seagulls and wind-blown debris add motion
to the static painting ([Disco Elysium devblog](https://discoelysium.com/devblog/2019/01/23/from-render-to-paintover)).
Failbetter's Sunless Sea added lighting and effects "afterwards in Unity" over hand-painted
textures and relied on "cheap tricks": a slight rocking transform for weight and particle
emitters for wake, smoke and fog that "keep emitting for a long time" once configured
([Failbetter](https://www.failbettergames.com/news/rocking-the-boat-and-other-cheap-tricks)).
Stoic's Banner Saga: "Nothing in The Banner Saga is painted flat, it's all bits and pieces so
that we can move them against each other" ([GameBanshee](https://gamebanshee.com/news/108934-the-banner-saga-art-blog-on-combat.html)).
None of these documents normal-mapped dynamic lighting on painted backgrounds; the painted
"flicker" appears to be additive glow sprites and particles *(inference)*. That matters
because normal-map tools (Laigter, free and open source,
[docs](https://laigter.readthedocs.io/en/latest/Introduction/intro.html); SpriteIlluminator
USD 49.99 with AI generation, [CodeAndWeb](https://www.codeandweb.com/spriteilluminator))
infer height from luminance and edges, so brush texture becomes bumpy relief; a Godot user
had to lower normal strength to fix night-scene artefacts
([Godot forum](https://forum.godotengine.org/t/problem-with-normal-maps-at-night/119111)).
Use normals, if at all, at low strength and only to move the *light direction* during a
flicker.

### Rigging: Spine is the most complete, Rive the cheapest to ship, neither is needed on day one

For organic sway on a painted raster, **Spine Professional (USD 449 list, 379 on sale,
one-time, meshes and IK are Professional-only, Enterprise required at ≥ USD 500k revenue)**
is the most complete, and Spine 4.2's physics constraints are the only *built-in procedural*
sway in this group: wind and gravity per bone, computed at runtime, for "hair, clothing" and
by extension lamps and foliage ([Spine purchase](https://esotericsoftware.com/spine-purchase),
[physics](https://esotericsoftware.com/spine-physics-constraints)). The official
`spine-pixi-v8` runtime (PixiJS ≥ 8.16, WebGL/WebGPU) measured 107 KB gzipped without
PixiJS, under the Spine Runtimes licence, not MIT ([spine-pixi](https://esotericsoftware.com/spine-pixi)).
**Rive** is the cheapest to ship on the web: Free with a splash screen, Cadet USD 17/seat/month
or 108/year, MIT runtimes with "no royalties, no revenue share, no runtime fees", raster mesh
deformation with bones and per-vertex weights, and Loop / Ping-Pong timeline modes
([pricing](https://rive.app/docs/account-admin/pricing.md), [runtimes](https://rive.app/runtimes),
[meshes](https://rive.app/docs/editor/manipulating-shapes/meshes),
[timeline](https://rive.app/docs/editor/animate-mode/timeline)), but its runtime is heavy
WASM: **222 KB brotli for `canvas-lite`, 567 KB for `canvas`, 648 KB for `webgl2`**
([runtime sizes](https://rive.app/docs/runtimes/runtime-sizes.md)). Live2D Cubism is cheap
(≈ USD 89/year for indies, SDK free below ¥10M revenue, web apps under plans B/E/G,
[store](https://store.live2d.com/en/), [SDK licence](https://www.live2d.com/en/sdk/license/))
but the Core is proprietary and the tooling is built for character faces. DragonBones shows
no 2026 activity and Creature has no retrievable vendor page. Given that the games' art is
AI-generated and no animator is on the team, rigging is a deferred option: a sin-driven
displacement on a masked layer covers a swinging lamp; Rive enters only when a scene needs
stateful, interactive motion that shaders cannot express.

### AI helpers that keep the painter's pixels

The semi-generative helpers are mature and mostly free. SAM 3 (Meta, 2025-11-19) segments by
noun-phrase text prompt, exemplar or point, under the custom "SAM License" that is
royalty-free and permits commercial use, with checkpoints gated on Hugging Face
([Meta](https://ai.meta.com/blog/segment-anything-model-3/), [licence summary](https://roboflow.com/model-licenses/segment-anything-3),
[GitHub](https://github.com/facebookresearch/sam3)); it produces the "water", "smoke",
"foliage", "flame" masks that bound each shader effect. DeepBump gives ML normals and
heights with Blender and ComfyUI nodes ([GitHub](https://www.Github.com/HugoTini/DeepBump)).
The research line the user would really want, an oscillation prior for painted trees and
candles, is not available as a tool: Google's Generative Image Dynamics (CVPR 2024 best
paper) predicts a spectral volume from one image and renders seamless loops with an
interactive WebGL2 demo, but **no code or product was released**
([project page](https://generative-dynamics.github.io)); DreamLoop (arXiv 2026-01-06) uses
the photo as first and last frame with static tracks to keep the background still
([arXiv](https://arxiv.org/abs/2601.02646)) and Sketch2Cinemagraph predicts motion fields
from user-drawn motion sketches on *stylised* landscapes ([arXiv](https://arxiv.org/abs/2412.00638)),
both research-only and diffusion-based, so outside the "no regeneration" constraint.

### Loops in shaders are exact; loops in video are hidden

In a runtime shader, choose one master period T and derive every oscillation from
`sin(2π·k·t/T)` with integer k, and sample noise along a circle in the (z,w) plane of a 4D
field so frame N equals frame 0 ([Otago noise pages](https://www.cs.otago.ac.nz/graphics/Geoff/NoisePages/Loops.html),
[SideFX forum](https://www.sidefx.com/forum/post/464121/)); hashing time directly as a third
dimension yields a visible pulsing rhythm, as do octave rates that are multiples of each
other ([gamedev.net](https://gamedev.net/news/5376-shader-library-procedural-gpu-patterns/)).
Then the whole scene loops exactly and there is no seam at all, which is the main technical
reason to prefer runtime effects over baked video. For baked video the standard is a 1–2 s
tail-over-head crossfade or ping-pong, and "most cinemagraphs run two to five seconds before
repeating" ([Figma](https://www.figma.com/resource-library/how-to-make-a-cinemagraph/)); the
"4–8 s typical ambient loop" figure from the brief was not found in any source. One VN devlog
warns that "the smaller the loop, the more noticeable they are" and that short loops "can
look a little too overly animated" ([Kindling devlog](https://mykanthrope.itch.io/kindling/devlog/661655/devlog-06jan24)),
so 5–6 s is a reasonable compromise to playtest, not a sourced rule.

## 3. 2.5D parallax: generate the layers, keep them few, and gate the motion

### Depth models: one permissive browser model, one permissive offline model, no painterly benchmark

**Depth Anything V2 Small (24.8M params, Apache-2.0) is the only production-friendly,
fully permissive model with ready-made ONNX weights** and a one-line Transformers.js
`pipeline('depth-estimation', 'onnx-community/depth-anything-v2-small')` that runs on WebGPU
([DA V2 README](https://raw.githubusercontent.com/DepthAnything/Depth-Anything-V2/main/README.md),
[HF card](https://huggingface.co/onnx-community/depth-anything-v2-small),
[Transformers.js](https://github.com/huggingface/transformers.js/blob/main/README.md)); the
Base and Large variants are CC-BY-NC. **Depth Anything 3** (ByteDance Seed, 2025-11-14, ICLR
2026 oral) adds Apache-2.0 Small, Base, Metric-Large and Mono-Large checkpoints (Mono-Large
predicts depth directly rather than disparity), with Large/Giant/Nested under CC BY-NC and
no official ONNX export; the `-1.1` retrained checkpoints supersede the originals
([DA3 README](https://raw.githubusercontent.com/ByteDance-Seed/Depth-Anything-3/main/README.md)).
Apple Depth Pro's status is contradictory (permissive LICENSE text vs an `apple-amlr` tag;
Depth Pro 2 is research-only, [HF](https://huggingface.co/apple/DepthPro-hf),
[DepthPro2](https://huggingface.co/apple/DepthPro2-focal)); Marigold is OpenRAIL++-M
([HF](https://huggingface.co/prs-eth/marigold-depth-v1-1)). Evidence on painterly input is
indirect: the "Illustrator's Depth" paper (Adobe/Caltech/Inria authors, Nov 2025) notes that
monocular depth models "are explicitly trained to ignore" flat media like paintings and
posters, and proposes a discrete layer index instead
([arXiv](https://arxiv.org/abs/2511.17454)); an older review found MiDaS gives plausible depth
for "line drawings and paintings, as long as some visual depth cues remain"
([Roboflow](https://blog.roboflow.com/depth-estimation-models/)). In practice a painting with
atmospheric perspective and overlapping shapes gives usable relative depth; a flat graphic
style gives nothing, and the fallback is painting the depth map by hand as the 2019 Codrops
tutorial did ([Codrops 2019](https://tympanus.net/codrops/2019/02/20/how-to-create-a-fake-3d-image-effect-with-webgl/)).
Store depth at 16 bits or as float and blur it slightly: an 8-bit map has 256 levels and
turns smooth gradients into flat steps, which the Codrops 2026 relighting article fixes by
float conversion and half-float textures ([Codrops 2026](https://tympanus.net/codrops/?p=119000)).
Depth belongs at authoring time: one inference per painting produces a static PNG; the
runtime needs only the shader. No benchmark of any depth model on gouache or oil exists, and
no browser inference timings were found.

### Layer separation: splitters hallucinate, so generate the layers instead

2025–2026 brought real image-to-RGBA-layers tooling, but every tool shares one weakness:
overlapping objects force it to invent what is behind. Qwen-Image-Layered (Dec 2025, 20B,
Apache-2.0) decomposes an image into N RGBA layers at a recommended 640-px bucket
([HF](https://huggingface.co/Qwen/Qwen-Image-Layered)), and a January 2026 review found it
"highly dependent on the input image conditions, not a finished production solution"
([Medium](https://medium.com/@302.AI/qwen-image-layered-splitting-image-into-layers-can-it-truly-replace-photoshop-3e7da51915fb));
Canva Magic Layers went to public beta on 2026-03-11 for Pro subscribers, alongside
Image2Layer, Layer.ai and ImageToLayers with PSD export ([Luma article](https://lumalabs.ai/news/canva-magic-layers-alternatives)).
Inpainting behind a cut-out is still Photoshop Generative Fill, recommended "since it only
needs to extend an existing background" ([PHLEARN](https://phlearn.com/tutorial/how-to-animate-your-photos-in-after-effects/)),
or a locally licensed model; **FLUX.1 Fill dev weights are non-commercial without a BFL
licence** ([HF](https://huggingface.co/black-forest-labs/FLUX.1-Fill-dev)). For AI-generated
paintings this whole problem disappears if the layers are generated rather than split: a
background plate prompted without foreground objects, then one to three foreground or
midground elements generated on a transparent background through the existing `generate.py`
(`background: transparent` is already a recorded parameter) and matted. Natural overdraw
comes for free and nothing is hallucinated. When an existing painting must be split, SAM 3
text prompt → dilated mask → Generative Fill is the route, three layers (background,
midground, foreground) are usually enough, and a fourth "sky" layer only when atmospheric
perspective is already present *(inference)*.

### Products export video; only depth maps and glTF cards are useful intermediates

Immersity AI (ex-LeiaPix; pricing now on leiainc.com) is the mainstream SaaS: free tier at
720p with watermark and no commercial use, paid plans from USD 4.99/month (500 credits) to
99.99 (20,000), 4K and commercial use on paid plans, credits expiring monthly, and exports
of MP4/MKV in SBS and anaglyph, Apple spatial video, GIF at 360p and a **PNG depth map**
([leiainc.com/pricing](https://www.leiainc.com/pricing)); the depth PNG is the one useful
intermediate (bit depth unknown). Open-source authoring: Parallax Maker (AGPL-3.0; depth →
SAM cards → SD inpaint → glTF 2.0 scene, [GitHub](https://github.com/provos/parallax-maker))
is the only tool producing a scene three.js could load directly, and DepthFlow (AGPL-3.0;
ray-marched GLSL parallax, seamless loops, "up to 8k at 50fps on an RTX 3060-class GPU",
[GitHub](https://github.com/BrokenSource/DepthFlow)) is the free way to pre-render a parallax
video for a title screen. AGPL binds the tool, not the assets you make with it (standard
reading, not legal advice). Generative 3D is the wrong tool: World Labs Marble turns an image
into a Gaussian-splat world for ≈ USD 0.18–2.46 but "World API will be discontinued on
January 8, 2027" with credit purchases ending 2026-12-08 ([World Labs pricing](https://docs.worldlabs.ai/api/pricing.md));
a splat changes the medium from brushstrokes to volumetric fuzz and costs multi-MB per scene.

### Runtime: CSS layers for everything, a depth shader for hero scenes

Two proven patterns exist. Layered transparent planes moved with CSS 3D transforms are what
react-parallax-tilt (mouse, touch, `gyroscope` prop with the iOS 13+ permission flow,
[README](https://raw.githubusercontent.com/mkosir/react-parallax-tilt/main/README.md)) and
react-next-parallax (per-layer `offsetMultiplier`, inspired by atropos,
[GitHub](https://github.com/rashidshamloo/react-next-parallax?ref=pkgstats.com)) wrap, and
a 40-line hook does the same. The "fake 3D" shader samples the painting at
`uv + mouse * depth` in one full-screen pass ([Codrops 2019](https://tympanus.net/codrops/2019/02/20/how-to-create-a-fake-3d-image-effect-with-webgl/),
[WebGPU Unleashed](https://shi-yan.github.io/webgpuunleashed/2D_Techniques/implementing_fake_3d.html)),
implementable in PixiJS as a `DisplacementFilter` whose map sprite must be on the stage and
whose map texture gets `addressMode = 'repeat'` for scrolling, and which on the WebGPU
renderer needs a `gpu` program or is skipped ([PixiJS filters reference](https://github.com/pixijs/pixijs/blob/dev/skills/pixijs/references/filters.md));
Codrops' August 2026 article pushes it to depth-derived normals and ray-marched soft shadows
in a TSL `MeshPhongNodeMaterial` ([Codrops 2026](https://tympanus.net/codrops/?p=119000)).
Layered PNGs multiply the pixel budget (each layer is full-canvas with alpha); the depth
approach needs one colour image plus one grayscale map but costs a full-screen fragment pass
per frame. Layer count is the performance lever: a design with "dozens of parallax layers"
ran on high-end PCs but was unplayable on mobile ([Wayline](https://www.wayline.io/blog/parallax-scrolling-game-development-pitfalls)),
a Godot user with 15 layers found fewer ran better
([Godot forum](https://forum.godotengine.org/t/parallax-2d-and-its-cons/140206)), and Godot's
own tutorial uses five scroll factors, 0.7 / 0.5 / 0.3 / 0.2 / 0.1 for forest, hills, low
clouds, high clouds and sky ([Godot docs](https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html)).
No measured mobile FPS or memory numbers for either approach on 2026 phones were found.

### Authoring: few layers, true perspective, painted-in lighting, small amplitude

Practitioner guidance converges. Banner Saga's artist "took a piece of Eyvind Earle's work
and split it into separate layers to test parallax", the mobile port "reduced the parallaxing
textures on screen", and controlling which layers move let the team bake lighting and
shadows into them ([PocketGamer](https://www.pocketgamer.biz/feature/60429/the-making-of-the-banner-saga/),
[GameBanshee](https://gamebanshee.com/news/108934-the-banner-saga-art-blog-on-combat.html)).
The Everdream devlog spreads painted elements in depth under a perspective camera so distant
layers also scale, rotates some layers so one side is nearer, keeps the effect subtle and
lets lighting "bring everything together" ([itch devlog](https://theeverdream.itch.io/the-everdream/devlog/811175/2d-with-a-little-depth-as-a-treat));
keep layers facing the viewpoint and allow translation but not camera rotation
([80.lv](https://80.lv/articles/inside-the-making-of-2-5d-parallax-animation-for-music-artist)).
Hollow Knight: Silksong's world is built from several background layers at different Z
depths aligned to the camera's 3D angle, also in the main menu
([80.lv teardown](https://80.lv/articles/hollow-knight-silksong-s-game-world-isn-t-actually-2d)),
and Ori gave each of 7,000+ hand-painted graphics "different lighting, color, and movement
sets" ([Xbox Wire](https://news.xbox.com/en-us/?p=4339)). The games closest to a painted
gamebook are Banner Saga's travel scenes, not platformers: three layers of translation plus
slight perspective scale is the sweet spot. The "2–5 % of width" maximum foreground offset
requested in the brief appears in no primary source; treat it as a playtest starting point,
together with 1–2 px edge softening, per-layer fog tint matching atmospheric perspective and
identical light direction across layers *(synthesis, unsourced numbers)*.

## 4. Shipping it: formats, seams, the still↔video join, budgets, accessibility, provenance

### Formats: VP9 + H.264 for opaque loops; alpha is still a mess

For opaque painted loops ship a VP9 WebM first and an H.264 MP4 second; every current browser
plays one of them, and AV1 is an optional third source that saves ≈ 30–40 % but is
hardware-decoded on Apple devices only from iPhone 15 Pro / M3 class
([Archibald](https://jakearchibald.com/2024/video-with-transparency/)). Alpha is the
fragmented part: VP9-alpha WebM plays in Chrome and Firefox, HEVC-with-alpha `.mov` is the
Safari route, AV1 has no native alpha, animated AVIF is slow everywhere and broken in Safari
([Archibald](https://jakearchibald.com/2024/video-with-transparency/)). **WebKit's VP9-alpha
fix (bug 275908) was committed to main on 2026-11-10, but no shipping Safari version
containing it was found** ([WebKit bug](https://bugs.webkit.org/show_bug.cgi?id=275908);
Safari 27 release notes could not be fetched), so a transparent overlay in 2026 still means
HEVC `.mov` listed first plus VP9 WebM ([Rotato, 2026-08-19](https://rotato.app/blog/transparent-videos-for-the-web)),
or Archibald's stacked-alpha trick (colour on top, alpha as greyscale below, composited in
WebGL; his 460 kB stacked AV1 beat 1.1 MB native VP9-alpha and 3.4 MB HEVC-alpha, and the
alpha half added ≈ 8 kB; published as `stacked-alpha-video` on npm). FFmpeg's
`hevc_videotoolbox` alpha path is called "very beta" by a developer and ghosts semi-transparent
edges ([trac 9531](https://trac.ffmpeg.org/ticket/9531)). The cleaner answer for fog over a
still is the shader from section 2, which needs no alpha codec at all. Autoplay is
unproblematic: "Muted autoplay is always allowed", `play()` rejects with `NotAllowedError`
when blocked ([Chrome](https://developer.chrome.com/blog/autoplay)), and without `playsinline`
"your iPhone visitors see a fullscreen video player instead of a background loop"
([Mux](https://www.mux.com/articles/add-background-video-website-hls-performance)).

### Seamless looping: make the file loop, do not trust the attribute

No browser guarantees a gapless `loop`. Firefox's seamless-looping meta-bug is open and notes
some loops still leave a gap ([Bugzilla 1498733](https://bugzilla.mozilla.org/show_bug.cgi?id=1498733)),
WebKit stuttered on short looping clips and the reporter's manual JS loop avoided it
([WebKit 225136](https://bugs.webkit.org/show_bug.cgi?id=225136)), and a Chromium engineer's
position is that gapless playback is the job of WebAudio and MSE, not the `loop` attribute
([W3C list](https://lists.w3.org/Archives/Public/public-whatwg-archive/2014Oct/0254.html)).
The robust pattern is to make the clip loop invisibly on its own (tail crossfaded into head,
identical first and last frame) so a restart hitch lands on two near-identical frames, keep
an `ended → currentTime = 0; play()` fallback, and, for one hero loop, alternate two elements
with an opacity swap. Encode with a single keyframe at frame 0 so there is no quality pulse
mid-loop (Google's VP9 guide already uses `-g 240`, i.e. 8 s between keyframes at 30 fps,
[Google VP9 VOD](https://developers.google.com/media/vp9/settings/vod)); whether libvpx
treats `-g` larger than the clip length as exactly one keyframe was not verified against the
trac wiki, which was behind a bot wall. No 2025–2026 measurement of gap length per browser
exists; evidence is bug-tracker anecdote.

### The still↔video "pop" has four causes and two fixes

The visible pop when a PNG gives way to its video comes from independent mismatches: YUV
matrix (BT.601 vs BT.709), range (limited 16–235 vs full), transfer assumptions (browsers
treat BT.709 as sRGB; untagged files get guessed) and 4:2:0 chroma subsampling that softens
saturated edges. FFmpeg ticket 8056 shows a yellow shift from an untagged RGB → limited-range
conversion ([trac 8056](https://trac.ffmpeg.org/ticket/8056)), an ffmpeg-user thread fixed a
darker extracted PNG by declaring the BT.709 input matrix in `scale`
([ffmpeg-user](https://ffmpeg.org/pipermail/ffmpeg-user/2016-January/029929.html)), Mozilla
bugs document both browsers treating BT.709 as sRGB and a GIF-derived MP4 washing out
([Bugzilla 1783458](https://bugzilla.mozilla.org/show_bug.cgi?id=1783458),
[1789397](https://bugzilla.mozilla.org/show_bug.cgi?id=1789397)), and Archibald uses limited
range for ≈ 15 % smaller files with 10-bit as the banding fix
([Archibald](https://jakearchibald.com/2024/video-with-transparency/)). Fix one is at encode
time: tag everything (`-colorspace bt709 -color_primaries bt709 -color_trc bt709
-color_range tv`, `scale=in_range=full:out_range=tv:out_color_matrix=bt709`) and verify with
`ffprobe`. Fix two is at switch time: **derive the poster and the final still from the
decoded video**, not from the master PNG, and crossfade 100–200 ms instead of cutting; for
the "settle" clip, `pause()` on `ended` and keep the element visible, fading the PNG in
lazily. Three.js's `VideoTexture` needs `colorSpace = SRGBColorSpace` for the same reason
([three.js](https://threejs.org/docs/pages/VideoTexture.html) *(doc body not fetched)*).
How Chrome, Safari and Firefox colour-manage `<video>` against `<img>` on P3 phone displays
is undocumented in the sources.

### Budgets: one decoding loop per screen, unmount rather than pause on iOS

iOS counts a paused element against the hardware-decoder budget
([WebKit 176282](https://bugs.webkit.org/show_bug.cgi?id=176282)), keeps a no-concurrent-
playback restriction for audible video ([WebKit 162366](https://bugs.webkit.org/show_bug.cgi?id=162366),
[webkit-dev 2025](https://lists.webkit.org/pipermail/webkit-dev/2025-May/032757.html)), and one
report says iOS 18 Safari "is not able anymore to even play 3 videos simultaneously" where
17.7 played more than ten ([WebKit 283716](https://bugs.webkit.org/show_bug.cgi?id=283716));
a player vendor claims a 16-video page limit *(unverified)*. Chrome Android pauses offscreen
muted autoplay video to save power and resumes on visibility
([blink-dev](https://groups.google.com/a/chromium.org/d/msg/blink-dev/Q1cnzNI2GpI/-T5luh_xAwAJ)),
so a React component must not read a browser-issued `pause` as user intent.
`requestVideoFrameCallback` is Baseline (Chrome 83, Safari 15.4, Firefox 132) and uploads one
texture per presented frame rather than per rAF when video is used in WebGL
([caniuse](https://caniuse.com/mdn-api_htmlvideoelement_requestvideoframecallback),
[web.dev](https://web.dev/articles/requestvideoframecallback-rvfc)); iOS plays a video texture
only if the element is in the DOM at ≥ 1×1 px ([PlayCanvas](https://developer.playcanvas.com/tutorials/video-textures)).
Animated images are the wrong container at this size: WebKit decoded all frames of a
375-frame animation at once and reached ≈ 400 MB ([WebKit 146205](https://bugs.webkit.org/show_bug.cgi?id=146205)),
Discord saw animated WebP "play progressively slower over time, especially at higher
resolutions" ([Discord](https://discord.com/blog/modern-image-formats-at-discord-supporting-webp-and-avif)).
Rules derived from this: budget one decoding loop per screen (two during a crossfade), pause
with IntersectionObserver and `visibilitychange`, and on screens you leave set `src = ''`
and `load()` rather than merely pausing. Memory per decoded frame is arithmetic, not a
measurement: a 1024² frame is ≈ 1.5 MiB in NV12 plus a 4 MiB RGBA composited surface, so a
single 1536² loop costs on the order of 20–40 MiB with the decoder queue *(estimate)*. The
Vite side needs nothing special: `.mp4/.webm/.mov` import as hashed, immutable-cacheable
URLs ([Vite assets](https://vite.dev/guide/assets)), the next screen's loop is warmed with a
low-priority `fetch`, and three in-house hooks (`useAmbientMotion`, `useVisiblePlayback`,
`useSettleClip`) replace any player library. Size targets are estimates, since no published
benchmark covers all formats at the same resolution and duration: a 1024², 6 s, 24 fps
painted loop lands around 0.4–1.0 MB in two-pass VP9 scaled from Google's 720p target of
1024 kbps, ≈ 30–40 % less in AV1, 1.5–2× more in H.264; Mux's 8–15 MB for a 10 s 1080p
"web quality" MP4 shows what careless encoding costs
([Google VP9 VOD](https://developers.google.com/media/vp9/settings/vod),
[Mux](https://www.mux.com/articles/add-background-video-website-hls-performance)).

### Accessibility: one global switch, default from the OS

An autoplaying ambient loop longer than five seconds next to other content triggers **WCAG
2.2 SC 2.2.2 (Level A)**: there must be a mechanism to pause, stop or hide it, a single
control for all moving elements is recommended, and content triggered by scroll-into-view
also counts as starting automatically ([W3C Understanding 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html)).
Interaction-driven parallax falls under **SC 2.3.3 (AAA)**, whose text names parallax
explicitly and warns that vestibular reactions "can be quite severe"
([W3C Understanding 2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)).
`prefers-reduced-motion` has been Baseline since January 2020 ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion)),
`matchMedia` with a `change` listener handles JS-driven motion, and a common mistake is
removing CSS transitions while leaving autoplay video running ([web.dev](https://web.dev/articles/prefers-reduced-motion),
[checklist](https://specification.website/spec/accessibility/reduced-motion/)). The game
setting is `ambientMotion: 'auto' | 'on' | 'off'` with `auto` derived from the media query,
persisted in `localStorage`, mirrored as a class on `<html>` so CSS parallax, PixiJS
effects and video elements all follow one switch; under `reduce` the still is shown, the
"settle" clip is skipped straight to its end state, and parallax amplitude is zero. This is
the same single-control model the audio bible adopted for autoplay after first interaction.

### Provenance: the clip is a derivative of a hashed still

Record each clip as a derivative of a hashed source still, with generator, model, version,
prompts, seed, duration, fps, resolution, loop method and encoder settings, in a sidecar keyed
by content hash. That mirrors C2PA's `inputTo` ingredient model, where prompts, reference
images and seeds are provenance and a generated video carries a `c2pa.created` action with
`digitalSourceType = trainedAlgorithmicMedia` ([C2PA guidance 2.2](https://c2pa.org/specifications/specifications/2.2/guidance/Guidance.html)),
and the per-video JSON sidecar convention of 2026 research datasets (generator name and
version, prompts as fed, seed, environment, [arXiv 2602.04939](https://arxiv.org/pdf/2602.04939)).
Embedded metadata is optional because re-encoding strips it; the sidecar is the record of
truth, and the raw generator download should be kept with its hash in cold storage. Note
that Veo output carries C2PA credentials and may carry invisible marks; the record should
say so per clip. The B1NARY devlog shows what the desktop VN community accepts: 3–12
pre-rendered variations per location at 100–150 MB per background set
([B1NARY devlog](https://therinwhitten.itch.io/b1nary/devlog/868671/entwickler-highlights-hintergrnde-und-andere-updates-januar-2025)),
an order of magnitude beyond a web budget, which is why variation on the web should come
from shader tint and particles over one base loop rather than from more video.

## Recommended pipelines and what the record holds

All four pipelines reuse `process/generation-record.md`: the source still appears in `refs`
with path and sha256 (its own `.gen.json` is the parent record), `post_processing` lists
every step so the file can be rebuilt from the raw output, and a new `motion` block holds
what is specific to moving assets. Proposed new entries for `defaults/asset-types.yaml`:
`location_ambience` (shader recipe, no pixels generated), `location_loop`,
`location_settle`, `location_layers` (parallax planes) and `depth_map`. File naming follows
`<scene>__<stillhash8>__<kind>-<variant>.<ext>` so a regenerated still orphans its clips
visibly and a script can list them.

**Pipeline A: runtime ambience (default for every location).** Author a mask set with SAM 3
(or by hand) for `water`, `smoke`, `foliage`, `flame`; optionally a flow map in Flowmap
Painter for directional water or smoke; pick a master period T (start at 6 s) and a recipe
from a small library: `DisplacementFilter` with a tiling simplex sprite scrolled at
`2π·t/T` for shimmer and heat, flow-map UV offset phased with a triangle wave for streams,
an additive glow sprite whose alpha follows a sum of two or three sines with integer
multiples of 1/T for candle and lamp flicker, `GodrayFilter` for light shafts, a
`ParticleContainer` for embers, snow, dust, all mounted in PixiJS 8 under the existing
React tree, with the untouched PNG as the base texture and the plain `<img>` as the
reduced-motion render. The record (`asset_type: location_ambience`) holds `tool: pixi-recipe`,
`params.recipe` (name and version of the shader recipe), `params.period_s`, the mask and
flow-map files with hashes in `refs`, and `notes` on amplitudes chosen in playtest. Nothing
to pay, nothing to license beyond MIT.

**Pipeline B: hero loop or settle clip from image-to-video.** Generate at 720p, 5 s (H3,
Kling, Wan) or 8 s (Veo), no audio, first frame = source still, last frame = source still (or
the end-state still for a settle), prompt built from the bible's style block plus
"static camera, locked shot, only <element> moves, visible brush texture preserved, no
photorealism", negative prompt "photorealistic, 3D render, blur, morphing, camera movement"
where the API accepts one, `promptExpansionMode: disabled` and an explicit `seed` where the
API accepts them. Post-process in ffmpeg: drop the duplicated last frame; for loops, crossfade
the tail into the head over 0.5–1 s into a lossless `ffv1` intermediate (ping-pong only for
breathing or sway, never for flow); colour-match the whole clip to the source PNG; two-pass
VP9 (`-b:v 0 -crf 32 -quality good -row-mt 1 -g` above the frame count, BT.709/tv tags,
`-an`), H.264 High (`-crf 20 -preset slow`, same tags), optional SVT-AV1 at 10-bit; extract
the poster from frame 0 and the last frame from the encoded stream with the inverse colour
tags. The assembled commands in the notes are untested and flagged as such; the first run
of the bake-off is where they get verified. Record (`location_loop` / `location_settle`):
`tool` (`runway-api`, `fal`, `minimax-api`), `endpoint`, `model` (exact model string),
`params` with `prompt`, `negative_prompt`, `seed` (or null plus the output sha256 as the
record), `duration_s`, `fps`, `resolution`, `generate_audio: false`, `first_frame` and
`last_frame` as hashes, `usage` in credits or USD, `motion.loop` (`xfade` | `pingpong` |
`native` | `none`, overlap seconds), `motion.encode` (ffmpeg version and the three command
lines, `color: bt709/tv`), `outputs` (path, sha256, bytes, codec for each of webm/mp4/av1,
poster, last frame), `motion.reduced_motion_fallback: poster`, and `license` (terms URL and
date, plan or wallet at generation time, commercial OK, whether the vendor embeds C2PA or
other marks). Keep the raw download under `assets/motion/raw/` or in cold storage with its
hash.

**Pipeline C: parallax layers.** Generate the plate and the elements separately through
`generate.py` (plate prompt forbids the foreground subjects; element prompts use the bible's
transparent-background variant and "isolated, no scenery"), matte with SAM 3 or the
Transformers.js background-removal path, export 3–5 WebP layers at the scene's canvas size
with 1–2 px feathered edges and a per-layer fog tint, and render them in a CSS `perspective`
container with `translate3d` and a slight scale per depth factor (start from Godot's
0.1–0.7 ladder) driven by one pointer or gyro offset, amplitude zero under `reduce`. For a
hero scene, add Pipeline C′: one 16-bit depth map from DA3-Mono-Large (offline) or DA V2
Small (in the browser or build step), blurred, in the PixiJS `DisplacementFilter` fake-3D
pass. Record (`location_layers`): one record per layer pointing to the plate's record,
`motion.depth_factor`, `motion.max_offset_px` as playtested, and for C′ a `depth_map` record
with `model`, checkpoint licence (must be Apache-2.0), input size and bit depth.

**Pipeline D: rigged motion (deferred).** Only when A cannot express the motion: Rive Free
for prototyping, Cadet for release, `@rive-app/canvas-lite`, raster mesh + bones, Loop or
Ping-Pong timeline, state machine for interactive states; record the `.riv` hash, the editor
version and the plan at export time (the splash screen depends on it).

## A bake-off under USD 10

Purpose: pick the hosted model per bible, verify the ffmpeg recipes, and measure how much
of the painting survives. Inputs: four canon stills, two gouache (drd-game, e.g. a tavern
interior with a candle and a forest edge with water) and two oil (northward, e.g. a harbour
with rigging and a fog bank), each at the bible's native size, downscaled to 1280 wide for
the generators. Every clip uses the same still as first and last frame, 5 s, 720p, no audio,
the same prompt skeleton with the medium named and realism forbidden, and a fixed seed where
available.

| Model (access) | Clips | ≈ cost | What it tests |
|---|---|---|---|
| MiniMax H3 768p (official API, fl2v) | 4 | 1.60 | the stylised-2D favourite *(secondary)* |
| MiniMax H3-Lite 768p | 4 | 0.80 | whether the cheap tier is good enough for ambience |
| Kling 3.0 standard, no audio (Runway API) or Kling 2.6 Pro, no audio (fal) | 4 | 1.80 / 1.40 | the control-and-realism favourite for the oil bible |
| Wan 3.0 720p (fal) | 4 | 2.00 | the fallback; prompt pattern about brushwork comes from its own examples |
| Core set | 16 | **≈ 6.20** | |
| Luma Ray 3.2 720p with `loop: true` (fal), optional | 4 | 1.20 | the only native loop; also whether its "interpretive drift" shows on paintings; inputs get Luma's training licence, so use stills you are willing to upload |
| Veo 3.1 Fast, no audio, 8 s (fal), optional, two stills only | 2 | 1.60 | determinism with `seed`, C2PA-marked output |
| Everything | 22 | **≈ 9.00** | |

Local Wan 2.2 FLF2V and LTX-2.5 FLF2V (same still both ends, guide strength ≈ 0.3) join at
GPU-time cost if a 24 GB card is at hand; on 12 GB only Wan 2.2 14B in GGUF with the 4-step
LoRA is a well-trodden path. Runway sells API credits in blocks whose minimum purchase is not
in the notes, so the fal column may be the cheaper way to start even where Runway is listed.
Scoring sheet per clip, in the spirit of `process/calibration.md`: fidelity of frame 0 to
the still (it should be a near copy; a pixel diff makes this objective), palette drift of
the final frame versus the still (mean colour difference before colour matching), brushstroke
"melting" and added photoreal detail (two human scores 1–5), camera drift despite a locked
prompt (yes/no), motion restraint (did only the named element move), seam quality after the
xfade pass (frame difference across the loop point versus a typical frame step, as in the
Veo case study), and encoded size at the target quality. The winner per bible becomes the
`primary` row in the summary table; a second round on 8–10 stills then calibrates the prompt
skeleton exactly as the image canon was calibrated.

## Open questions for the author

1. **Hosted or local GPU?** Everything above assumes hosted generation (no subscription,
   pay per clip on fal, MiniMax or Runway credits). Local only makes sense with a known
   24 GB card and growing volumes; which GPU is in the machines, and is a weekend of ComfyUI
   setup worth USD 20–60 of clips?
2. **Which subscriptions, if any?** None is required for the primary path. Rive Cadet
   (USD 108/seat/year) only if rigging is adopted; Spine Professional (USD 449 one-time) only
   if an animator joins; Immersity or After Effects not at all. Luma requires an active paid
   term for commercial use of its clips; is that acceptable for a model that is only a
   fallback?
3. **EU licensing stance.** Confirm that locally run MiniMax H3 and HunyuanVideo 1.5 are off
   the table (community licences exclude the EU) and that hosted H3 through MiniMax's API or
   Comfy Cloud is the accepted way to use that model. Confirm LTX-2.5's under-USD-10M clause
   and Wan 2.2's Apache-2.0 as the only local options.
4. **Training licences on the games' art.** Luma takes a perpetual training licence on
   uploaded inputs; Runway's ToS retains a training licence except on Enterprise; Kling's
   paid terms promise no training. Which terms govern Kling output bought through Runway's
   API is unresolved in the notes. Decide whether proprietary stills may go to vendors with
   training clauses at all, which may push the primary to Kling direct or fal.
5. **Are the games sold, and to whom?** LTX (USD 10M), Rive Enterprise (USD 10M), Live2D
   (¥10M), Spine Enterprise (USD 500k) thresholds are far away either way, but the answer
   decides whether Runway's free-plan output (watermarked, described by one analysis as
   non-commercial *(secondary)*) ever touches the pipeline.
6. **How much video per game?** The budget of one decoding loop per screen means ambience
   via shaders everywhere and video on a handful of hero screens. Which screens are those in
   each game (title, chapter cards, a few set pieces)?
7. **Does the UI already draw on a canvas?** PixiJS 8 adds ≈ 255 KB gzipped plus ≈ 43 KB of
   filters. If the Vite + React clients are DOM-only today, decide whether that payload is
   accepted for ambience, or whether CSS-only parallax and video loops are enough for a
   first release.
8. **Watermarks and credentials.** Veo output carries C2PA Content Credentials; other
   vendors' embedded marks are undocumented in the notes. Is invisible marking acceptable in
   shipped assets, and should the record flag it per clip?
9. **Safari and alpha.** Transparent video overlays are not recommended until a shipped
   Safari contains the VP9-alpha fix; if a transparent overlay is ever needed, accept the
   HEVC `.mov` + VP9 WebM pair or the stacked-alpha WebGL component.
10. **Test devices.** No measured mobile FPS, memory or battery numbers exist for any of
    these approaches; name the two or three phones the games must run on so the bake-off
    and the first ambience recipes are measured there.
11. **Framework changes.** Add the five asset types and the `motion` record block to the
    framework now, or keep them in drd-game's bible until a second game needs them?

## Bake-off round 1 results (2026-12-07)

Run with `tools/video_bakeoff.py` (fal.ai queue API, one key for every model; manifest and
clips in `scratch/video-bakeoff/`, not committed). Four stills at 1280 px wide: the canon oak
and a tavern interior generated for the test (gouache), the canon brig and the canon night
deck (oil). Same still as first and last frame, 5 s, no audio, seed 12 where the endpoint
takes one, one prompt skeleton per bible (motion sentence, medium named, camera locked,
"final frame matches the first"). Veo 3.1 Fast was dropped before the run: its fal endpoint
takes no end frame. Twenty clips, estimated **USD 7.08** in total; nothing failed.

### Per-model means over the four stills

SSIM is against the still scaled to the clip size (frame 0 and the worst frame); step is the
median mean-luma change between consecutive frames (motion amount); seam is the mean-luma
difference between the last and the first frame of the raw clip; drift is the mean-luma
difference of the last frame against the still (negative = darker). MiniMax 480P and Luma
score lower partly because they are compared upscaled.

| Model (fal) | Delivered | SSIM frame 0 | SSIM min | step | seam | luma drift | mean size | cost 4 clips |
|---|---|---|---|---|---|---|---|---|
| MiniMax H3 768P | 1152×768 @ 24 fps, 5.2 s | 0.873 | 0.859 | 0.142 | 1.63 | -3.07 | 1.4 MB | 1.20 |
| Kling 3.0 standard | 1172×784 @ 24 fps, 5.0 s | 0.952 | 0.949 | 0.076 | 0.95 | -2.50 | 1.6 MB | 1.68 |
| Wan 3.0 720p | 1174×784 @ 30 fps, 5.0 s | 0.937 | 0.849 | 0.385 | 3.58 | -0.27 | 5.7 MB | 2.00 |
| Luma Ray 3.2 loop | 960×720 @ 24 fps, 8.8 s | 0.660 | 0.657 | 0.597 | 5.35 | -3.61 | 2.5 MB | 1.20 |
| MiniMax H3 480P | 736×480 @ 24 fps, 5.2 s | 0.748 | 0.743 | 0.152 | 1.93 | -2.99 | 0.8 MB | 1.00 |

### What the crops show (frame at 2.5 s against the still, 1152 px wide)

- **Kling 3.0 standard** keeps the painting: brushstrokes, thatch, rigging lines and the
  men's faces stay crisp and in place; the candle smoke and hearth move, ribbons barely.
  Highest fidelity on every still (SSIM 0.93–0.97), least motion (step 0.04–0.11), seam under
  1.2. The risk is that it moves *too little* on a prompt this restrained; the next round
  should test one stronger motion sentence.
- **Wan 3.0** is as sharp as Kling but changes the picture: contrast and the warm lights go
  up (luma drift +1.7 on two stills, the cottage windows glow), the sea gets photoreal
  whitecaps, ribbons and smoke are repositioned, and on the deck it adds a wave event
  (SSIM min 0.75, step 0.82). Largest files (5–7 MB at 30 fps) and the most expensive core
  model. Useful when a scene *should* visibly move; not the default.
- **MiniMax H3 768P** softens everything: fine rigging, thatch texture and the lantern-lit
  face lose detail as if repainted through a blur, and the composition occasionally shifts
  (ribbons, mug). Motion is pleasant and restrained, but the loss of the painter's edge rules
  it out for hero stills in both bibles. 480P is the same look at lower cost; fine for
  motion drafts, not for shipping.
- **Luma Ray 3.2 `loop`** reframed and relit every still (SSIM 0.56–0.76, zoomed in, more
  contrast, candle enlarged) and delivered 8.75 s at 960×720 instead of 5 s. The native loop
  is real but the painting is not preserved. Out.

### Decision for the summary table (round 1; superseded by round 2, part 2)

**Primary for both bibles: Kling 3.0 standard, no audio, first = last frame, through fal**
(≈ USD 0.42 per 5 s at ~1172×784). Wan 3.0 is the fallback for scenes that need stronger
motion, with a colour-match pass against the still in post. MiniMax H3 drops to draft duty.
The analysis's earlier guess (H3 for gouache) did not survive the test. One round on four
stills with one prompt is thin evidence: round 2 should take 8–10 stills, vary the motion
sentence (restrained vs. stronger), try Kling 2.6 Pro and Kling with `cfg_scale` 0.3/0.7,
and judge the looped versions on the contact sheet in a browser.

### Per-clip metrics

| Still | Model | SSIM f0 | SSIM last | SSIM min | step | seam | drift Y | kB |
|---|---|---|---|---|---|---|---|---|
| drd-oak | MiniMax H3 768P | 0.817 | 0.817 | 0.809 | 0.149 | 2.03 | -3.23 | 1822 |
| drd-oak | Kling 3.0 standard | 0.934 | 0.937 | 0.933 | 0.094 | 1.14 | -2.83 | 2309 |
| drd-oak | Wan 3.0 720p | 0.913 | 0.911 | 0.855 | 0.252 | 5.21 | +1.68 | 6911 |
| drd-oak | Luma Ray 3.2 loop | 0.559 | 0.573 | 0.557 | 0.704 | 5.51 | -3.03 | 3199 |
| drd-oak | MiniMax H3 480P | 0.643 | 0.641 | 0.633 | 0.197 | 2.40 | -3.24 | 1016 |
| drd-tavern | MiniMax H3 768P | 0.878 | 0.877 | 0.876 | 0.090 | 1.47 | -3.45 | 1282 |
| drd-tavern | Kling 3.0 standard | 0.951 | 0.953 | 0.950 | 0.064 | 0.85 | -2.72 | 1427 |
| drd-tavern | Wan 3.0 720p | 0.938 | 0.936 | 0.923 | 0.179 | 2.16 | -2.36 | 4894 |
| drd-tavern | Luma Ray 3.2 loop | 0.641 | 0.661 | 0.641 | 0.452 | 5.28 | -4.22 | 2116 |
| drd-tavern | MiniMax H3 480P | 0.769 | 0.768 | 0.765 | 0.132 | 1.78 | -3.35 | 723 |
| nw-brig | MiniMax H3 768P | 0.875 | 0.874 | 0.871 | 0.145 | 1.85 | -2.57 | 1544 |
| nw-brig | Kling 3.0 standard | 0.954 | 0.955 | 0.945 | 0.112 | 1.16 | -2.10 | 2006 |
| nw-brig | Wan 3.0 720p | 0.937 | 0.935 | 0.868 | 0.293 | 5.43 | +1.73 | 5947 |
| nw-brig | Luma Ray 3.2 loop | 0.680 | 0.691 | 0.672 | 0.540 | 5.18 | -3.66 | 2820 |
| nw-brig | MiniMax H3 480P | 0.739 | 0.738 | 0.735 | 0.183 | 2.23 | -2.45 | 830 |
| nw-deck | MiniMax H3 768P | 0.924 | 0.925 | 0.881 | 0.184 | 1.18 | -3.02 | 1270 |
| nw-deck | Kling 3.0 standard | 0.969 | 0.969 | 0.968 | 0.035 | 0.64 | -2.37 | 968 |
| nw-deck | Wan 3.0 720p | 0.962 | 0.960 | 0.750 | 0.816 | 1.50 | -2.14 | 5731 |
| nw-deck | Luma Ray 3.2 loop | 0.760 | 0.776 | 0.759 | 0.692 | 5.43 | -3.52 | 2055 |
| nw-deck | MiniMax H3 480P | 0.840 | 0.839 | 0.838 | 0.097 | 1.30 | -2.91 | 578 |

### Notes for the record format

The clips carry `<clip>.mp4.gen.json` with `tool: fal-queue`, `endpoint`, `params`, `prompt`,
`negative_prompt`, `refs` (still path, hash, role `first_and_last_frame`), output hash,
`price_estimate_usd`, `request_id` and the raw response. fal's terms (read 2026-12-07): fal
itself grants no rights in output content, so the model owner's terms govern; its API
Services terms promise not to train on client content except for endpoints marked
"Pending Enterprise Ready". Kling's own paid terms give the user the IP and promise no
training, so Kling-via-fal looks clean, but the chain of terms is still unverified.

## Bake-off round 2, part 1 (2026-12-07): Kling 3.0 on ten stills, two prompt strengths

Folder `scratch/video-bakeoff-r2/`. Ten stills: the four from round 1 plus a forest stream
and a torch-lit dungeon corridor (gouache, generated for the test), a fog-bound harbour and
a ship's cabin (oil, generated), and the two canon portraits (1024²). Two prompt variants
per still: *restrained* (round-1 skeleton) and *strong* (bigger motion sentence, skeleton
asks for "clearly visible, natural" motion that still settles on the first frame). Planned
runs: Kling 3.0 standard restrained and strong on all ten, Kling 2.6 Pro restrained on all
ten, Wan 3.0 strong on the four old stills, Kling `cfg_scale` 0.3 and 0.7 on two stills; 38
clips, ≈ USD 15.6. **The fal balance ran out after 18 clips** (USD 7.56; with round 1
USD 14.64 in total); Kling 2.6, Wan strong and the cfg runs were completed in part 2 below
after a top-up, together with two runs added to the manifest: Kling with the first frame
only (`end_image_url` removed) and Kling at 10 s, both to test whether the identical end
frame is what suppresses motion.

### Findings from the 18 clips

- **Kling 3.0 is near-deterministic and ignores prompt strength when the end frame equals
  the first frame.** The four re-runs of round-1 stills reproduce round 1 to three decimals
  (oak SSIM min 0.9327 both times, step 0.106 vs 0.094) although the files differ. On oak,
  tavern, stream and dungeon the *strong* prompt gives the same SSIM min and step as the
  restrained one: the candle does not dance, the branches do not sway. Only where the
  motion is inherent to the scene does the strong prompt add anything: deck (SSIM min
  0.968 → 0.929, step 0.04 → 0.28, the men lean and the sea rolls), harbour (fog already
  moves under both prompts, step ≈ 0.5), portraits (head turn, SSIM min 0.95 → 0.90). The
  working hypothesis is that first = last frame makes Kling interpolate towards stillness;
  the first-frame-only and 10 s runs test it.
- **Portraits work and keep the paint.** Both canon portraits blink once (caught mid-blink
  at 2.5 s), breathe, shift the gaze; brushwork on skin, beard, scarf and scale armour is
  intact at 1024². Fidelity SSIM 0.95, seam under 1.0. The strong variant turns the head a
  little without warping the face. Good enough for a dialogue panel "living portrait".
- **Fidelity holds across all ten stills**: SSIM frame 0 0.93–0.97, luma drift −2 to −3
  everywhere (a constant slight darkening, i.e. the still-to-video join still needs the
  poster taken from the encoded frame, see section 4), seam 0.6–2.0, files 1.0–3.0 MB
  (H.264 as delivered, 1172×784 or 1024², 24 fps).
- **Harbour fog** is the one scene where the restrained prompt already moves a lot (SSIM min
  0.87) and the seam ratio drops to 3.6: large soft-edged motion is what the xfade loop
  hides best.

### Per-clip metrics (round 2, part 1)

| Still | Run | SSIM f0 | SSIM min | step | seam | drift Y | kB |
|---|---|---|---|---|---|---|---|
| drd-oak | kling3 | 0.934 | 0.933 | 0.106 | 1.15 | -2.83 | 2433 |
| drd-tavern | kling3 | 0.951 | 0.950 | 0.065 | 0.81 | -2.56 | 1449 |
| nw-brig | kling3 | 0.954 | 0.948 | 0.105 | 1.13 | -2.06 | 1947 |
| nw-deck | kling3 | 0.969 | 0.968 | 0.037 | 0.62 | -2.32 | 976 |
| drd-stream | kling3 | 0.930 | 0.929 | 0.131 | 1.36 | -3.04 | 2679 |
| drd-dungeon | kling3 | 0.953 | 0.949 | 0.090 | 1.01 | -2.86 | 1688 |
| drd-portrait | kling3 | 0.953 | 0.950 | 0.073 | 0.99 | -2.92 | 1565 |
| nw-harbour | kling3 | 0.955 | 0.872 | 0.540 | 1.96 | -2.25 | 2986 |
| nw-cabin | kling3 | 0.950 | 0.949 | 0.066 | 0.76 | -2.40 | 1461 |
| nw-portrait | kling3 | 0.949 | 0.946 | 0.071 | 0.98 | -2.72 | 1395 |
| drd-oak | kling3-strong | 0.934 | 0.933 | 0.093 | 1.10 | -2.81 | 2288 |
| drd-tavern | kling3-strong | 0.951 | 0.950 | 0.060 | 0.83 | -2.67 | 1377 |
| nw-brig | kling3-strong | 0.954 | 0.941 | 0.163 | 1.23 | -2.16 | 2012 |
| nw-deck | kling3-strong | 0.969 | 0.929 | 0.278 | 0.95 | -2.86 | 2114 |
| drd-stream | kling3-strong | 0.930 | 0.929 | 0.109 | 1.23 | -2.82 | 2504 |
| drd-dungeon | kling3-strong | 0.953 | 0.946 | 0.103 | 1.09 | -3.11 | 1797 |
| drd-portrait | kling3-strong | 0.953 | 0.901 | 0.122 | 0.97 | -2.86 | 1998 |
| nw-harbour | kling3-strong | 0.956 | 0.901 | 0.471 | 1.12 | -2.32 | 2795 |

## Bake-off round 2, part 2 (2026-12-07): end frame off, 10 s, cfg, Kling 2.6 Pro, Wan strong

After the top-up fal no longer knew the 20 original request ids (404), so `run` resubmitted
them together with the six added tests: 26 clips, USD 11.38. Round 2 in total: 44 clips,
USD 18.94; both rounds 64 clips, USD 26.02. Review material: `review/*.grid.png` (five frames
per run), `review/crop-*.png` (regions: tavern candle and fire, stream water, deck water,
dungeon, harbour, portrait face), `review/detail-*.png` (still vs Kling 3.0 vs Kling 2.6 at
native pixels), `index.html` (all clips looping with metrics). Manifests, metrics, every
generation record and JPEG copies of the review images for both rounds are committed under
`docs/bakeoff/2026-12-07-image-to-video/` (see its README); the clips themselves stay out of git.

### Findings from the 26 clips

1. **The identical end frame is what suppresses motion; confirmed.** With `end_image_url`
   removed (`kling3-open`) the same prompt and seed give step 0.12 / 0.95 / 1.00 / 0.22 on
   tavern / deck / stream / dungeon against 0.065 / 0.037 / 0.131 / 0.090 with the end
   frame. The candle flame stretches and throws a smoke wisp, the dungeon torches lick and
   smoke, the stream really flows and the foam pattern changes every frame, all in the
   gouache. The price: the last frame no longer matches the still (SSIM last 0.84–0.95),
   the seam is 1.5–7.0 (the clip must go through the xfade loop or be used as a settle in
   reverse), and on the open sea composition Kling invents an event: an ice floe drifts
   into the foreground at 2.5 s and stays (deck SSIM last 0.84). Indoors with one light
   source the open-ended clips are the best ambient footage of the whole bake-off; outdoors
   they need a human look and the odd re-roll.
2. **`cfg_scale` does nothing while the end frame is set.** 0.3 / 0.5 / 0.7 give step
   0.061 / 0.065 / 0.059 on the tavern and 0.039 / 0.037 / 0.034 on the deck, SSIM identical
   to three decimals. Leave the default.
3. **10 s does not unlock motion either.** Step 0.041 / 0.033: the model holds the still
   twice as long for twice the money (USD 0.84 per clip). A 10 s request is only worth it
   as a longer loop of a scene that already moves at 5 s.
4. **Kling 2.6 Pro is at least as faithful as 3.0 and moves more under the same
   constraint.** Means over the ten stills: SSIM frame 0 0.959 vs 0.950, luma drift −1.7 vs
   −2.6 (the closest palette of any model tested), step 0.169 vs 0.128. It delivers
   1760×1176 and 1440² from the 1280 px / 1024² inputs; the native-pixel crops (jug, face,
   fog) show the same brushwork as 3.0, no smearing from the upscale. Visible swell on the
   deck (step 0.26), a flowing stream (0.42), torch flicker in the dungeon, and the
   portraits turn the head (SSIM min 0.81 / 0.84) without warping the face. Cheaper as
   well: USD 0.07/s against 0.084/s. Caveats: 5.1 s and 122 frames (not a whole number of
   seconds, the loop cut handles it), files 2.5–6.5 MB as delivered, and the portrait
   motion is a touch much for a dialogue panel.
5. **Wan 3.0 with the strong prompt overshoots.** A breaking wave on the deck (SSIM min 0.68,
   step 1.9, luma +6.7), sparks and embers in the tavern fire, a contrast lift on the brig;
   only the tavern clip is usable (step 0.16). Together with the round-1 contrast shift this
   removes Wan 3.0 from the fallback slot.
6. **Round-2 re-runs of Kling 3.0 strong** on cabin and portrait behaved like part 1: cabin
   stays still (step 0.078), the Northward portrait turns the head slightly (step 0.061,
   SSIM min 0.947).

### Decision for the summary table (supersedes round 1)

- **Location loops: Kling 2.6 Pro via fal, same still as first and last frame**, restrained
  prompt, default cfg. Equal or better fidelity than 3.0, more inherent motion, less
  darkening, cheaper.
- **Portraits and scenes that must barely move: Kling 3.0 standard** with the end frame
  (blink, breath, gaze; nothing else).
- **Scenes that need visibly stronger motion (fire, torches, running water, indoors):
  Kling 3.0 standard without the end frame**, then the xfade loop from section 4 or a
  reversed settle; review every clip, outdoors expect re-rolls.
- **Dropped:** Wan 3.0 (over-animates, shifts contrast), Luma Ray 3.2 loop (reframes, round
  1), MiniMax H3 (softens, round 1), `cfg_scale` and 10 s as motion controls.

### Per-clip metrics (round 2, part 2)

| Still | Run | SSIM f0 | SSIM last | SSIM min | step | seam | drift Y | px | kB |
|---|---|---|---|---|---|---|---|---|---|
| nw-cabin | kling3-strong | 0.950 | 0.950 | 0.947 | 0.078 | 0.81 | -2.55 | 1172×784 | 1541 |
| nw-portrait | kling3-strong | 0.949 | 0.950 | 0.947 | 0.061 | 0.97 | -2.72 | 960×960 | 1359 |
| drd-dungeon | kling26 | 0.960 | 0.959 | 0.952 | 0.097 | 0.84 | -1.52 | 1760×1176 | 2804 |
| drd-oak | kling26 | 0.954 | 0.953 | 0.951 | 0.061 | 1.02 | -2.19 | 1760×1176 | 3433 |
| drd-portrait | kling26 | 0.956 | 0.955 | 0.811 | 0.209 | 0.89 | -1.89 | 1440×1440 | 4926 |
| drd-stream | kling26 | 0.948 | 0.947 | 0.918 | 0.418 | 1.93 | -2.10 | 1760×1176 | 6357 |
| drd-tavern | kling26 | 0.957 | 0.957 | 0.955 | 0.060 | 0.77 | -1.44 | 1760×1176 | 2558 |
| nw-brig | kling26 | 0.964 | 0.962 | 0.952 | 0.077 | 0.94 | -2.19 | 1760×1176 | 2937 |
| nw-cabin | kling26 | 0.959 | 0.959 | 0.955 | 0.053 | 0.81 | -1.11 | 1760×1176 | 2448 |
| nw-deck | kling26 | 0.973 | 0.971 | 0.938 | 0.259 | 0.93 | -1.64 | 1760×1176 | 3931 |
| nw-harbour | kling26 | 0.966 | 0.964 | 0.943 | 0.144 | 1.05 | -1.68 | 1760×1176 | 3714 |
| nw-portrait | kling26 | 0.956 | 0.953 | 0.840 | 0.315 | 1.01 | -1.37 | 1440×1440 | 5175 |
| drd-oak | wan3-strong | 0.913 | 0.911 | 0.837 | 0.436 | 4.07 | 0.10 | 1174×784 | 6942 |
| drd-tavern | wan3-strong | 0.938 | 0.936 | 0.924 | 0.158 | 2.10 | -2.39 | 1174×784 | 4749 |
| nw-brig | wan3-strong | 0.937 | 0.935 | 0.767 | 0.609 | 5.00 | 2.43 | 1174×784 | 6352 |
| nw-deck | wan3-strong | 0.961 | 0.961 | 0.680 | 1.895 | 9.33 | 6.67 | 1174×784 | 7168 |
| drd-tavern | kling3-cfg03 | 0.951 | 0.953 | 0.950 | 0.061 | 0.83 | -2.62 | 1172×784 | 1404 |
| nw-deck | kling3-cfg03 | 0.969 | 0.969 | 0.968 | 0.039 | 0.73 | -2.55 | 1172×784 | 1007 |
| drd-tavern | kling3-cfg07 | 0.951 | 0.953 | 0.950 | 0.059 | 0.79 | -2.55 | 1172×784 | 1354 |
| nw-deck | kling3-cfg07 | 0.969 | 0.969 | 0.968 | 0.034 | 0.64 | -2.39 | 1172×784 | 946 |
| drd-dungeon | kling3-open | 0.957 | 0.943 | 0.942 | 0.220 | 1.76 | -3.41 | 1172×784 | 1113 |
| drd-stream | kling3-open | 0.932 | 0.863 | 0.861 | 1.000 | 4.10 | -3.60 | 1172×784 | 2452 |
| drd-tavern | kling3-open | 0.955 | 0.947 | 0.941 | 0.120 | 1.54 | -3.81 | 1172×784 | 972 |
| nw-deck | kling3-open | 0.968 | 0.842 | 0.836 | 0.949 | 7.03 | -1.09 | 1172×784 | 1654 |
| drd-tavern | kling3-10s | 0.951 | 0.953 | 0.950 | 0.041 | 0.83 | -2.60 | 1172×784 | 2099 |
| nw-deck | kling3-10s | 0.969 | 0.969 | 0.967 | 0.033 | 0.71 | -2.46 | 1172×784 | 1642 |

## Decisions (2026-12-07)

The author answered the open questions above as follows; later sections and the bake-off
follow these.

1. **Hosted first, local Wan 2.2 only in the bake-off.** The workstation has an RTX 4080
   (16 GB), enough for Wan 2.2 14B FLF2V in GGUF but tight for LTX-2.5; it joins the bake-off
   as a comparison, the primary path stays pay-per-clip (fal, MiniMax, Runway credits).
2. **Training clauses are acceptable.** Luma and Runway stay in play; Luma remains a
   fallback on quality grounds, not licence grounds. fal's own terms are still unread.
3. **Hobby for now, sale possible later.** Every shipped asset must already carry a
   commercially clean licence; no free-plan or watermarked outputs in the pipeline. Revenue
   thresholds (LTX, Spine, Rive) are not a concern.
4. **PixiJS 8 is accepted for ambience.** All three clients are DOM-only today; one canvas
   layer per location still, the rest of the UI stays DOM.
5. **Video on the title screen and selected locations only**; every other location gets
   shader ambience. Which locations are "selected" is decided per game in its bible.
6. **Target devices: desktop first, then one high-end Android tablet/phone.** iOS is not a
   target. Instead of per-device measurement the games get a quality setting (video / shaders
   on, off, quality level) so performance budgets can be relaxed; can be added later.
7. **Invisible watermarks and Content Credentials are fine**; the `motion` record flags
   them per clip and nothing is stripped.
8. **Framework changes now**: the five asset types and the `motion` record block go into
   the framework (next version), both game bibles adopt them. Done in framework 0.5.0
   (2026-12-07): `defaults/asset-types.yaml`, `process/generation-record.md` (*Motion*),
   topics V27 / U28 / P15, templates 03, 09, 10, `tokens.yaml → motion.living_stills`,
   acceptance checklist; adoption pending in all three games.

Still open: whether fal retains a training licence; Kling-via-Runway terms; everything
listed under gaps in the sections above.

## Sources

Image-to-video: [Runway API pricing](https://docs.dev.runwayml.com/guides/pricing/),
[Runway API reference](https://docs.dev.runwayml.com/api/), [Runway credits](https://help.runwayml.com/hc/en-us/articles/15124877443219-How-do-credits-work),
[Runway commercial use](https://help.runwayml.com/hc/en-us/articles/21668707517587-Can-I-use-the-content-I-made-in-Runway-for-commercial-purposes),
[Runway ToS](https://runwayml.com/terms-of-use), [Kling paid-service protocol](https://kling.ai/document-api/guides/protocols/paid-service.md),
[Kling loop guide](https://kling.ai/topics/spotify-canvas-maker), [Kling motion brush](https://kling.ai/quickstart/how-to-animate-image-parts),
[fal Kling 2.6 Pro](https://fal.ai/models/fal-ai/kling-video/v2.6/pro/image-to-video/llms.txt),
[fal Kling 3 turbo](https://fal.ai/models/fal-ai/kling-video/v3/turbo/standard/image-to-video),
[AIML Kling 4](https://aimlapi.com/models/kling-video-v4-image-to-video) *(secondary)*,
[MiniMax pricing](https://platform.minimax.io/docs/pricing), [ComfyUI H3](https://docs.comfy.org/tutorials/video/minimax/minimax-h3.md),
[ComfyUI H3 blog](https://blog.comfy.org/p/minimax-h3-day-0-support-in-comfyui),
[Luma API pricing](https://lumalabs.ai/api/pricing), [Luma agents pricing](https://docs.agents.lumalabs.ai/guides/pricing/),
[fal Luma Ray 3.2](https://fal.ai/models/luma/agent/ray/v3.2/image-to-video/llms.txt), [Luma ToS](https://lumalabs.ai/legal/tos) (2026-05-14),
[Vertex Veo 3.1](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate),
[AI Studio video](https://aistudio.google.com/docs/video), [AI Studio pricing](https://aistudio.google.com/docs/pricing),
[fal Veo 3.1 FLF](https://fal.ai/models/fal-ai/veo3.1/first-last-frame-to-video),
[OpenAI Sora 2](https://developers.openai.com/api/docs/models/sora-2), [fal Wan 3.0](https://fal.ai/models/alibaba/wan-3.0/image-to-video),
[fal Wan 3.0 examples](https://fal.ai/models/alibaba/wan-3.0/image-to-video/examples), [TNW on Wan 3](https://thenextweb.com/news/alibaba-wan3-video-model-after-share-sale),
[fal Seedance 2.5](https://fal.ai/models/bytedance/seedance-2.5/us/image-to-video/playground),
[LTX-2 GitHub](https://github.com/Lightricks/LTX-2), [LTX licence](https://ltx.io/model/license), [fal LTX-2.5 Fast](https://fal.ai/models/lightricks/ltx-2.5/image-to-video/fast),
[ComfyUI LTX-2.5](https://docs.comfy.org/tutorials/video/ltx/ltx-2-5), [ComfyUI Wan 2.2](https://docs.comfy.org/tutorials/video/wan/wan2_2),
[ComfyUI Wan 2.2 Fun InP](https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-inp.md),
[ComfyUI HunyuanVideo 1.5](https://docs.comfy.org/tutorials/video/hunyuan/hunyuan-video-1-5), [HunyuanVideo 1.5 card](https://huggingface.co/tencent/HunyuanVideo-1.5),
[Midjourney video docs](https://docs.midjourney.com/docs/video) *(search excerpt)*, [Adobe Firefly image-to-video](https://helpx.adobe.com/firefly/web/work-with-audio-and-video/work-with-video/generate-videos-using-images.html),
[Replicate Kling motion control](https://replicate.com/kwaivgi/kling-v2.6-motion-control),
[Contra loop case study](https://contra.com/p/YgLoLZMR-making-ai-nature-videos-loop-forever), [Magic Hour loops](https://magichour.ai/blog/how-to-make-seamless-ai-video-loops),
[CivArchive Wan 2.2 loops](https://civarchive.com/models/1869481/wan-22-perfect-loops), [RTX 4070 Wan 2.2 loop](https://yanchen184.github.io/ai-lecturer-bob/blog/rtx-4070-wan22-i2v-loop),
[Flow Oil LoRA](https://huggingface.co/latentcat/flow-oil-WAN14BT2V), [Every Painting Awakened](https://arxiv.org/abs/2503.23736v1),
[open-model leaderboard](https://theailiveshow.com/leaderboard/open-models/) *(secondary)*, [Krea video guide](https://www.krea.ai/docs/user-guide/features/video),
[tryinfer stylised roundup](https://tryinfer.com/best/ai-models-for-anime-video) *(secondary)*, [Atlas Cloud comparison](https://www.atlascloud.ai/blog/guides/kling-ai-vs-runway-vs-luma) *(secondary)*,
[NYU Shanghai H3 note](https://rits.shanghai.nyu.edu/ai/minimax-ships-h3-weights-with-the-us-and-eu-excluded/), [AlphaSignal Hunyuan](https://alphasignal.ai/model/tencent-s-hunyuanvideo-1-5-shrinks-open-video-ai-to-fit-14-gb-gpus),
[HackerNoon rights checklist](https://hackernoon.com/can-you-use-ai-generated-video-commercially-heres-the-checklist-tool-by-tool) *(secondary)*.
Cinemagraph, procedural, rigging: [Motionleap](https://apps.apple.com/us/app/motionleap-by-lightricks/id1381206010), [Plotaverse](https://www.plotaverse.com/),
[PhotoMirage retail](https://www.neweggbusiness.com/corel-photomirage/p/9B-32-092-210), [Procreate Dreams](https://apps.apple.com/us/app/procreate-dreams/id1595520602),
[Adobe plans](https://adobe.com/creativecloud/plans.html?a=1), [AE Puppet](https://helpx.adobe.com/after-effects/using/animating-puppet-tools.html),
[Cavalry](https://cavalry.studio/), [TechCrunch Canva/Cavalry](https://www.techcrunch.com/2026/02/23/canva-acquires-startups-working-on-animation-and-marketing/),
[TechCrunch Animate](https://techcrunch.com/2026/02/02/adobe-animate-is-shutting-down-as-company-focuses-on-ai/),
[Spine purchase](https://esotericsoftware.com/spine-purchase), [Spine physics](https://esotericsoftware.com/spine-physics-constraints), [spine-pixi](https://esotericsoftware.com/spine-pixi),
[Rive pricing](https://rive.app/docs/account-admin/pricing.md), [Rive runtimes](https://rive.app/runtimes), [Rive runtime sizes](https://rive.app/docs/runtimes/runtime-sizes.md),
[Rive meshes](https://rive.app/docs/editor/manipulating-shapes/meshes), [Rive timeline](https://rive.app/docs/editor/animate-mode/timeline),
[Live2D store](https://store.live2d.com/en/), [Live2D SDK licence](https://www.live2d.com/en/sdk/license/),
[pixi-filters](https://pixijs.io/filters/docs/), [PixiJS DisplacementFilter](https://pixijs.download/release/docs/filters.DisplacementFilter.html),
[PixiJS filters reference](https://github.com/pixijs/pixijs/blob/dev/skills/pixijs/references/filters.md),
[three.js Water.js](https://sources.debian.org/src/three.js/111%2Bdfsg1-3/examples/jsm/objects/Water.js), [Book of Shaders noise](https://thebookofshaders.com/11/),
[vfxdoc flow maps](https://vfxdoc.readthedocs.io/en/latest/articles/flowmaps/), [Flow Map Painter](https://digitalproduction.com/2021/04/02/flow-map-painter-tool/),
[Laigter](https://laigter.readthedocs.io/en/latest/Introduction/intro.html), [SpriteIlluminator](https://www.codeandweb.com/spriteilluminator),
[Godot 2D lights](https://docs.godotengine.org/en/stable/tutorials/2d/2d_lights_and_shadows.html), [Godot normal-map thread](https://forum.godotengine.org/t/problem-with-normal-maps-at-night/119111),
[SAM 3](https://ai.meta.com/blog/segment-anything-model-3/), [SAM licence summary](https://roboflow.com/model-licenses/segment-anything-3), [DeepBump](https://www.Github.com/HugoTini/DeepBump),
[Generative Image Dynamics](https://generative-dynamics.github.io), [DreamLoop](https://arxiv.org/abs/2601.02646), [Sketch2Cinemagraph](https://arxiv.org/abs/2412.00638),
[looping noise](https://www.cs.otago.ac.nz/graphics/Geoff/NoisePages/Loops.html), [SideFX loop noise](https://www.sidefx.com/forum/post/464121/), [procedural pattern caveats](https://gamedev.net/news/5376-shader-library-procedural-gpu-patterns/),
[Figma cinemagraph](https://www.figma.com/resource-library/how-to-make-a-cinemagraph/), [Kindling devlog](https://mykanthrope.itch.io/kindling/devlog/661655/devlog-06jan24),
[Disco Elysium devblog](https://discoelysium.com/devblog/2019/01/23/from-render-to-paintover), [Sunless Sea cheap tricks](https://www.failbettergames.com/news/rocking-the-boat-and-other-cheap-tricks),
[Banner Saga art blog](https://gamebanshee.com/news/108934-the-banner-saga-art-blog-on-combat.html).
Parallax: [DA3 README](https://raw.githubusercontent.com/ByteDance-Seed/Depth-Anything-3/main/README.md), [DA V2 README](https://raw.githubusercontent.com/DepthAnything/Depth-Anything-V2/main/README.md),
[DA V2 Small ONNX](https://huggingface.co/onnx-community/depth-anything-v2-small), [Transformers.js](https://github.com/huggingface/transformers.js/blob/main/README.md),
[Depth Pro](https://huggingface.co/apple/DepthPro-hf), [Depth Pro 2](https://huggingface.co/apple/DepthPro2-focal), [Marigold](https://huggingface.co/prs-eth/marigold-depth-v1-1),
[Illustrator's Depth](https://arxiv.org/abs/2511.17454), [Roboflow depth review](https://blog.roboflow.com/depth-estimation-models/) *(older)*,
[Qwen-Image-Layered](https://huggingface.co/Qwen/Qwen-Image-Layered), [Qwen layered review](https://medium.com/@302.AI/qwen-image-layered-splitting-image-into-layers-can-it-truly-replace-photoshop-3e7da51915fb) *(secondary)*,
[Canva Magic Layers alternatives](https://lumalabs.ai/news/canva-magic-layers-alternatives), [FLUX.1 Fill dev](https://huggingface.co/black-forest-labs/FLUX.1-Fill-dev),
[PHLEARN](https://phlearn.com/tutorial/how-to-animate-your-photos-in-after-effects/), [Immersity pricing](https://www.leiainc.com/pricing),
[Parallax Maker](https://github.com/provos/parallax-maker), [DepthFlow](https://github.com/BrokenSource/DepthFlow), [World Labs pricing](https://docs.worldlabs.ai/api/pricing.md),
[Codrops fake 3D 2019](https://tympanus.net/codrops/2019/02/20/how-to-create-a-fake-3d-image-effect-with-webgl/), [Codrops relighting 2026](https://tympanus.net/codrops/?p=119000),
[WebGPU Unleashed fake 3D](https://shi-yan.github.io/webgpuunleashed/2D_Techniques/implementing_fake_3d.html), [react-parallax-tilt](https://raw.githubusercontent.com/mkosir/react-parallax-tilt/main/README.md),
[react-next-parallax](https://github.com/rashidshamloo/react-next-parallax?ref=pkgstats.com), [Godot 2D parallax](https://docs.godotengine.org/en/stable/tutorials/2d/2d_parallax.html),
[Wayline parallax pitfalls](https://www.wayline.io/blog/parallax-scrolling-game-development-pitfalls), [Godot parallax thread](https://forum.godotengine.org/t/parallax-2d-and-its-cons/140206),
[PocketGamer Banner Saga](https://www.pocketgamer.biz/feature/60429/the-making-of-the-banner-saga/), [Everdream devlog](https://theeverdream.itch.io/the-everdream/devlog/811175/2d-with-a-little-depth-as-a-treat),
[80.lv 2.5D breakdown](https://80.lv/articles/inside-the-making-of-2-5d-parallax-animation-for-music-artist), [80.lv Silksong](https://80.lv/articles/hollow-knight-silksong-s-game-world-isn-t-actually-2d),
[Xbox Wire Ori](https://news.xbox.com/en-us/?p=4339).
Web delivery: [Archibald video with transparency](https://jakearchibald.com/2024/video-with-transparency/) (2024-08-05), [WebKit 275908](https://bugs.webkit.org/show_bug.cgi?id=275908),
[Rotato transparent video](https://rotato.app/blog/transparent-videos-for-the-web) (2026-08-19), [Chrome autoplay](https://developer.chrome.com/blog/autoplay),
[Mux background video](https://www.mux.com/articles/add-background-video-website-hls-performance), [PlayCanvas video textures](https://developer.playcanvas.com/tutorials/video-textures),
[trac 9531](https://trac.ffmpeg.org/ticket/9531), [Bugzilla 1498733](https://bugzilla.mozilla.org/show_bug.cgi?id=1498733), [WebKit 225136](https://bugs.webkit.org/show_bug.cgi?id=225136),
[W3C list on gapless](https://lists.w3.org/Archives/Public/public-whatwg-archive/2014Oct/0254.html), [Google VP9 VOD](https://developers.google.com/media/vp9/settings/vod),
[caniuse rVFC](https://caniuse.com/mdn-api_htmlvideoelement_requestvideoframecallback), [web.dev rVFC](https://web.dev/articles/requestvideoframecallback-rvfc),
[three.js VideoTexture](https://threejs.org/docs/pages/VideoTexture.html), [trac 8056](https://trac.ffmpeg.org/ticket/8056), [ffmpeg-user BT.709 extraction](https://ffmpeg.org/pipermail/ffmpeg-user/2016-January/029929.html),
[Bugzilla 1783458](https://bugzilla.mozilla.org/show_bug.cgi?id=1783458), [Bugzilla 1789397](https://bugzilla.mozilla.org/show_bug.cgi?id=1789397),
[WebKit 176282](https://bugs.webkit.org/show_bug.cgi?id=176282), [WebKit 162366](https://bugs.webkit.org/show_bug.cgi?id=162366), [WebKit 283716](https://bugs.webkit.org/show_bug.cgi?id=283716),
[webkit-dev 2025-05](https://lists.webkit.org/pipermail/webkit-dev/2025-May/032757.html), [blink-dev offscreen pause](https://groups.google.com/a/chromium.org/d/msg/blink-dev/Q1cnzNI2GpI/-T5luh_xAwAJ),
[WebKit 146205](https://bugs.webkit.org/show_bug.cgi?id=146205), [Discord image formats](https://discord.com/blog/modern-image-formats-at-discord-supporting-webp-and-avif),
[Rive runtime sizes](https://rive.app/docs/runtimes/runtime-sizes), [dotLottie web](https://unpkg.com/@lottiefiles/dotlottie-web@0.81.0/README.md),
[SVT-AV1 CRF guidance](https://libsvtav1.web.app/article/recommended-crf-for-svt-av1-1080p-encoding), [ASWF AV1](https://academysoftwarefoundation.github.io/EncodingGuidelines/EncodeAv1.html),
[WebM loop with ffmpeg](https://salivity.github.io/webm/article/how-to-create-a-seamless-webm-loop-with-ffmpeg), [ffmpeg loop methods](https://macmyths.com/how-to-choose-an-ffmpeg-method-for-seamless-video-loops/),
[W3C 2.2.2](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), [W3C 2.3.3](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html),
[MDN prefers-reduced-motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion), [web.dev prefers-reduced-motion](https://web.dev/articles/prefers-reduced-motion),
[reduced-motion checklist](https://specification.website/spec/accessibility/reduced-motion/), [Vite assets](https://vite.dev/guide/assets),
[C2PA guidance 2.2](https://c2pa.org/specifications/specifications/2.2/guidance/Guidance.html), [arXiv 2602.04939 sidecars](https://arxiv.org/pdf/2602.04939),
[B1NARY devlog](https://therinwhitten.itch.io/b1nary/devlog/868671/entwickler-highlights-hintergrnde-und-andere-updates-januar-2025) (2025-01-15).
