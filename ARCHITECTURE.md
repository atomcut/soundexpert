# How SoundExpert thinks

SoundExpert is an Agent Skill that makes any AI agent a working sound designer:
it watches the picture, finds the moments, decides what each one should sound
like, finds or generates the sounds, places them on the frame, levels the mix to
a measured target and checks its own work. It works in any tool (an editor, a
DAW, a game engine, plain ffmpeg) and with any agent that can read files.

This file is the contract every contributor (human or agent) builds against.

## One pipeline, seven stages

```
BRIEF → SPOT → TREAT → SOURCE → BUILD → LEVEL → REVIEW
  ↑                                                │
  └────────────── LEARN (the user's taste) ◄───────┘
```

| Stage  | Question it answers                                   | File                               |
|--------|-------------------------------------------------------|------------------------------------|
| Brief  | What is this piece, for whom, where will it play?     | `references/method/01-brief.md`    |
| Spot   | Where are the moments, and how much does each matter? | `references/method/02-spot.md`     |
| Treat  | What could each moment sound like? Pick one.          | `references/method/03-treat.md`    |
| Source | Find it or generate it — where, with what words?      | `references/method/04-source.md`   |
| Build  | Layer, sync to the frame, vary, name, organise.       | `references/method/05-build.md`    |
| Level  | Gain staging, ducking, loudness to a measured target. | `references/method/06-level.md`    |
| Review | Listen like a stranger. Measure. Fix. Repeat.         | `references/method/07-review.md`   |
| Learn  | What did this user keep, reject, ask for?             | `references/learn/learning.md`     |

Everything else in `references/` is depth a stage links to — read only when the
stage needs it.

## The one data contract: the cue sheet

Every stage reads and writes one JSON document:
`skills/soundexpert/schemas/cue-sheet.schema.json`. Spotting writes
`moments`, treating and sourcing write `cues`, building fills `file` and
placement, leveling fills `gain_db` and buses, review flips `status`. Adapters
turn a cue sheet into a real timeline (AtomCut, Resolve, Premiere, ffmpeg…).

Rules of the contract:

- **Derive, don't store.** A cue's absolute time is derived:
  `moment.t + anchor.offset_ms − sync_point_s`. Never store it twice.
- **Sync point.** Every sound has one instant that must land on the frame (an
  impact's transient, a whoosh's peak, a riser's top). `sync_point_s` is where
  that instant sits inside the file. Placement aligns *that*, not the file start.
- **Stable ids.** `m*` for moments, `c*` for cues, buses by name. Adapters and
  re-runs key on ids; never renumber.
- **Status is the workflow.** `planned → sourced → placed → leveled → approved`.

## Taxonomies (shared vocabulary — extend, never fork)

**Moment kinds** (what happened on screen): `cut`, `appear`, `disappear`,
`impact`, `mechanism` (one action of several contacts: reload, latch, machine
cycle), `move`, `transform`, `text`, `ui`, `beat` (story turn, reveal,
punchline), `rhythm` (music beat), `place` (location or time change), `speech`,
`silence` (an intentional drop). One list, in the schema enum.

**Weight** (hierarchy): `1` hero (one or two per scene), `2` support, `3`
texture. A style decides how many weight-3 moments get a sound at all.

**Roles** (what a cue does): `hard-fx`, `foley`, `ambience`, `ui`, `whoosh`,
`riser`, `impact`, `stinger`, `design`, `music`, `dialogue`. Buses group roles:
`dx`, `music`, `sfx`, `amb`.

**Layers** (anatomy of one designed sound): `transient` (the click that sells
sync), `body` (the weight), `tail` (space and decay), `sweetener` (character).

**Search vocabulary**: the Universal Category System (UCS) — the industry
standard used by Soundly, BaseHead, Soundminer and most libraries. We adopt it;
we do not invent categories.

**Families** are the physics of one kind of sound — what excites it, what
resonates, at what rates and decays: `mechanisms`, `firearms-handling`,
`industrial`, `tools-satisfying`, `impacts`, `whoosh`, `wind`,
`ui-interaction`, `desktop-gestures`, `liquids`, `fire`, `electricity`,
`vehicles`, `footsteps-cloth`, `creatures-vocals`. One file each in
`references/families/`; a cue names its family in `cue.family`. Styles set
the dials of a whole piece; families are reused across styles.

**Styles** are a registry: one file per style in `references/styles/`, all
from `schemas/style.template.md`, each with a stable `id`. A user's learned
taste can be promoted into a new style file — a personal method becomes a
method anyone can use.

## Headless tools

`scripts/se.py` — Python 3 standard library + ffmpeg/ffprobe, nothing else.
One CLI, subcommands:

| Command      | Does                                                                    |
|--------------|-------------------------------------------------------------------------|
| `hits`       | Proposes moments from a video: cuts, motion-energy peaks → `moments[]`. |
| `onsets`     | Transients in an audio file (to find `sync_point_s`).                   |
| `loudness`   | Integrated LUFS, LRA, true peak (BS.1770 via ffmpeg `ebur128`).         |
| `validate`   | Checks a cue sheet against the schema and its invariants.               |
| `mix`        | Renders a cue sheet to a WAV (and muxes onto the video) with ffmpeg.    |
| `synth`      | Physically-modelled sounds (modal bodies, contact, friction, turbulence) with exact sync points; pure Python, in `scripts/synth.py`. |

`mix` makes the skill useful with no editor at all.

## Learning

The agent keeps a short, human-readable taste profile
(`schemas/profile.template.md`): global `~/.soundexpert/profile.md`, project
`./.soundexpert/profile.md` (project wins). It reads it at Brief, appends
evidence-backed observations after the user reacts, never more than ~80 lines.
When a profile is coherent, it can be promoted to `references/styles/<handle>.md`.
Inside an app with its own agent memory (AtomCut), the profile lives there.

## Repository layout and owners

```
skills/soundexpert/
  SKILL.md                  the loop + router            (orchestrator)
  references/method/        01,02,03,05 → craft lane · 04 → sources lane · 06,07 → mix lane
  references/craft/         theory, perception, sync, satisfying  (craft lane)
  references/styles/        the style registry                    (craft lane)
  references/families/      physics of sound families             (craft lane)
  references/sources/       libraries, generators/, vocabulary, licensing, organising (sources lane)
  references/mix/           loudness, leveling, masking, ducking, delivery (mix lane)
  references/adapters/      atomcut.md (atomcut lane) · ffmpeg.md (mix lane) · others (sources lane)
  references/learn/         learning.md                           (atomcut lane)
  schemas/                  cue sheet, style + profile templates  (orchestrator)
  scripts/se.py + tests     (mix lane) · scripts/synth.py (craft lane: physics models)
research/                   one notes file per lane, with sources (each lane)
evals/                      with vs without benchmark             (mix lane)
distribution: AGENTS.md, .claude-plugin/, package.json, bin/, docs/INSTALL.md (distribution lane)
README.md, docs/images/     (editor, last)
```

## Writing rules for skill files

- An agent reads these mid-task. Imperative, dense, numbers over adjectives.
- First line of every reference: `> Read when: …` (one line).
- ≤ 250 lines per file. Split rather than grow.
- Name no product in the method files; tool specifics live in `adapters/` and
  `sources/generators/`.
- Claims about perception, loudness or standards carry a short source at the
  end of the file; long evidence goes in `research/`.
- No filler, no motivational prose, no "it's important to note".
