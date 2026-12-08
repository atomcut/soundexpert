# Prior art: sound skills, agents and servers

Surveyed 2026-12-08 with GitHub code and repository search, the skills.sh search
API and web search. Stars, licences and install counts are that day's values.

**Method and limits.** About 50 skill and agent files were downloaded and
keyword-scanned; the main ones were read in part. Nothing was executed, so
"quality" judges the written instructions, not the audio produced. GitHub code
search reports hundreds to tens of thousands of loose matches, so "every one"
is not achievable: this covers the most adopted and the most relevant. Reddit
and X searches returned no usable threads. No claim below that something is
"missing" is stronger than "not seen in this sample".

## The short version

- The field is **not empty**. `earshot`, HeyGen's HyperFrames media skills and
  ElevenLabs' skills already have thousands to millions of installs.
- Most sound skills are one pipeline: *code-made or short video → bundled or
  open library SFX → ffmpeg → -14 / -16 LUFS*.
- Nobody seen here covers the whole job across film, games, UI and social, in
  any tool. That is the position to take. Do not claim to be "the first sound
  design skill".

## Direct competitors (sound design skills)

| Skill | Licence · signal | Covers | Quality | Absorb (with credit) | Missing |
|---|---|---|---|---|---|
| [Leonxlnx/earshot](https://github.com/Leonxlnx/earshot) (`earshot`, `real-sound`) | MIT · ★6.6k · ~7.9k installs | Synthesises 922 designs; a listening model lets the agent "hear"; `real-sound` runs cue list → source → licence audit → mix → five-lens critique → master | Strongest found. Measured gates, real process | Gate "unverified licence = blocked"; check trims for cut heads/tails; critique through separate lenses with one fixer; list it as an optional listening tool | Heavy install (numpy, scipy, models for listening); film launch/UI focus; no NLE or game-engine routes; no persistent user taste seen |
| [Barty-Bart/motion-graphics `sound-effects`](https://github.com/Barty-Bart/motion-graphics) | MIT · ★1.7k · ~6.4k installs | Cue list, beat grid checked against kick drums, bundled CC0 kit, licence recheck at export, credits file | Very good and practical | Re-read the source's licence page for what this video uses; measure the exported MP4, not the WAV; ask the use case (ads, broadcast, game) | Motion graphics only; forbids synthesis; no craft theory, games or dialogue |
| [calesthio/generative-media-skills](https://github.com/calesthio/generative-media-skills) (sound-design-foley, video-to-audio-foley, audio-mixing-mastering) | MIT · ★270 · ~1k installs | Provider-neutral spotting, sound families, prompting, rights, mix and QC | Best written guidance; long, single files | Separate documented standards from heuristics; spotting columns (diegetic status, perspective, material, sync strictness); captions for meaningful sounds | No cue-sheet tool, little automation, no style registry |
| [salomonMuriel/media-production-skills `sound-design`](https://github.com/salomonMuriel/media-production-skills) | MIT · ★6 | Music analysis and bar edits, SFX by transient peak, SFX-audibility check, QA scripts | High; lessons from real films | Fail the mix when event SFX sit >12 dB under voice+music; fit the beat grid yourself; blind-test music splices; allow for AAC priming offset | Video is routed to a sibling skill; needs `uv`, librosa, paid judge model |
| [whaleyxbt/claude-motion `sound-design`](https://github.com/whaleyxbt/claude-motion) | MIT · ★1.1k | Cue sheet against a timeline, event → sound map, procedural engine, -14 LUFS | Compact and good | Visual event → sound table; musical key for tonal FX | One repo's renderer; procedural only |
| [Mxx0b10/claude-add-sound-skill](https://github.com/Mxx0b10/claude-add-sound-skill) | MIT · ★2 | Openverse/Freesound/Jamendo, frame timing, -14 LUFS, credits | Clean, narrow | No-API-key sourcing path via Openverse | Short video only |
| [varnan-tech `openverse-sfx`](https://github.com/Varnan-Tech/opendirectory) | MIT · ★723 (repo) · ~1.7k installs | Openverse CC search, beat grid, -16 LUFS, verification | Good | Same keyless sourcing; checkpoints before handover | Short video only |
| [Chefy3x/sound-design-skill](https://github.com/Chefy3x/sound-design-skill) | none (do not copy) | Build a personal sound pack, one sound per slot, consistent scoring | Good idea | The idea only: a per-user palette gives a channel a sound identity | No licence, narrow |
| [hassancs91/claude-youtube-editor `suggest-sfx`](https://github.com/hassancs91/claude-youtube-editor) | MIT · ★406 | Proposes SFX against narration, grows a reusable library, audition render | Good | Propose → audition → keep, and let the library grow | One editing pipeline |
| [arjanchaudharyy/wellmade `sound-design`](https://github.com/arjanchaudharyy/wellmade) | MIT · ★32 | Short-video layers, placement, variation, rights, LUFS | Good | "Tells" of weak sound design | Short video only |
| [Clipwing/skills `real-sfx`](https://github.com/Clipwing/skills) | none declared · ★281 | Real recordings on exact frames, MP4 plus SFX stem | Not read | Deliver a separate SFX stem | Licence unclear |
| [LuminaBench/lumina-sfx](https://github.com/LuminaBench/lumina-sfx) | non-standard · ★355 | Offline library of ~2.9k editable SFX, listener perspective, 3D | Good | Listener position and "what matters now" | Check licence before any reuse; game/UI bias |
| [owoevan-dev/sfx-skill](https://github.com/owoevan-dev/sfx-skill) | MIT · ★84 | Layered synthesis plus CC0 recordings, variants, engine export | Good for games | Level a whole set together; export variant sets | No picture sync |
| [guia-matthieu/clawfu-skills](https://github.com/guia-matthieu/clawfu-skills) (film, UX) | MIT · ★152 · ~1.2k installs | Murch principles for marketing video; UX sound categories | Long, advisory | Murch's hierarchy, cited to Murch, not to this repo | No tools or measurement |

## Platform and vendor skills

| Skill | Licence · signal | Covers | Gap |
|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `media-use`, `hyperframes-audio` | Apache-2.0 · ★97k · up to 1.7M installs | Get or make media, mix placed audio | Tied to HyperFrames; sound is one media type among many |
| [elevenlabs/skills `sound-effects`](https://github.com/elevenlabs/skills) | MIT · ~21k installs | Generating SFX with one API; useful prompt parameters | No spotting, sync or mix |
| [sonilo-ai/skills](https://github.com/sonilo-ai/skills) | MIT · ~1.5k installs | Text/video-to-SFX, ducking, paid API | One vendor |
| [NoizAI/skills `sound-fx`](https://github.com/NoizAI/skills) | none · ★541 | Text-to-SFX wrapper | Wrapper only |
| [layerai/skills `layer-audio`](https://github.com/layerai/skills) | MIT · ~6k installs | Generation prompting for SFX, music, speech | One vendor |
| [browser-use/video-use](https://github.com/browser-use/video-use) | MIT · ★32k | Video editing; 30 ms edge fades, two-pass loudnorm to -14 LUFS / -1 dBTP | Sound is a section, not a discipline |
| [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | Apache-2.0 · ★25k | Product promos with beat sync and sound | Sound serves one video format |

## Narrow, game, DAW and registry entries

| Entry | Licence · signal | Note |
|---|---|---|
| [gamedev-skills `audio-design`](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Apache-2.0 · ★13.8k repo · ~23k installs | Buses, sliders in dB, ducking, adaptive music; absorb slider-to-gain mapping |
| [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) audio agents | MIT · ★42k | Role prompts and naming conventions, not craft |
| [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) game audio engineer | MIT · ★173k | Persona prompt, widely copied into `.cursor/rules` |
| [PlayableIntelligence `add-audio`](https://github.com/PlayableIntelligence/game-creator) | none | Web Audio for browser games |
| [dannyjpwilliams/ui-sound-design-skill](https://github.com/dannyjpwilliams/ui-sound-design-skill) | MIT · ★49 | Words → Web Audio/Tone.js; good vocabulary bridge |
| [FunwayHQ/sound-design-skill](https://github.com/FunwayHQ/sound-design-skill) | MIT | Synthesis recipes (SuperCollider, Web Audio) |
| [reeleehq/foley](https://github.com/reeleehq/foley) | MIT | SFX under narration; "restraint" rule; video-to-audio licence notes |
| [glincker/ableton-skills](https://github.com/glincker/ableton-skills) | MIT · ★57 | Music production workflows |
| [sickn33 `soundza`](https://github.com/sickn33/agentic-awesome-skills) | MIT | Search/generate via one service |
| [frzxw/supercharger sound-design plugin](https://github.com/frzxw/supercharger) | MIT | Small split skills (effect density per 10 s); vendors earshot |
| Remotion [`add-sfx`](https://github.com/remotion-dev/remotion) | non-standard | Contributor chore, not sound design |
| skills.sh clones (`ai-music`, `ai-video-generation` under many owners) | mixed | High, near-identical install counts across mirrors; not a quality signal |

## MCP servers (hands, not judgement)

| Server | Licence · ★ | Does |
|---|---|---|
| [samuelgursky/davinci-resolve-mcp](https://github.com/samuelgursky/davinci-resolve-mcp) | MIT · 4.6k | Drives Resolve Studio |
| [ahujasid/ableton-mcp](https://github.com/ahujasid/ableton-mcp) | MIT · 3.5k | Drives Ableton Live |
| [elevenlabs/elevenlabs-mcp](https://github.com/elevenlabs/elevenlabs-mcp) | MIT · 1.6k | Speech and SFX generation |
| [bonfire-systems](https://github.com/bonfire-systems/reaper-mcp) / [xDarkzx](https://github.com/xDarkzx/Reaper-MCP) REAPER MCPs | MIT / Apache-2.0 · 200 / 150 | Mix and master in REAPER, audio QC |
| [BilkentAudio/Wwise-MCP](https://github.com/BilkentAudio/Wwise-MCP) | Apache-2.0 · 82 | Drives Wwise authoring |
| [sfxmint](https://github.com/sfxmint/sfxmint-mcp) | CC0 · 13 | Free CC0 SFX search |
| [Freesound MCPs](https://github.com/johnkimdw/freesound-mcp-server), [sfx-mcp](https://github.com/sandraschi/sfx-mcp) | MIT · ≤12 | Freesound search/download |
| [mcp-sfxgen](https://github.com/zavora-ai/mcp-sfxgen) | non-standard | Local Stable Audio or ElevenLabs generation |

SoundExpert should **use** these through adapters and sources files, not rebuild
them.

## GPTs, prompts, Cursor rules, Hugging Face

- GPT Store / web: an Artlist GPT (library front end), community Freesound GPTs
  and generic "sound designer" prompt templates. Search results only, not
  verified in the store. No method, sync or loudness seen.
- Cursor rules: mostly copies of the agency-agents game audio persona or
  `audio-engineer` personas.
- Hugging Face: video-to-audio **models** (MMAudio, HunyuanVideo-Foley,
  ThinkSound), no agent skill seen. Check each model licence; HunyuanVideo-Foley
  has territory limits.
- Commercial agents (invideo, Tella, Opus) sell "agentic sound design" inside
  their own editors: demand exists, none is portable.

## Gap table

"Seen" = how many of the sampled skill files show it (keyword scan, so upper
bounds).

| SoundExpert must | Seen elsewhere | Proof it needs to ship |
|---|---|---|
| Use the Universal Category System for search | **None** mention UCS | `references/sources/search-vocabulary.md` |
| Make the agent treat a moment several ways before sourcing | Essentially none | `method/03-treat.md`, treatment ids in cue sheets |
| One tool-neutral cue sheet with adapters for NLEs, DAWs and game engines | Cue lists exist, each bound to one renderer | Schema plus adapters. **Only atomcut and ffmpeg existed when this was written** |
| A registry of genre styles (film, games, UI, social, kids, horror …) | One or two formats per skill | `references/styles/` (22 files) |
| Learn a user's taste from reactions and promote it to a shareable style | Preferences and libraries, no such loop seen | `references/learn/` |
| Games and middleware (FMOD, Wwise, engines) in the same method as picture | 2 files mention FMOD/Wwise | Game adapters |
| Install in every agent with no dependencies beyond Python and ffmpeg | Rivals often need pip stacks, API keys or one renderer | `bin/soundexpert.mjs`, `scripts/se.py` |
| Publish a with-vs-without benchmark | Not seen | `evals/` |
| Table stakes, not a differentiator: LUFS/dBTP, licence ledger, frame sync, credits | Common | Must be at least as strict as earshot and Barty-Bart |

### Gaps in SoundExpert versus the best of them

1. **Listening.** earshot lets an agent judge what a sound *is*. SoundExpert
   measures only. Offer earshot (or any audio model) as an optional check.
2. **Zero-key sourcing in one command.** Openverse skills work with no account.
3. **A ready kit.** A small CC0 starter set or synthesised fallback gives a
   first result in a minute.
4. **SFX audibility gate** (events not buried under voice and music).
5. **Demo videos.** The popular repos show before/after with sound; stars follow.

## Crediting

Copy no text. Where an idea is adopted, name the project in that lane's research
notes and in a README "Standing on" line with its link and licence. Never copy
from repositories with no licence.
