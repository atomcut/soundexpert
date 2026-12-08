> Read when: checking where a claim in `references/sources/`, `references/method/04-source.md` or the non-AtomCut/ffmpeg adapters comes from, or re-verifying prices/licences.

# Sources lane — evidence and links (researched 2026-12-08)

## Contract change requests

1. **`cues[].query.ucs` description example is wrong.** `IMPCMetl` is not a UCS CatID; UCS v8.2.1
   has no IMPACT category. Use `METLImpt` (metal impact) or `DSGNImpt` (designed impact) in the
   example: `"e.g. WHSH, METLImpt, UIClick"`.
2. **`cues[].license` needs `url` and `author`.** Attribution text, client source lists and Content-ID
   disputes all need the source page URL and creator name; today they can only go in `note`.
   Proposed: `"url": {"type":"string"}`, `"author": {"type":"string"}`, optional
   `"retrieved": {"type":"string","format":"date"}`.
3. **`project.use`** (enum `personal | creator | client | product | broadcast`). Licensing rules branch
   on it (`sources/licensing.md`); now it lives in free-text `notes`.
4. **`cues[].query.generate` needs `model` and `params`.** Reproducibility needs the model version
   (`eleven_text_to_sound_v3`, `stable-audio-2.5`) and tool params (`prompt_influence`, `cfg_scale`,
   `negative_prompt`, `loop`). Proposed: `"model": {"type":"string"}`, `"params": {"type":"object"}`.
5. (Optional) **`cues[].query.candidates`**: `[{source,id,verdict,reason}]` to record auditions and
   reject reasons (`method/04-source.md` §2). Without it, runners-up go in `note`.

Until accepted, files in this lane write these values into `cue.note`.

## Most useful findings

- **One interchange path covers most editors:** OTIO is native in Resolve (18.5+), Premiere
  (26.0.1, Feb 2026, out of beta), Avid (2025.6), Hiero. Tested here: a 43-line stdlib converter
  produces OTIO that OTIO 0.18.1 reads back with correct placement; `otio-fcp-adapter` exports
  FCP7 XML from audio-only timelines; the FCPXML and CMX3600 adapters **fail** on audio-only
  timelines (wrote FCPXML directly; xmllint well-formed, not yet imported into FCP).
- **Bake, then place:** per-cue gain/fade/pitch printed with ffmpeg makes every NLE adapter a
  placement-only problem (OTIO has no volume field).
- **MMAudio and HunyuanVideo-Foley checkpoints are CC BY-NC 4.0** per their GitHub READMEs, even
  though MMAudio's Hugging Face card says MIT — conservative reading: non-commercial.
- **ElevenLabs SFX**: 30 s max (API 0.5–30), `loop` flag, model v3 (`eleven_text_to_sound_v3`); v2 is
  the API default and is removed 2027-03-01 → always pass `model_id`. 40 credits/s.
- **Freesound**: `/apiv2/search/` with `similar_to=<id>&similarity_space=laion_clap` is the best way
  out of a dead-end search; descriptor filters `single_event`, `loopable`, `reverbness`.

## Libraries and licences

- Freesound API docs (search params, filters, licence strings, previews, OAuth2 download, throttling 60/min 2000/day, 30/min 500/day for originals): https://freesound.org/docs/api/resources_apiv2.html · https://freesound.org/docs/api/overview.html — live check: `/apiv2/search/` and `/apiv2/search/text/` both answer 401 without token (2026-12-08).
- BBC Sound Effects RemArc licence (personal/educational/research only; commercial via Pro Sound Effects): https://sound-effects.bbcrewind.co.uk/licensing · reporting: https://www.musicradar.com/news/free-bbc-sound-effect-samples · https://cdm.link/?p=84638
- Sonniss GDC 2026 bundle (347 files, 7.47 GB, royalty-free): https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/ · https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/ · licence page: https://sonniss.com/gdc-bundle-license
- Zapsplat standard licence (attribution; Gold removes; updated 2026-05-08): https://www.zapsplat.com/license-agreement · https://www.zapsplat.com/faq-category/license-and-usage/
- Pixabay licence and Content ID caveat: https://pixabay.com/service/faq/ · https://hellothematic.com/thematic-vs-pixabay/
- YouTube Audio Library rules: https://vidiq.com/blog/post/royalty-free-music-youtube-audio-library/
- Epidemic Sound API (free tier prototyping only; 250k SFX, 55k tracks): https://www.epidemicsound.com/business/developers/ · https://www.epidemicsound.com/blog/free-api/
- Artlist vs Epidemic: https://www.epidemicsound.com/blog/artlist-vs-epidemic-sound/
- Soundly tiers (free 3,000+ sounds, local indexing 10k): https://getsoundly.com/faq/what-are-the-differences-between-the-subscriptions/
- UCS v8.2.1 CatID list (CSV used to build `search-vocabulary.md`): https://universalcategorysystem.com · data copy: https://github.com/jmrsound/ucs-tools (`src/ucs_tools/data/ucs_v8.2.1.csv`) · https://github.com/brettbuddin/ucsrename
- Kenney (CC0): https://kenney.nl/assets · OpenGameArt licences: https://opengameart.org/content/faq

## Generators

- ElevenLabs SFX API (endpoint, params, ranges, formats, tiers): https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert · guide + prompting tips + models + credits: https://elevenlabs.io/docs/capabilities/sound-effects · commercial rights by plan: https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform · Eleven Music terms: https://elevenlabs.io/eleven-music-v1-terms
- Stability: Stable Audio 2.5 API (`/v2beta/audio/stable-audio-2/text-to-audio`, 8 credits): https://docs.stability.ai/api-reference/stable-audio-2/text-to-audio.md · Stable Audio 3.0 async API (380 s): https://docs.stability.ai/api-reference/stable-audio/text-to-audio.md · pricing: https://docs.stability.ai/pricing.md · 3.0 release (May 2026, open Small/SFX/Medium): https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models · https://techcrunch.com/2026/05/20/stability-ai-release-a-new-audio-model-that-can-create-six-minute-songs/ · Open Small licence: https://huggingface.co/stabilityai/stable-audio-open-small · fal 2.5: https://fal.ai/models/fal-ai/stable-audio-25/text-to-audio/llms.txt
- MMAudio (CLI flags, 8 s training length, ~6 GB, CC BY-NC checkpoints): https://github.com/hkchengrex/MMAudio (README + demo.py, read 2026-12-08) · paper: https://arxiv.org/abs/2412.15322
- HunyuanVideo-Foley (48 kHz, XXL 20 GB / XL 16 GB VRAM, CC BY-NC weights in README; Hunyuan Community Licence + territory exclusions on HF): https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley · https://huggingface.co/tencent/HunyuanVideo-Foley/blob/main/NOTICE · paper: https://arxiv.org/abs/2508.16930
- ThinkSound (Apache-2.0): https://huggingface.co/FunAudioLLM/ThinkSound
- Mirelo SFX 2.0 on fal (schema, 1–600 s, $0.015/s per sample): https://fal.ai/models/mirelo-ai/sfx2.0/video-to-audio/llms.txt · comparisons: https://invideo.io/blog/ai-video-models-with-audio/
- Adobe Firefly audio GA (2026-08-20), 30 s, 4 variations, voice timing: https://blog.adobe.com/en/publish/2026/08/20/adobe-firefly-expands-its-creative-ai-studio-generate-music-speech-and-sound-effects-in-one-place · https://helpx.adobe.com/firefly/web/firefly-video-editor/generate-audio/generate-sound-effects.html · critique of "commercially safe": https://www.creativebloq.com/ai/adobe-claims-its-ai-tools-are-commercially-safe-but-its-latest-move-says-otherwise
- AudioCraft (code MIT, weights CC BY-NC 4.0): https://github.com/facebookresearch/audiocraft
- Google Lyria 3 / 3.5 (models, endpoints, 184 s Pro, 44.1 kHz, SynthID, preview terms): https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/lyria/lyria-3 · https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/music/generate-music · https://ai.google.dev/gemini-api/docs/generate-content/music-generation
- Suno/Udio after label deals: https://billboard.com/pro/suno-warner-music-sign-ai-licensing-deal-settle-lawsuit/ · https://decrypt.co/349360/warner-music-moves-from-litigation-to-licensing-with-udio · https://www.opus.pro/blog/ai-music-news-april-2026

## Adapters

- Premiere OTIO GA in 26.0.1: https://community.adobe.com/announcements-732/now-released-otio-import-and-export-311699 · Adobe OTIO guide: https://developer.adobe.com/audio-video-firefly-services/guides/otio
- Avid OTIO 2025.6: https://tac.aswf.io/meetings/2025-11-12/OpenTimelineIO_ASWF_Project_Review_Nov_2025_presenter_notes.pdf
- Resolve `AppendToTimeline` keys (`mediaType`, `trackIndex`, `recordFrame`): https://forum.blackmagicdesign.com/viewtopic.php?p=906257 · https://forum.blackmagicdesign.com/viewtopic.php?p=1121616 · endFrame exclusive: https://raw.githubusercontent.com/samuelgursky/davinci-resolve-mcp/main/CHANGELOG.md
- Remotion `@remotion/media` `<Audio>`, `trimBefore` (v4.0.319): https://www.remotion.dev/docs/media/audio · https://www.remotion.dev/docs/html5-audio
- CapCut draft libraries and encryption limits: https://github.com/GuanYixuan/pyJianYingDraft · https://github.com/GuanYixuan/pyCapCut
- FMOD scripting (`addGroupTrack`, `GroupTrack.addSound`): https://www.fmod.com/docs/2.03/studio/scripting-api-reference-project-model-track.html · https://www.fmod.com/docs/2.03/studio/scripting-terminal-reference.html
- Unreal Sequencer Python, `MovieSceneAudioSection`: https://dev.epicgames.com/documentation/en-us/unreal-engine/python-scripting-in-sequencer-in-unreal-engine · https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MovieSceneAudioSection
- OpenTimelineIO 0.18.1 + adapters (`otio-fcp-adapter`, `otio-fcpx-xml-adapter`, `otio-cmx3600-adapter`): https://github.com/AcademySoftwareFoundation/OpenTimelineIO

## Tested here (2026-12-08, macOS, ffmpeg 8 / Lavf62)

- All `generators/procedural.md` commands render; measured peaks −2.8 to −19 dBFS, riser −15 LUFS,
  whoosh −24 LUFS, room tone −40 LUFS; < 0.4 s sounds give no integrated LUFS (gating) → level by peak.
- Seamless-loop crossfade recipe → exact 10.000 s output.
- WAV metadata via `ffmpeg -metadata title/comment` reads back with ffprobe.
- Bake chain (varispeed pitch + gain + fades) → 48 kHz 24-bit, 1.5 s → 1.336 s at +2 st (expected ×2^(−2/12)).
- `cues2otio.py` placement: sync point 0.35 s at moment 2.0 → clip at 1.65 s; negative start → head trim.

## Not verified (re-check before relying on it)

- FMOD `importAudioFile`/`volume` property names; Unreal `set_start_offset` argument type;
  Unity Timeline per-clip volume; FCPXML fade syntax and actual FCP import of the generated file;
  Wwise 2024+ path naming via WAAPI; Firefly audio API availability; Lyria pricing; Suno current
  download/commercial terms; Sonniss 2026 licence page text.
