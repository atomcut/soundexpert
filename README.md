<p align="center">
  <img src="docs/images/hero.png" alt="SoundExpert, the sound design skill for AI agents: a ball hitting the floor with a waveform rising from the point of contact" width="100%">
</p>

<h1 align="center">SoundExpert: the sound design skill for AI agents</h1>

<p align="center">
  Turn Claude Code, Codex, Cursor, Gemini, Copilot or any AI agent into a sound designer.<br>
  It spots the moments, finds or generates the sound effects, syncs them to the frame and mixes to LUFS.
</p>

<p align="center">
  <a href="https://github.com/atomcut/soundexpert/stargazers"><img src="docs/images/button-star.png" alt="Star SoundExpert on GitHub" height="48"></a>
  &nbsp;
  <a href="https://github.com/sponsors/novincode"><img src="docs/images/button-sponsor.png" alt="Sponsor SoundExpert" height="48"></a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-FFB547?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills standard" src="https://img.shields.io/badge/Agent%20Skills-standard-F4F1EA?style=flat-square"></a>
  <img alt="Works with Claude Code, Codex, Cursor" src="https://img.shields.io/badge/works%20with-Claude%20Code%20·%20Codex%20·%20Cursor%20·%20Gemini-8A8794?style=flat-square">
</p>

```bash
npx skills add atomcut/soundexpert
```

---

## Add sound effects to any video with AI

Agents are good at picture and bad at sound. They put a blip on every
keyframe, pick the first search result, ignore the frame the eye locks on and
never measure loudness. SoundExpert gives them the method a professional sound
designer uses, from film theory and psychoacoustics to loudness targets per
platform. It also includes tools to measure what the agent made.

[![The same clip and the same prompt, with and without SoundExpert. Sound on.](docs/images/with-without.png)](docs/media/with-vs-without-cartoon-bounce.mp4)

<sub>Same model, same clip, same prompt. Left without the skill, right with it. Click for the video, sound on. Rerun it yourself with <a href="evals/">the benchmark</a>.</sub>

**What it covers**

- **Spotting.** Finds every moment on screen and measures it to the frame: contact, apex, first visible frame. Gives each one a weight, so only the moments that matter get a sound.
- **Treatment.** Gives each hero moment three or more ideas (literal, hyperreal, cartoon, musical, abstract, anticipation, silence and more), then picks one with a reason.
- **Sourcing.** Searches with the industry's UCS vocabulary across Freesound, Sonniss, Zapsplat, Pixabay and the paid libraries. Has prompt recipes for ElevenLabs, Stable Audio, AudioCraft, MMAudio, Firefly and more. Every sound carries its licence.
- **Building.** Layers each sound as transient, body, tail and sweetener. Places it by its sync point, not its file start. Varies every repeat.
- **Leveling.** Sets bus levels, relative levels between roles, ducking under dialogue, and loudness to each platform's target with true-peak limiting. Measures the result instead of guessing.
- **Review.** Runs a checklist for sync, density, masking, clicks, repetition, phone speakers and licences, then fixes what it finds.
- **Learning.** Keeps a short taste profile you can read and edit. The agent learns what you keep and reject, and your method can become a style of its own.

## Install

| Agent | Command |
|---|---|
| Any agent ([skills CLI](https://skills.sh)) | `npx skills add atomcut/soundexpert` |
| Claude Code (plugin) | `/plugin marketplace add atomcut/soundexpert` then `/plugin install soundexpert@atomcut` |
| Claude Code, Codex, Cursor, Gemini CLI, Copilot, Windsurf, OpenCode | `npx @atomcut/soundexpert install --agent all` |
| Claude.ai and Claude desktop | `npx @atomcut/soundexpert zip` and upload it in Customize → Skills |
| ChatGPT or any chat | Give it this repository's URL and say "use the SoundExpert skill" |

Every route, with paths, is in [docs/INSTALL.md](docs/INSTALL.md).
Requirements: Python 3.9+ and ffmpeg for the measuring tools (`npx @atomcut/soundexpert doctor` checks both).

Then just ask:

> Sound-design this clip. Cartoon style, for YouTube Shorts.

## How it works: brief, spot, treat, source, build, level, review

<p align="center"><img src="docs/images/pipeline.png" alt="The SoundExpert pipeline: brief, spot, treat, source, build, level, review, with a learning loop from review back to brief" width="100%"></p>

Every stage reads and writes one **cue sheet**
([schema](skills/soundexpert/schemas/cue-sheet.schema.json)). It lists the
moments on screen, the cues placed on them, their sources and licences, their
levels and their status. Because the design lives in one JSON file, the same
plan can be applied in AtomCut, DaVinci Resolve, Premiere, a game engine or
plain ffmpeg, and re-run without losing work.

<p align="center"><img src="docs/images/spotting.png" alt="Spotting: markers drop from picture frames onto the sound track, bigger markers for more important moments" width="49%"> <img src="docs/images/layers.png" alt="One designed impact sound split into transient, body, tail and sweetener layers aligned on a sync line" width="49%"></p>

The skill is a tree, so an agent reads only what the current step needs:
[`SKILL.md`](skills/soundexpert/SKILL.md) is about 100 lines and routes to
[method](skills/soundexpert/references/method/),
[craft](skills/soundexpert/references/craft/),
[styles](skills/soundexpert/references/styles/),
[sources](skills/soundexpert/references/sources/),
[mix](skills/soundexpert/references/mix/) and
[adapters](skills/soundexpert/references/adapters/). The design decisions are in
[ARCHITECTURE.md](ARCHITECTURE.md).

## Sound design styles: trailers, motion graphics, games, UI, cartoons, shorts

<p align="center"><img src="docs/images/styles-map.png" alt="A map of sound design styles drawn as constellations" width="70%"></p>

There are 22 styles, each with its own density, realism, sync rules, palette,
signature moves and mistakes to avoid:
motion graphics, corporate explainer, lo-fi minimal, UI and product, cinematic
trailer, cinematic drama, horror and tension, sci-fi, fantasy, cartoon classic,
cartoon modern, anime, kids, comedy and memes, social shorts, sports hype,
product commercial, music video, documentary and nature, ASMR and hyperreal,
arcade games and adaptive game audio. See the
[style registry](skills/soundexpert/references/styles/README.md).

## Mixing to loudness targets (LUFS and true peak)

One table of [loudness targets](skills/soundexpert/references/mix/loudness-targets.md)
covers YouTube, TikTok, Instagram, Spotify, Apple, podcasts, EBU R128 and ATSC
A/85 broadcast, Netflix, cinema, consoles, handhelds and mobile games. Each
target is sourced and measured to ITU-R BS.1770. Leveling, EQ masking,
ducking, dynamics, stereo and delivery each have their own page in
[`references/mix/`](skills/soundexpert/references/mix/).

## Works with your tools

| Tool | Adapter |
|---|---|
| No editor at all | [ffmpeg](skills/soundexpert/references/adapters/ffmpeg.md) via `se.py mix` |
| AtomCut | [atomcut](skills/soundexpert/references/adapters/atomcut.md): applies a whole cue sheet in one step |
| DaVinci Resolve, Premiere, Avid | [OpenTimelineIO](skills/soundexpert/references/adapters/otio.md), [Resolve](skills/soundexpert/references/adapters/davinci-resolve.md), [Premiere](skills/soundexpert/references/adapters/premiere.md) |
| After Effects, Final Cut, CapCut, Remotion | [after-effects](skills/soundexpert/references/adapters/after-effects.md), [final-cut](skills/soundexpert/references/adapters/final-cut.md), [capcut](skills/soundexpert/references/adapters/capcut.md), [remotion](skills/soundexpert/references/adapters/remotion.md) |
| Unity, Unreal, Godot, FMOD, Wwise | [unity](skills/soundexpert/references/adapters/unity.md), [unreal](skills/soundexpert/references/adapters/unreal.md), [godot](skills/soundexpert/references/adapters/godot.md), [fmod](skills/soundexpert/references/adapters/fmod.md), [wwise](skills/soundexpert/references/adapters/wwise.md) |

### The headless tools

`skills/soundexpert/scripts/se.py` uses only the Python standard library plus ffmpeg:

```bash
python3 se.py hits clip.mp4          # candidate moments from cuts and motion peaks
python3 se.py onsets boom.wav        # where the transient sits, for the sync point
python3 se.py loudness mix.wav       # integrated LUFS, LRA, true peak
python3 se.py validate cues.json     # schema and invariants
python3 se.py mix cues.json -o mix.wav --mux final.mp4   # render, mux, verify
```

## Where sounds come from, and licences

[Libraries](skills/soundexpert/references/sources/libraries.md) compares
every major free and paid sound effects source by licence, commercial use,
attribution and API.
[Generators](skills/soundexpert/references/sources/generators/README.md) gives
prompt recipes per tool and per role (impact, whoosh, UI, ambience, foley,
riser, stinger). [Search vocabulary](skills/soundexpert/references/sources/search-vocabulary.md)
uses UCS categories and words that make searches hit.
[Licensing](skills/soundexpert/references/sources/licensing.md) gives decision
rules for YouTube Content ID, client work and attribution.

## It learns how you work

<p align="center"><img src="docs/images/learning.png" alt="A designer's notebook of waveform sketches, some kept and some crossed out" width="70%"></p>

After every piece, the agent notes what you kept and what you rejected, with
evidence, in a short profile (`~/.soundexpert/profile.md`, or per project). It
reads that profile before the next job. When your taste is consistent, the
profile can become a style file, so your method becomes one anyone can use.
See [learning](skills/soundexpert/references/learn/learning.md).

## Benchmark: with and without the skill

[`evals/`](evals/) has eight self-generated test clips with exact
ground-truth moments, a blind A/B protocol, a rubric, and objective scores
from `se.py`: sync error, loudness error, cue density and licence
completeness. Run it on your own model and open a PR with the table.

## FAQ

**Can Claude add sound effects to a video?** Yes. With SoundExpert installed,
Claude Code finds the moments, sources or generates the sounds, places them on
the frame and renders the mix with ffmpeg, or drives your editor through its adapter.

**Does it generate sounds or find them?** Both. It decides per cue: search
licensed libraries first when the sound is real-world, and generate when the
sound is designed or the library has nothing that fits.

**What loudness should a YouTube or TikTok video be?** See the
[targets table](skills/soundexpert/references/mix/loudness-targets.md). The
skill measures integrated LUFS and true peak before it calls the job done.

**Is it only for Claude?** No. It follows the open
[Agent Skills](https://agentskills.io) standard and installs into Codex,
Cursor, Gemini CLI, Copilot, Windsurf and OpenCode. Any chat can read it from
this repository.

**Is it free?** Yes, MIT licensed. If it saves you a day,
[star it](https://github.com/atomcut/soundexpert/stargazers) or
[sponsor the work](https://github.com/sponsors/novincode).

## Built on

The research behind every rule, with sources, is in [`research/`](research/):
[craft](research/craft.md) (Chion, Murch, Thom, perception and sync science),
[sources](research/sources.md), [mix](research/mix.md) (ITU, EBU, AES and
platform specs) and [prior art](research/prior-art.md), which credits the
skills that came before.

## Contributing

Add a style, a generator recipe or an adapter: each is one file from a template
in [`schemas/`](skills/soundexpert/schemas/). Read [ARCHITECTURE.md](ARCHITECTURE.md)
and [AGENTS.md](AGENTS.md) first. Promoted personal styles are welcome.

---

<p align="center">
  Made by the <a href="https://atomcut.net">AtomCut</a> team. SoundExpert works in any tool, and best in AtomCut.<br>
  <a href="https://github.com/atomcut/soundexpert/stargazers">Star</a> · <a href="https://github.com/sponsors/novincode">Sponsor</a> · MIT
</p>
