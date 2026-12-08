# Discovery plan: search, GitHub, listings

Researched 2026-12-08. No search-volume tool was available: priorities below are
judgement from result pages and GitHub topic counts, not volume data. Nothing
here has been submitted anywhere.

## Target queries

| Priority | Query | Who is there now | Where to answer it |
|---|---|---|---|
| 1 | sound design skill | Small repos and directory pages: winnable | Repo name, H1, description |
| 1 | claude sound effects / claude code sound effects | Blogs and small skills | First paragraph, H2 |
| 1 | AI sound design agent | invideo and other vendors | H1 subtitle |
| 1 | add sound effects to video AI | Vendor pages; hard | H2 with a real before/after video |
| 2 | sound design agent skill / audio SKILL.md | Directories | First paragraph |
| 2 | codex / cursor / copilot sound effects | Thin | Install H3s |
| 2 | LUFS target youtube tiktok broadcast | Many articles | `references/mix/` table, linked from README |
| 2 | ffmpeg loudness normalize, ffmpeg add sound effects | Docs, forums | H2 "No editor? ffmpeg" |
| 3 | game sound design AI, UI sound design agent | Mixed | Styles H2 |
| 3 | foley AI, whoosh / riser / impact sound effects | Libraries | Feature list |
| 3 | remotion / hyperframes / motion graphics sound effects | Fast-growing niche | Adapters H2 |

## Repository description (≤350 characters)

> SoundExpert: the sound design Agent Skill. Turns Claude Code, Codex, Cursor and other AI agents into a sound designer: spot the moments, find or generate SFX, foley, ambience and music, sync to the frame, mix to LUFS. Video, motion graphics, trailers, shorts, games. Any editor or plain ffmpeg.

## 20 GitHub topics

`agent-skills` `agent-skill` `claude-skills` `claude-code` `claude-code-plugin`
`codex` `cursor` `ai-agents` `sound-design` `sound-effects` `sfx` `foley`
`audio-mixing` `lufs` `game-audio` `video-editing` `motion-graphics`
`post-production` `ffmpeg` `remotion`

Crowded topics (`claude-code`, `ai-agents`) give reach; small ones (`foley` 34
repos, `audio-mixing` 84, `lufs` 156, `sfx` 260, `sound-design` 602) are where
this repo can rank near the top.

## README structure

```
# SoundExpert: the sound design skill for AI agents
  one sentence with: Claude Code, Codex, Cursor · sound effects, foley, mixing, LUFS
  [before/after video with sound]            ← the single most important element
  npx skills add atomcut/soundexpert
## Add sound effects to any video with AI
## Install (Claude Code, Codex, Cursor, Gemini, Copilot, ChatGPT)
## How it works: brief, spot, treat, source, build, level, review
## Sound styles: trailer, motion graphics, games, UI, shorts, more
## Mixing to loudness targets (LUFS and true peak)
## Works with your tools (editors, DAWs, game engines, ffmpeg)
## Where sounds come from, and licences
## Benchmark: with and without the skill
## FAQ          ← use the queries above as questions
## Standing on / Contributing / Licence
```

- Name the plugin and repo `soundexpert`; write "SoundExpert" and "sound design
  skill" together early.
- Alt text and file names on images should say what they show.
- Claim only what exists on release day (list only adapters that are written).

## Social preview

- Image 1280×640: **SoundExpert** / "Your AI agent, now a sound designer." /
  a waveform under three frames with hit markers / "Claude Code · Codex · Cursor".
- Open Graph text: "Open-source sound design skill for AI agents: SFX, foley,
  frame-accurate sync and LUFS mixing."
- Launch post: "I taught my coding agent sound design. Sound on." plus the
  before/after clip, then the install line.

## Where to list it (owner submits; no PRs opened)

### Day one, no adoption required

| Target | How |
|---|---|
| [skills.sh](https://skills.sh) | Listing follows installs through `npx skills add`; no PR. Mechanism not documented by Vercel, so confirm after launch |
| Anthropic community plugin directory | Form: claude.ai/directory/manage (alt. clau.de/plugin-directory-submission). PRs to `anthropics/claude-plugins-community` are auto-closed |
| [BehiSecc/awesome-claude-skills](https://github.com/BehiSecc/awesome-claude-skills) | PR, section "Media & Content" |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) | PR; wants a real use case and examples |
| [skillmatic-ai/awesome-agent-skills](https://github.com/skillmatic-ai/awesome-agent-skills) | PR |
| [composio-community/awesome-claude-plugins](https://github.com/composio-community/awesome-claude-plugins), [quemsah/awesome-claude-plugins](https://github.com/quemsah/awesome-claude-plugins) | Check each CONTRIBUTING first |
| [wentianli/awesome-video-editing](https://github.com/wentianli/awesome-video-editing), [landscape82/awesome-sound-design-resources](https://github.com/landscape82/awesome-sound-design-resources) | PR; small but on topic |

### After traction

| Target | Bar |
|---|---|
| [heilcheng/awesome-agent-skills](https://github.com/heilcheng/awesome-agent-skills) | 20+ stars, 14+ days old, PR only |
| [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) | "Social proof"; no commercial funnels, so keep AtomCut promotion low |
| [VoltAgent/awesome-agent-skills](https://github.com/VoltAgent/awesome-agent-skills) | Proven community usage; brand-new skills refused |
| [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) | Issue form, **not** a PR; expects ~100+ stars |
| [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | PR once game adapters exist |
| [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills) | PR |

`punkpeye/awesome-mcp-servers` is for MCP servers only: not eligible.

### Also

Directory sites that index public `SKILL.md` repos (skillsdirectory.com,
claudemarketplaces.com, skillselion.com): check for the listing a week after
launch and submit where there is a form. Communities for the owner to post in,
following each one's rules: r/ClaudeAI, r/ClaudeCode, r/sounddesign (expect
scepticism; lead with craft), r/gamedev (showcase days), Hacker News "Show HN",
the Remotion and HyperFrames communities.
