# AI audio tools for the three games: analysis and recommendation

Status: analysis, 2026-12-06. Decides which generators the framework's future audio tool in
`tools/` should target for `music_track`, `stinger`, `ambience`, `sfx`, `ui_sound` and
`voice_line` (see `defaults/asset-types.yaml`, `template/design-bible/11-audio.md`,
`process/generation-record.md`). Every fact below was read on official pages on
**2026-12-06** unless a page date is given; items marked *(unverified)* rest on secondary
sources or could not be confirmed. Prices in USD, excluding VAT.

## Summary

Two integrations cover everything, and each is the other's fallback:

| Asset kind | Primary | Fallback | Why |
|---|---|---|---|
| Music cues, stingers | **Stable Audio 3.0 API** (Stability AI) | Eleven Music (ElevenLabs) | owned output, pay per call, seed, instrumental by design, 1–380 s |
| SFX, UI sounds, ambience | **ElevenLabs Sound Effects v3** | Stable Audio 3.0 API | 0.5–30 s, `loop` flag, very cheap; but no seed |
| Voice (cs + en) | **ElevenLabs TTS** (`eleven_v4` or `eleven_multilingual_v2`) | Google Cloud TTS Chirp 3 HD | Czech on 30+ voices, persistent voice IDs, seed (best effort) |

Ruled out: **Udio** (downloads disabled since 2025-10, personal-use terms), **Suno** for the
pipeline (no official API, no seed, download caps; fine as a manual idea source), **OpenAI
TTS** (`gpt-4o-mini-tts`, `tts-1*` shut down 2027-01-06, replacement is a WebSocket Realtime
model), **Meta AudioCraft** (weights CC-BY-NC, repo dormant since 2025-03). A zero-subscription
variant exists: Stable Audio 3.0 for all music and sound, Google Chirp 3 HD for voice.

### Music: Stable Audio 3.0, fallback Eleven Music

Stable Audio 3.0 ([API ref](https://docs.stability.ai/api-reference), [pricing](https://docs.stability.ai/pricing))
generates instrumental music and sound only (no vocals exist in the model), 1–380 s, 44.1 kHz
stereo WAV or MP3, with `seed`, `steps`, `cfg_scale`, audio-to-audio (`strength`) and inpaint
for extensions; USD 0.08 per generation, no subscription, output owned by the user. It fits
60–180 s cues and 2–6 s stingers without a special mode; loop seams are made in
post-processing (recorded in `post_processing`). Per 2026 reviews *(secondary)* it trails Suno on song-like material and does well on
ambient and textural cues. Eleven Music ([terms](https://elevenlabs.io/eleven-music-model-specific-terms),
page dated 2026-10-09) is the fallback when a cue needs clearer structure: `force_instrumental`,
`composition_plan` with sections, 3 s–5 min, seed only together with a composition plan, paid
plan required, commercial use allowed for games under the "Indie Game" threshold (lifetime
revenue < USD 500k). Google Lyria 3.5 (USD 0.08 per song, no seed) is a third option.

### SFX, UI sounds, ambience: ElevenLabs SFX v3, fallback Stable Audio 3.0

ElevenLabs Sound Effects ([API ref](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert))
takes `duration_seconds` 0.5–30, `loop` for seamless ambience beds, `prompt_influence`, and
returns WAV up to 48 kHz; USD 0.12 per generated minute, so a 1 s effect costs a fifth of a
cent. UI sounds under 0.5 s are generated at 0.5 s and trimmed. The weakness is
reproducibility: **no seed**, so the approved file is the record. Commercial use needs any paid plan at generation time (Starter USD 6/month).
Stable Audio 3.0 is the fallback and the no-subscription path: seed, owned output, min 1 s,
USD 0.08 per call, which is ~40× more per effect but still cheap in absolute terms. For
local or bulk work, Stable Audio 3 Small SFX open weights (Community License, free under
USD 1M revenue) run locally or on fal.ai at USD 0.028 per call. Mirelo SFX 2.0 is the only
hosted model with native 0.1 s minimum and per-sample seeds (Creator USD 20/month) *(quality
unverified)*.

### Voice: ElevenLabs TTS, fallback Google Chirp 3 HD

ElevenLabs lists Czech on `eleven_v4`, `eleven_v4_turbo`, `eleven_v3`, `eleven_multilingual_v2`
and `eleven_flash_v2_5` ([models](https://elevenlabs.io/docs/models)). Voice IDs persist,
Voice Design with a seed yields a reusable custom voice per character, TTS accepts `seed`
("best effort"), and `voice_settings` are recorded. Czech community reports *(secondary, 2025–26)*
name problems with "ř", vowel length and stress on rare words, varying per voice: a listening
test between `eleven_v4` and `eleven_multilingual_v2` decides the model. Watch-out: premade
"Default" voices expire 2026-12-31; pin voice IDs from the Infinity set or own designed voices.
Fallback Google Cloud TTS Chirp 3 HD ([voices](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types),
[pricing](https://cloud.google.com/text-to-speech/pricing)): 30 cs-CZ voices, 1M characters
free per month, then USD 30 per 1M, no seed, no `[pause]` markup for Czech, and a clause
forbidding Generative AI Services in apps likely used by under-18s whose applicability to
Chirp is *(unverified)*. Both vendors require that players are not deceived about the voice
being synthetic. Local Piper (`cs_CZ/jirka` CC0, `cs_CZ/kasandra` CC BY 4.0) suits placeholders
only.

## Comparison tables

Volumes: 20 music cues × 4 generations, 200 SFX × 3 generations at ~1 s, 500 voice lines ×
80 characters × 2 takes = 80k characters.

### Music

| Tool | Licence (ship in a game?) | API | Seed / versioning / conditioning | Fit: 1–3 min loops, stingers | Cost for 20 cues | Limits |
|---|---|---|---|---|---|---|
| Stable Audio 3.0 API | Yes; user owns outputs; no attribution; pay per call | REST, Bearer key, multipart, async poll | seed 0–4294967294; `stable-audio-3`, `-2.5`, `-2`; audio-to-audio, inpaint | 1–380 s, 44.1 kHz stereo wav/mp3; stingers OK; no loop mode | **USD 6.40** | English prompts only; instrumental only (desired) |
| Stable Audio 3 open weights (Small/Medium) | Community License: free under USD 1M revenue; plus Gemma terms for the text encoder | local; fal.ai hosted | seed via torch; Medium up to 6:20, Small 2 min | same as API; VRAM figures not published *(unverified)* | USD 0 local / ~USD 3 fal | setup; Large is API-only |
| Eleven Music | Paid plans: commercial except film, TV, "Studio Games" (> USD 500k lifetime revenue); Free: no download | REST, `xi-api-key`, JSON, sync | `music_v2_5`, `music_v2`; seed only with `composition_plan`; `force_instrumental` | 3 s–5 min, mp3 48 kHz 192 kbps (WAV Pro+) | ~USD 24 of credits + plan (Starter 6) | API on paid plans only; concurrency 2 |
| Google Lyria 3.5 / Lyria 2 | Yes; Google claims no ownership; SynthID watermark stays | Gemini API key / Vertex OAuth, sync | Lyria 3.x no seed; Lyria 2 seed but fixed ~30 s | 3.5: up to ~3 min, 44.1 kHz; no stinger mode | USD 6.40 (3.5) / 4.80 (Lyria 2) | no free tier; preview models change |
| Suno v6 | Paid plans own downloaded output; Free non-commercial; download caps 20/60/120 per month; watermark must stay | **UI only** (partner API by invitation) | no seed; old models retired on each release | up to 8 min; WAV on Pro+; strongest "song" quality *(secondary)* | USD 10 (Pro, 20 downloads) | not scriptable, not reproducible |
| Udio | No: downloads disabled since 2025-10-29; personal use only *(terms unverified, JS page)* | none | — | — | — | not usable |
| Meta MusicGen (AudioCraft) | **No**: weights CC-BY-NC 4.0 | local / Replicate | torch seed; 32 kHz | 30 s window, extension by stride | USD 0 | repo last commit 2025-03-13 |
| ACE-Step 1.5 | Yes: MIT weights, "strictly use the generated music for commercial purposes" | local REST, free hosted | seed, retake; 10 s–10 min | song-oriented, vocals possible | USD 0 | 4–8 GB VRAM; Windows launchers; sample rate *(unverified)* |

### SFX, UI sounds, ambience

| Tool | Licence | API | Seed / variants | Durations, format | Cost for 200 SFX × 3 | Limits |
|---|---|---|---|---|---|---|
| ElevenLabs SFX v3 | Paid plan: commercial, "royalty-free"; Free: non-commercial + attribution | REST, JSON, sync | **no seed**; variants = repeat calls | 0.5–30 s; `loop`; wav 48 kHz | **USD 1.20** at 1 s manual duration (auto duration ~5×) | `eleven_text_to_sound_v2` removed 2027-03-01 |
| Stable Audio 3.0 API | user owns outputs | as above | seed | 1–380 s; 44.1 kHz stereo | USD 48 | min 1 s, trim UI sounds |
| Stable Audio 3 Small SFX (open) | Community License < USD 1M | local / fal.ai | seed, negative prompt (fal) | 1–120 s | USD 0 / USD 17 (fal) | local setup |
| Mirelo SFX 2.0 | paid plans commercial; Free watermarked | REST, credits | per-sample seeds, `num_samples` 1–4 | **0.1–600 s** | ~USD 6–9 of credits + Creator USD 20/month | quality *(unverified)* |
| Adobe Firefly Sound Effects | "commercially safe" claim | **UI only** (Firefly Services has TTS only) | 4 variants per prompt | ≤ 30 s WAV | subscription | not scriptable |
| Meta AudioGen | **No**: CC-BY-NC | local | torch seed | 16 kHz, ~5–10 s | 0 | dormant |
| TangoFlux, MMAudio, AudioX, ThinkSound | **No**: non-commercial | — | — | — | — | "open" branding, NC weights |
| HunyuanVideo-Foley | licence **void in the EU** | — | — | — | — | not usable here |

### Voice (Czech and English)

| Tool | Czech | Licence | API, formats | Seed / consistency | Cost for 80k chars | Limits |
|---|---|---|---|---|---|---|
| ElevenLabs TTS | yes: v4, v4_turbo, v3, multilingual_v2, flash_v2_5 | paid: commercial; Free: non-commercial, attribution; voice cloning needs consent | REST, JSON, sync; mp3 ≤ 44.1 kHz 192 kbps (Creator+), pcm/wav 48 kHz, opus | seed best effort; voice IDs persist; Voice Design seed; "Default" voices expire 2026-12-31 | ~USD 6.40 of credits (v4) / 3.20 (turbo) + Starter USD 6/month | 5k chars (v3) – 100k (v4) per request; concurrency 3 on Starter |
| Google Cloud TTS Chirp 3 HD | 30 cs-CZ voices (15 f / 15 m); WaveNet 1 female | output is customer data; no ownership claim; under-18 clause *(applicability unverified)* | REST, OAuth/ADC; LINEAR16, MP3, OGG_OPUS, 24 kHz native *(unverified)* | no seed; stable voice names | **USD 0** within 1M free chars/month; then USD 30/1M | no `[pause]` or custom pronunciation for cs-CZ; 5,000 bytes/request |
| Azure AI Speech | 2 voices: Vlasta (f), Antonín (m); multilingual HD voices auto-detect cs | Code of Conduct: disclose synthetic voice; no gore/explicit content | REST, SSML, key header; pcm/mp3/opus up to 48 kHz | no seed; standard voices repeatable in practice *(unverified)* | USD 0 on F0 (0.5M/month), else 1.20 | few Czech voices |
| OpenAI `gpt-4o-mini-tts` | listed, voices "optimized for English" | user owns output; must disclose AI voice | REST, Bearer; mp3/opus/aac/flac/wav/pcm 24 kHz | no seed | ~USD 1.50 | **shut down 2027-01-06**; successor is Realtime WebSocket only |
| Gemini API TTS (`gemini-3.8-flash-tts`) | yes (132 languages) | no ownership claim; adult-only developer and audience clause | REST, API key; WAV/PCM 24 kHz | no seed | ~USD 1.35, free tier (data used for training) | preview-grade churn |
| Amazon Polly | 1 female voice (Jitka) | AWS terms, no output restriction found | SigV4; mp3/ogg/pcm 24 kHz | no seed | USD 1.28 | no male Czech |
| Cartesia, Speechify, Deepgram Flux, Inworld, MiniMax | yes | commercial on paid tiers | REST | no seed | USD 0–8 | Czech quality undocumented |
| Local: Piper | yes (jirka CC0, kasandra CC BY 4.0) | engine GPL (bake offline only) | CLI, CPU | deterministic | 0 | robotic |
| Local: XTTS v2, Fish S2-Pro | yes | **non-commercial** | — | — | — | not shippable |

## What `tools/` needs

A stdlib-only `tools/generate_audio.py` modelled on `generate.py` (same secrets lookup, same
`.gen.json` writer, `--style-file` for `audio-style-block.md`, `--ref` for canon audio with
hashes). Post-processing (trim, loop seam, LUFS normalisation) is outside stdlib; record it in
`post_processing` and leave the DSP to `ffmpeg` or a project script.

**Stability AI (music, fallback SFX).** `POST https://api.stability.ai/v2beta/audio/stable-audio/text-to-audio`,
`Authorization: Bearer <key>` from `STABILITY_API_KEY` or `<Dropbox>/.secrets/stability.json`,
`multipart/form-data` (the existing `multipart()` helper), `Accept: audio/*`. Async: 202 with
`id`, then `GET /v2beta/audio/results/{id}` until 200. Audio-to-audio and inpaint are sibling
endpoints taking an `audio` file. Record: `tool: stability-audio-api`, `endpoint`, `model`
(`stable-audio-3`), `params.prompt`, `seed` (pass an explicit non-zero seed so it is known;
whether the result returns the seed in a header is *(unverified)*), `steps`, `cfg_scale`,
`duration`, `output_format`, `strength` and the reference hash for audio-to-audio, and the
credit cost in `usage`.

**ElevenLabs (SFX, voice, fallback music).** Base `https://api.elevenlabs.io`, header
`xi-api-key` from `ELEVENLABS_API_KEY` or `<Dropbox>/.secrets/elevenlabs.json`, JSON body,
synchronous, audio bytes back, `output_format` as a query parameter (`wav_48000`,
`mp3_44100_128`). Endpoints: `POST /v1/sound-generation` (`text`, `duration_seconds`,
`prompt_influence`, `loop`, `model_id`), `POST /v1/text-to-speech/{voice_id}` (`text`,
`model_id`, `voice_settings{stability, similarity_boost, style, speed, use_speaker_boost}`,
`seed`, `language_code`), `POST /v1/music` (`prompt` or `composition_plan`, `music_length_ms`,
`force_instrumental`, `model_id`, `seed`). Record: `tool: elevenlabs`, `endpoint`, `model_id`,
all params above, `voice_id` plus the speaker's identity line in `style`, `text` for voice
lines, the `request-id` / `song_id` response headers in `notes`, and the plan name at
generation time (the licence attaches to the moment of generation).

**Google Cloud TTS (fallback voice).** `POST https://texttospeech.googleapis.com/v1/text:synthesize`
with an OAuth bearer token. Stdlib cannot sign the RS256 service-account JWT, so the script
takes the token from `gcloud auth print-access-token`. Record `voice.name` (the model is in
the name), `audioConfig` and `speakingRate`.

## Open questions for the author

1. **Subscription or pay-per-use?** The primary voice and SFX choice assumes ElevenLabs Starter
   (USD 6/month, or Creator USD 22 if the music API and 192 kbps are wanted) kept active while
   assets are generated. Without a subscription: Stability for all sound and music, Google
   Chirp 3 HD for voice, at roughly USD 60 total for the volumes above.
2. **Is a seed worth 40× the price on SFX?** ElevenLabs SFX has none; Stable Audio has one.
   USD 1 versus USD 48 for 600 effects.
3. **Local models?** Stable Audio 3 Small SFX / Medium and ACE-Step 1.5 are the only
   commercially clean open weights; worth the setup only if volumes grow or the GPU is known
   to have ≥ 8 GB.
4. **Czech voice model**: run the listening sheet from `process/calibration.md` on `eleven_v4`
   versus `eleven_multilingual_v2` versus Chirp 3 HD before fixing voice identities.
5. **Audience age**: if any game is for children, confirm Google's under-18 clause before
   using Chirp or Gemini TTS, and prefer ElevenLabs or Azure.
6. **Budget ceiling** per game for audio, and whether the games are hobby (free) or sold; the
   Eleven Music "Indie Game" and Stability "USD 1M revenue" thresholds are far away either way.

## Sources

Stability: [API reference](https://docs.stability.ai/api-reference), [pricing](https://docs.stability.ai/pricing),
[Community License](https://stability.ai/community-license-agreement) (2024-07-05),
[Stable Audio 3 announcement](https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models) (2026-05-20),
[model card small-sfx](https://huggingface.co/stabilityai/stable-audio-3-small-sfx).
ElevenLabs: [pricing](https://elevenlabs.io/pricing), [API pricing](https://elevenlabs.io/pricing/api),
[terms](https://elevenlabs.io/terms-of-use) (2026-10-09), [music terms](https://elevenlabs.io/eleven-music-model-specific-terms),
[publishing FAQ](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform),
[models](https://elevenlabs.io/docs/models), [SFX API](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert),
[TTS API](https://elevenlabs.io/docs/api-reference/text-to-speech/convert), [music API](https://elevenlabs.io/docs/api-reference/music/compose),
[voices](https://elevenlabs.io/docs/capabilities/voices).
OpenAI: [deprecations](https://developers.openai.com/api/docs/deprecations), [TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech),
[pricing](https://developers.openai.com/api/docs/pricing), [business terms](https://openai.com/policies/business-terms) (2026-01-01).
Google: [Gemini music generation](https://aistudio.google.com/docs/music-generation), [Gemini pricing](https://aistudio.google.com/docs/pricing),
[Gemini API terms](https://aistudio.google.com/docs/terms) (2026-03-23), [Vertex Lyria](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/music/generate-music),
[Cloud TTS voices](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types), [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing),
[Cloud service terms](https://cloud.google.com/terms/service-terms) (2026-04-02).
Suno: [terms](https://suno.com/terms) (2026-08-10), [pricing](https://suno.com/pricing), [download caps](https://help.suno.com/en/articles/13614785).
Udio: [downloads disabled](https://help.udio.com/en/articles/12683565) (2026-02-17).
Meta: [AudioCraft](https://github.com/facebookresearch/audiocraft), [MusicGen model card](https://github.com/facebookresearch/audiocraft/blob/main/model_cards/MUSICGEN_MODEL_CARD.md).
Others: [ACE-Step 1.5](https://huggingface.co/ACE-Step/acestep-v15-base), [Mirelo pricing](https://mirelo.ai/pricing),
[Azure TTS languages](https://learn.microsoft.com/azure/ai-services/speech-service/language-support?tabs=tts) (2026-11-30),
[Azure AI Code of Conduct](https://learn.microsoft.com/legal/ai-code-of-conduct) (2026-05-01),
[Polly voices](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html), [Piper](https://github.com/OHF-Voice/piper1-gpl),
[Piper cs_CZ jirka](https://huggingface.co/rhasspy/piper-voices/blob/main/cs/cs_CZ/jirka/medium/MODEL_CARD).
Secondary (quality opinions only): StraySpark 2026-04-27, Summer Engine 2026-06-06, Czech blogs pavelszabo.cz, zacinamsai.cz, airevue.cz.
