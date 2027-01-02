# D3: Claude Code

> **Exam weight**: 8% · **Questions**: 24 in the bank

## Overview

This domain is about running Claude Code well and extending it for a team. You decide what it reads at the start of every session, what it may do without asking, and where you run it. Then you pick the right extension for each repeatable workflow, a rule, a skill, a hook, a subagent or a plugin, and package it so others can install it.

> 💡 **Human Angle**: CLAUDE.md is a memo to a colleague; settings.json is the lock on the door.

---

## 3.1 Claude Code Operation

### Key Concept

**Guidance goes in CLAUDE.md, enforcement in settings and hooks, and every surface runs the same engine.**

CLAUDE.md is context that Claude reads and weighs, while permission rules in settings.json are enforced by the tool itself. Where you run Claude Code changes the interface, not the files it reads or the rules it obeys.

**Think of a new hire's desk**: a memo, a lock on the cabinet, a binder of procedures.

![A Claude Code repository with a CLAUDE.md hierarchy, settings.json for enforced permissions, and skills, commands and agents for repeatable work, plus a headless run in CI.](/content/skillup/ccdv/images/ccdv-3-1-claude-code-repo.svg)

### Real use

A platform engineer at Calder Analytics onboards a reporting repository. `/init` drafts CLAUDE.md, a committed settings.json sets permissions, and a headless review step runs in CI. Reviews follow house rules unprompted, whether a teammate works in the terminal or in VS Code.

### How it works

A developer re-explains the test command every morning, and one afternoon Claude edits a generated file nobody wanted touched.

- **Surfaces:** the CLI is the fullest, and scripting and the Agent SDK are CLI-only. Desktop adds a diff viewer and parallel sessions. VS Code and JetBrains give inline diffs inside the editor. Web runs cloud sessions that continue after you disconnect. Mobile starts and monitors cloud sessions, and Remote Control drives a local one. Local sessions in the CLI, Desktop and IDEs read the same settings, CLAUDE.md and `.mcp.json`.
- **CLAUDE.md hierarchy:** files in the working directory and every directory above it load at launch, concatenated from the root down, so the file closest to you is read last. `CLAUDE.local.md` follows `CLAUDE.md`, and managed policy loads first. Subdirectory files load on demand. Keep each under 200 lines.
- **settings.json precedence:** managed, then command line (`--settings`), then project local, shared project and user. Permission rules resolve deny first, then ask, then allow, and arrays such as `allow` merge. Deny rules block in every mode.
- **Permission modes:** `default` (manual) asks before edits and commands, `acceptEdits` approves edits, `plan` explores without editing, `auto` uses a classifier, `dontAsk` denies anything not pre-approved, and `bypassPermissions` skips prompts for isolated containers only. Allow rules have no effect in `bypassPermissions`. The start mode comes from the flag, then `permissions.defaultMode`, then the built-in default.
- **Sessions:** `claude -c` continues the latest session in the directory, and `claude -r` opens the picker. `/clear` starts a fresh conversation, `/compact` summarises the current one, `/rewind` goes back, and `/resume` switches. The terminal restores the session's permission mode on resume.
- **Headless and streaming:** `claude -p` runs once and exits 0 on success, non-zero on failure. `--output-format json` adds session id, usage and cost, and with `--json-schema` a `structured_output` field. `stream-json` with `--verbose --include-partial-messages` emits newline-delimited events. `--bare` skips auto-discovery of hooks, skills, CLAUDE.md and MCP servers, which suits scripts.
- **Built-in commands:** `/init`, `/memory`, `/hooks`, `/usage`, `/status`, `/plugin`, `/agents` and `/review`, alongside those above.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| CLI | Terminal workflows, scripts, remote servers | Less visual than Desktop |
| Desktop or IDE | You want diff review or to stay in the editor | Some CLI-only features missing |
| Web or mobile | Long tasks that need little steering, or work while away | Runs in the cloud, not on your machine |
| `claude -p` headless | CI and scripts | Permissions must be set explicitly |
| `dontAsk` mode | Locked-down CI with a fixed tool list | Anything not pre-approved is denied |
| CLAUDE.md | Every session needs the same conventions | Guidance only; Claude can ignore it |
| settings.json deny rule | An action must be blocked | Literal patterns need testing |

### How to do it

1. Run `/init`, then cut CLAUDE.md to real conventions.
2. Put prohibitions in `.claude/settings.json`.
3. Resume with `claude -c`; `/clear` between tasks.
4. In CI, run `claude -p` with an explicit permission mode and test the exit code.

```bash
cat > .claude/settings.json <<'JSON'
{"permissions": {
  "allow": ["Bash(npm test *)"],
  "deny": ["Bash(git push *)", "Bash(rm *)"]}}
JSON
claude -p "Review this diff against CLAUDE.md" \
  --output-format json --max-turns 5 \
  --permission-mode dontAsk --allowedTools "Bash(git diff *)"
# add --bare when CI must not load CLAUDE.md, hooks or MCP servers
```

### Exam Trap ⚠️

<div class="note-trap">Writing "never run git push" only in CLAUDE.md relies on Claude obeying, so one ignored line ships a push. A deny rule in settings.json blocks it regardless, in every mode.</div>

### Go deeper

- [Run Claude Code programmatically](https://code.claude.com/docs/en/headless)
- [Choose a permission mode](https://code.claude.com/docs/en/permission-modes)

---

## 3.2 Claude Code Customization and Extension

### Key Concept

**Rule for advice, skill for procedure, hook for guarantee, subagent for isolation, plugin for sharing.**

Each extension loads at a different moment and gives a different promise. Rules and skills are instructions Claude weighs. A hook is code that runs every time. A subagent does work in its own context. A plugin bundles the others so a team can install them.

**Think of a kitchen**: a house rule on the wall, a recipe card, a smoke alarm, a sous-chef, and a franchise pack.

![A picker that takes one repeatable workflow need per row to its mechanism: a convention to a Rules file, a reusable procedure to a Skill, a must-run action to a hook, a noisy side task to a subagent, and a setup shared across repositories to a plugin.](/content/skillup/ccdv/images/ccdv-3-2-extension-picker.svg)

### Real use

A team lead at Harlow Payments sees three repos repeat the same release routine. She turns the routine into a skill, the "never touch `migrations/`" rule into a hook, and ships both in one plugin. New repos get the same setup with one install.

### How it works

A team pastes the same 12-step checklist into chat each release, and each person pastes a slightly different version.

- **Rules file:** markdown in `.claude/rules/`, one topic per file. Without a `paths` field it loads at launch like CLAUDE.md. With `paths` it loads only when Claude works on matching files. It is still advice, not enforcement.
- **Skill:** a `SKILL.md` with frontmatter (`name`, `description`) and instructions. The description sits in context so Claude can decide when to load it. The body loads on use, or when you type `/skill-name`. `disable-model-invocation: true` stops Claude invoking it on its own, and `context: fork` runs it in a subagent.
- **Slash command:** files in `.claude/commands/` still work, and commands are merged into skills. A skill wins a same-name clash. Convert a command to a skill when it needs supporting files.
- **Hook:** configured in settings, it runs on every matching event. Use it when the action must happen or must be blocked, not merely suggested.
- **Subagent:** a markdown file in `.claude/agents/` with `description`, `tools` and `model`. It runs in its own context window and returns a summary. Project agents beat user agents, which beat plugin agents.
- **Plugin:** a directory with `.claude-plugin/plugin.json` (name, optional version and dependencies) beside `skills/`, `agents/`, `hooks/hooks.json` and `.mcp.json`. Plugin skills are namespaced, `/plugin-name:skill`.
- **Distribution:** a marketplace is a repository with `.claude-plugin/marketplace.json` listing plugins and a `source` for each. Users add it once, then install `plugin@marketplace`. Pin a git source to a `ref` or `sha`. A plugin's skill names and descriptions sit in context on every turn, and what it runs, it runs as you, so review before installing.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Rules file | A convention applies always, or to certain paths | Advice only |
| Skill | A multi-step procedure is needed sometimes | Claude must choose it, or you type it |
| Hook | An action must always happen or be blocked | Code to write and test |
| Subagent | A side task would flood the main context | Shares less detail with the main thread |
| Plugin | Several repos or teams need the same setup | Versioning, trust and update burden |
| Slash command file | You already have one | Prefer a skill for anything new |

### How to do it

1. Name the need: advice, procedure, guarantee, isolation or sharing.
2. Author the smallest file that does it, and test it in one repo.
3. Move it into a plugin directory when a second repo needs it.
4. Add it to a marketplace with a `source`, and run `claude plugin validate`.
5. Test with `--plugin-dir` before you share, then tag a version.

```markdown
---
name: release-notes
description: Draft release notes from merged PRs. Use when asked for a changelog or release summary.
disable-model-invocation: true
---
1. List the PRs merged since the last tag.
2. Group them as features, fixes and chores.
3. Draft notes in plain language.
```

```json
{"name": "team-tools", "owner": {"name": "Platform team"},
 "plugins": [{"name": "release-kit", "source": "./plugins/release-kit"}]}
```

### Exam Trap ⚠️

<div class="note-trap">Choosing a skill or a Rules file for something that must always happen leaves it to Claude's judgement. Only a hook guarantees it.</div>

### Go deeper

- [Extend Claude Code with skills](https://code.claude.com/docs/en/skills)
- [Create a plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces)

---

## Deep Dive: Making Claude Code Click

### 1. The connective narrative

Everything in this domain answers three questions: what does Claude Code read, what may it do, and how do you share a good setup? Reading is shaped by CLAUDE.md, rules and skill descriptions. Doing is bounded by permission rules, modes and hooks. Sharing is done with plugins.

Keep reading and doing apart. Reading is persuasion, so it suits conventions and context. Doing is enforcement, so it suits anything with a cost when it goes wrong. Skills and subagents sit between: they load only when needed, which keeps the always-on context small. The surface you run on changes the interface, never these rules.

### 2. Worked scenario

> **Scenario.** Thistle Games QA runs a 40-person test team across three repositories. A generated localisation bundle kept getting hand-edited.
>
> 1. **Where to record the test command.** Options: the team wiki, each tester's prompt, or the shared CLAUDE.md. They chose CLAUDE.md at 60 lines, because it loads every session without anyone remembering it.
> 2. **How to protect the bundle.** A CLAUDE.md warning was cheap but only guidance. They added a deny rule in settings.json, because a mistake there cost half a day of regeneration. The deny rule holds in every permission mode.
> 3. **The 12-step release checklist.** Paste it into CLAUDE.md or make it a skill? A skill, so only its one-line description loads until a tester runs it.
> 4. **Sharing it.** Two more repos wanted the same skill and deny rule. They packaged the skill and a hook in a plugin, listed it in a marketplace, and pinned it to a tag. Nightly CI runs `claude -p --bare` with explicit flags, so it does not inherit anyone's local setup.
>
> **What happened:** hand edits fell from about five a week to zero, and sessions started with 60 lines of context instead of 200.

### 3. Memory aid

- Is it advice? A CLAUDE.md line or a Rules file.
- Is it a hard limit? A deny rule in settings.json, or a hook.
- Is it occasional? A skill, or a subagent for isolation.
- Is it wanted in several repos? A plugin in a marketplace.
- Is it unattended? `claude -p`, an explicit permission mode, and a check of the exit code.
- Is the task finished? `/clear` before the next one.

### 4. Exam strategy for this domain

Ask whether the scenario needs persuasion or enforcement before reading the options. Treat CLAUDE.md as the answer for shared conventions and a deny rule or hook for blocking. Check precedence order: managed beats command line, then local, shared project and user. Remember that slash command files still work but skills cover them.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Team conventions every session | CLAUDE.md in the project root, under about 200 lines |
| Personal notes for one repo | `CLAUDE.local.md`, kept out of git |
| Convention for one part of the codebase | Path-scoped file in `.claude/rules/` |
| An action must never happen | Deny rule or blocking hook |
| Rare, multi-step procedure | Skill; only its description loads until used |
| Existing `.claude/commands/` file | Still works; a same-name skill wins |
| Noisy side task | Subagent in `.claude/agents/` |
| Same setup in several repos | Plugin with `.claude-plugin/plugin.json`, shared via a marketplace |
| Unrelated task next | `/clear`; use `/compact` to keep a long one going |
| Run in CI | `claude -p` with `--output-format json`, an explicit permission mode, optionally `--bare` |
| Need to review in an editor | VS Code or JetBrains; same settings and CLAUDE.md as the CLI |
