# Install SoundExpert

The skill is one folder, [`skills/soundexpert/`](../skills/soundexpert). Every
route below puts that folder where your agent looks for skills.

> Before the first release: the `atomcut/soundexpert` and
> `@atomcut/soundexpert` commands work once the GitHub repository is public and
> the npm package is published.

## Fastest: any agent

```bash
npx skills add atomcut/soundexpert
```

This is the open [`skills` CLI](https://github.com/vercel-labs/skills) (Node
22.20+). It asks which agents to install into. Add `-g` for all projects, or
name agents with `-a claude-code codex cursor`.

Or just tell your agent:

```text
Install the sound design skill from https://github.com/atomcut/soundexpert and use it on this video.
```

## Our installer

```bash
npx @atomcut/soundexpert install
```

Installs into the current project for the agents it finds on your machine.

| Option | Effect |
|---|---|
| `--agent claude,cursor` / `--agent all` | Choose agents |
| `--global` | All projects (your home folder) |
| `--dir <path>` | Another project folder |
| `--dry-run` | Show what would be written |

Re-run to update. It copies over the old files and never deletes yours.

| `--agent` | Project folder | Global folder |
|---|---|---|
| `claude` | `.claude/skills/` | `~/.claude/skills/` |
| `codex` | `.agents/skills/` | `~/.agents/skills/` |
| `cursor` | `.agents/skills/` | `~/.cursor/skills/` |
| `gemini` | `.agents/skills/` | `~/.gemini/skills/` |
| `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` |
| `copilot` | `.agents/skills/` | `~/.copilot/skills/` |
| `windsurf` (Devin Desktop) | `.windsurf/skills/` | `~/.config/devin/skills/` and `~/.codeium/windsurf/skills/` |
| `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` |

## Claude Code

As a plugin, inside Claude Code:

```text
/plugin marketplace add atomcut/soundexpert
```

```text
/plugin install soundexpert@atomcut
```

Or as a plain skill:

```bash
npx @atomcut/soundexpert install --agent claude --global
```

## Claude.ai and the Claude desktop app

1. Build the zip:

```bash
npx @atomcut/soundexpert zip
```

2. Open **Customize → Skills → + → Create skill → Upload a skill**.
3. Choose `soundexpert-skill.zip`. Code execution must be enabled.

## Claude API

Upload once, then pass the returned skill id in `container.skills` with the code
execution tool.

```bash
npx @atomcut/soundexpert zip
```

```bash
curl https://api.anthropic.com/v1/skills \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2026-10-21" \
  -F "files[]=@soundexpert-skill.zip"
```

Check the current
[Skills guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide)
for headers. The API sandbox may not have network access or ffmpeg.

## Codex

```bash
npx @atomcut/soundexpert install --agent codex --global
```

Or ask inside Codex to use `$skill-installer` on
https://github.com/atomcut/soundexpert (installing from other repositories is
supported; OpenAI documents no exact URL syntax).
Type `$soundexpert` to call it.

## Cursor

```bash
npx @atomcut/soundexpert install --agent cursor
```

Cursor reads `.agents/skills/` and `.cursor/skills/` (and `.claude/skills/`).

## Gemini CLI and Antigravity

```bash
gemini skills install https://github.com/atomcut/soundexpert.git --path skills/soundexpert
```

Google replaced Gemini CLI with Antigravity CLI for free and Google One users:

```bash
npx @atomcut/soundexpert install --agent antigravity --global
```

## GitHub Copilot

```bash
npx @atomcut/soundexpert install --agent copilot
```

Commit `.agents/skills/soundexpert/` so teammates and the cloud agent get it.

## Windsurf (Devin Desktop)

```bash
npx @atomcut/soundexpert install --agent windsurf
```

## OpenCode

```bash
npx @atomcut/soundexpert install --agent opencode
```

## ChatGPT

**Business, Enterprise, Edu (skills enabled):** **Plugins → Plugin Directory →
Skills → Add → Upload from your computer**, with the zip from
`npx @atomcut/soundexpert zip`.

**Free, Plus, Pro on the web:** use a Project or a custom GPT.

1. Paste the body of `SKILL.md` into the instructions (the Project's, or the
   GPT's; custom GPT instructions have a character limit and `SKILL.md` fits).
2. Upload the reference files you need as knowledge: `method/` first, then your
   style and `mix/`. Upload limits apply, so do not upload everything.
3. Add one line to the instructions: "Paths such as `references/method/02-spot.md`
   refer to the uploaded file of the same name."

Without a shell it plans and writes the cue sheet; it cannot place or measure
audio.

## Any other agent

Clone and point at the skill:

```bash
git clone https://github.com/atomcut/soundexpert
```

```text
Read soundexpert/skills/soundexpert/SKILL.md and act as the sound designer for this project.
```

## Requirements

The guidance needs nothing. The headless tools (`scripts/se.py`) need Python 3,
ffmpeg and ffprobe.

```bash
npx @atomcut/soundexpert doctor
```

Paths verified against vendor documentation on 2026-12-08. If your agent does
not pick the skill up, check its docs and open an issue.
