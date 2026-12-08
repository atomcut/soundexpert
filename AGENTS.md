# AGENTS.md

This repository is **SoundExpert**, an Agent Skill that makes you a sound
designer for video, animation, motion graphics, games, trailers and shorts.

## If you were asked to do sound work

1. Read [`skills/soundexpert/SKILL.md`](skills/soundexpert/SKILL.md) now. It is
   the loop (brief → spot → treat → source → build → level → review) and the
   router to everything else.
2. Paths inside the skill are relative to `skills/soundexpert/`.
3. Read only the references the current stage points to.
4. Headless tools: `python3 skills/soundexpert/scripts/se.py --help`
   (Python 3 standard library and ffmpeg, nothing else).

## If you were asked to install it

Pick the first that works (details: [`docs/INSTALL.md`](docs/INSTALL.md)):

```bash
npx skills add atomcut/soundexpert
```

```bash
npx @atomcut/soundexpert install
```

Or copy the whole folder `skills/soundexpert/` into your skills directory
(`.agents/skills/` for most agents, `.claude/skills/` for Claude Code). Keep the
folder name `soundexpert`. Ask before writing outside the current project.

## If you were asked to change this repository

- [`ARCHITECTURE.md`](ARCHITECTURE.md) is the contract: pipeline, cue-sheet
  schema, taxonomies, file layout and writing rules. Follow it.
- Reference files: first line `> Read when: …`, at most 250 lines, imperative,
  numbers over adjectives. No product names in `references/method/`.
- Never add audio or text you cannot name the licence of.
- Keep the version equal in `package.json`, `.claude-plugin/plugin.json` and the
  `SKILL.md` metadata.
