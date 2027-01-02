# D1: Agents and Workflows

> **Exam weight**: 17% · **Questions**: 46 in the bank

## Overview

This domain is about choosing the least autonomy that works, building it with control, and reading a trace to see what is missing when it misbehaves. You pick a fixed workflow, one agent or a supervisor with subagents. You pick who runs it. You put rules in code that runs every time. Then you learn to name the missing pattern when an agent goes wrong.

> 💡 **Human Angle**: An agent is a workflow that was allowed to improvise. Allow it only where the job needs improvising.

---

## 1.1 Architecture and Runtime Selection

### Key Concept

**Choose the least autonomy that meets the requirements, then decide who runs it.**

A workflow runs predefined code paths around model calls. An agent lets the model choose the next step from what its tools return. That freedom costs tokens and lets errors compound, so the requirements must ask for it: unpredictable steps, tolerable mistakes and no step that must run exactly the same way every time.

**Think of a recipe versus a chef**: a recipe is right until the ingredients vary.

![A decision chain for a freight-exception handler: if the steps can be listed in advance use a fixed workflow, if the path depends on tool results use an agent loop, and add a supervisor with subagents only when one context cannot hold the work.](/content/skillup/ccdv/images/ccdv-1-1-workflow-vs-agent.svg)

### Real use

An operations engineer at Orrin Freight handles shipment exceptions: damage, delay and customs holds. Each needs the same three steps: classify, apply policy, draft the notice with an audit entry. The auditors want that entry every time, so she builds a fixed workflow and writes the entry in code.

### How it works

An open-ended agent given that fixed three-step job loops on extra lookups, burns tokens and sometimes skips the audit step.

- **Five questions:** how predictable the steps are, what a wrong step costs (error tolerance), which steps an audit needs to run and be logged every time, your latency and cost budget, and how much flexibility the job needs. A must-run, must-log step belongs in code or a hook, never in the model's discretion.
- **Decomposition:** start with a single call, then a chain, route or parallel split in ordinary code. Move to an agent loop only when the path depends on results. A supervisor (the orchestrator) delegates to subagents, helper agents it starts, for context isolation, parallel independent work and specialised tools. Each returns a summary.
- **A hierarchy has a price:** Anthropic's multi-agent research system used about 15 times the tokens of a chat, against about 4 for a single agent. Each hand-off is another place to fail.
- **Self-hosted harness:** you run the loop (the Agent SDK in your process, or your own loop), the sandbox, the state and the uptime.
- **Claude Managed Agents (beta):** Anthropic runs the harness. The environment is either a cloud sandbox (a fresh container per session, run by Anthropic) or a self-hosted sandbox, where a worker on your machines runs the bash and file tools. Claude still runs on Anthropic's side, so conversation history and tool results reach Anthropic either way, and web search and fetch run there too. Session transcripts persist until you delete them.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Fixed workflow (chain, route, parallel) | Steps are known, mistakes costly, audit needs fixed steps | Rigid on unexpected cases |
| Single agent loop | Path depends on tool results and errors are tolerable | Higher cost, errors compound |
| Supervisor with subagents | Work is broad and exceeds one context | Most tokens, most failure points |
| Self-hosted harness | You must control the loop, its limits and where it runs | You operate and monitor it |
| Managed Agents, cloud sandbox | Long or async work and nothing must run on your hosts | Beta; you give up runtime control |
| Managed Agents, self-hosted sandbox | Tools must touch files or internal services inside your network | You harden and run the worker; history and tool results still go to Anthropic |

### How to do it

1. List the steps; if you can, write them as code.
2. Use a small, fast model to classify.
3. Keep must-run steps, such as the audit entry, in code.
4. Promote a step to an agent only after the workflow fails on real cases.
5. Then pick the runtime by who must control the loop and where tools must run.

```python
import anthropic
client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

def ask(model, prompt):
    msg = client.messages.create(model=model, max_tokens=400,
                                 messages=[{"role": "user", "content": prompt}])
    return msg.content[0].text

def handle(report):
    kind = ask("claude-haiku-5-5", f"One word: damage, delay or customs?\n{report}").strip().lower()
    policy = {"damage": "claims", "delay": "rebooking", "customs": "broker"}.get(kind, "manual")
    notice = ask("claude-sonnet-5-6", f"Draft a customer notice using the {policy} policy.\n{report}")
    write_audit_entry(report, kind, policy)  # plain code: runs every time
    return notice
```

### Exam Trap ⚠️

<div class="note-trap">Building a multi-agent hierarchy for a job a fixed chain already handles adds token cost and failure points without adding capability. A self-hosted sandbox also does not keep everything in your network, because conversation history and tool results still reach Anthropic.</div>

### Go deeper

- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Choosing an agent environment](https://platform.claude.com/docs/en/managed-agents/choosing-an-environment)

---

## 1.2 Agent SDK Construction and Hooks

### Key Concept

**Put every must-hold rule in a hook the harness runs, not in a prompt the model reads.**

The Claude Agent SDK gives you Claude Code's loop, built-in tools, permissions, sessions and hooks as a library for Python or TypeScript. A custom loop on the Messages API gives total control, but you write the limits. Either way the loop needs a turn cap and a stop condition.

**Think of a turnstile versus a sign**: the sign asks people not to enter, the turnstile stops them.

![An agent harness for a returns assistant with a turn cap and a hook that blocks refunds over the cap, shown beside self-hosted and Anthropic-hosted deployment, where the difference is who runs the loop and the sandbox.](/content/skillup/ccdv/images/ccdv-1-2-agent-construction.svg)

![A hook configuration that blocks a force push before the tool runs, beside a post-action hook that can only react after the damage is done.](/content/skillup/ccdv/images/ccdv-7-3-hook-block.svg)

### Real use

A platform engineer at Fernwick Retail builds a returns agent that looks up orders and issues refunds. She uses the Agent SDK, caps the turns, and enforces the refund limit in a PreToolUse hook. A refund of 250 never reaches the payment tool, whatever the customer writes.

### How it works

A hand-written loop with no turn cap keeps calling tools after the model is stuck, and runs hundreds of calls overnight.

- **SDK versus custom loop:** the SDK embeds Claude Code's agent in your process. A custom loop sends messages and tools, runs each requested tool, returns a `tool_result` carrying the request id, and repeats until the stop reason is not `tool_use`. Set a maximum number of turns and a spend budget. In the SDK, hitting the turn cap ends the run with an error result and no final answer, so handle it. Hooks may not fire once the cap is hit.
- **Hook anatomy:** an event (`PreToolUse`, `PostToolUse`, `Stop`, `SubagentStart` and more), a matcher and a callback. A `PreToolUse` callback returns `permissionDecision` of `deny`, `ask`, `allow` or `defer`, or `{}` for no opinion. When several hooks disagree, deny beats defer, ask and allow.
- **Only `PreToolUse` prevents:** `PostToolUse` runs after the tool, so it can log or add context, not undo. Async hooks cannot block either.
- **Matchers match tool names, not paths:** a `Write|Edit` matcher never sees a Bash command that writes the same file. Check `tool_input` inside the callback and cover every route.
- **A crashing guard fails open:** on most events, if your callback throws, or returns nothing, the action goes ahead with a warning. Set `on_failure="block"` (`onFailure: "block"` in TypeScript) on a guard so that failure blocks.
- **Command hooks in Claude Code settings:** a script reads JSON on stdin and exits 2 to block, with stderr as the reason. Exit 0 allows, and any other code does not block.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Agent SDK | You want Claude Code's loop, tools and hooks in your app | Less control of loop internals |
| Custom loop | You need control of every step | You write limits, retries and tracing |
| PreToolUse hook | A rule must hold even under adversarial input | Code to write and test; matchers must cover every route |
| Prompt rule | You guide normal behaviour | Advisory only; one bad turn can break it |
| PostToolUse hook | You audit or add context after the tool ran | Cannot undo the action |

### How to do it

1. Choose the loop owner, then set a turn cap and budget before the first run.
2. Write each must-hold rule as a PreToolUse hook that denies.
3. Mark the guard `on_failure="block"`.
4. Test that the hook blocks, including the route through Bash, then test the cap.

```python
import anthropic
client = anthropic.Anthropic()

def run(messages, tools, run_tool):  # custom loop with a turn cap
    for _ in range(8):
        resp = client.messages.create(model="claude-sonnet-5-6", max_tokens=1024,
                                      tools=tools, messages=messages)
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            return resp
        results = [{"type": "tool_result", "tool_use_id": b.id, "content": run_tool(b.name, b.input)}
                   for b in resp.content if b.type == "tool_use"]
        messages.append({"role": "user", "content": results})
    raise RuntimeError("turn cap")
```

```python
from claude_agent_sdk import HookMatcher

async def cap_refund(input_data, tool_use_id, context):
    if input_data["tool_input"].get("amount", 0) > 100:
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": "Refunds over 100 need a human."}}
    return {}  # no opinion: normal permissions apply

hooks = {"PreToolUse": [HookMatcher(matcher="mcp__returns__issue_refund",
                                    hooks=[cap_refund], on_failure="block")]}
# pass hooks=hooks in ClaudeAgentOptions, with max_turns=20
```

### Exam Trap ⚠️

<div class="note-trap">Writing a hard business rule only in the system prompt leaves it to the model's judgement, so one bad turn breaks it. A guard hook without `on_failure="block"` that crashes lets the action through.</div>

### Go deeper

- [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)
- [SDK hooks](https://code.claude.com/docs/en/agent-sdk/hooks)

---

## 1.3 Agent Pattern Diagnosis

### Key Concept

**Read the trace for what the agent did next, name the missing pattern, then apply that pattern.**

Most agent failures are one of four missing patterns: the loop has no proper end, a subtask is not isolated, notes do not survive, or the context window is full of stale material. The symptom in the trace tells you which.

**Think of a doctor reading a chart**: the fix depends on the diagnosis, not on how bad it looks.

![A five-step tool-use trace for a ticket-triage assistant: the model requests a tool, the harness runs it and returns the result, the loop repeats until the final answer, with a memory note saved and an old result pruned.](/content/skillup/ccdv/images/ccdv-1-3-tool-loop-trace.svg)

### Real use

A developer at Quarry Lane Software gets a ticket-triage assistant that sometimes returns half an answer. She reads three traces, spots a `pause_turn` stop reason that the loop treats as the end, and fixes the loop to send the reply back and continue. The half answers stop.

### How it works

A team swaps models three times to cure an agent that repeats the same search, when the loop never checks what the last result added.

- **Read the first wrong step:** list each turn's request, result and next action. The first place where the behaviour changes is the defect, not the last line.
- **Loop termination:** the loop should end on the stop reason, not on a guess. `end_turn` is a finished answer, `tool_use` means run the tool, `pause_turn` means a server-tool loop paused and the reply should be sent back, and `max_tokens` means the answer was cut off. Treating anything other than `tool_use` as "done" returns half an answer. The same call repeated with the same arguments means there is no stop condition or the result adds nothing.
- **Subagent isolation:** a side task whose output floods the main context, or two jobs that cross-contaminate, should run in a fresh subagent context and return a summary.
- **Memory:** in-context history is lost on a reset. Durable notes go to an external store or files. The API also has a memory tool for this.
- **Context-window management:** accuracy drops and cost climbs as stale tool results pile up. Clear old results or compact the history (see 6.1).
- **Frameworks are not a pattern:** swapping one changes who writes the loop, not what the loop lacks.

### Choose when

| Symptom in the trace | Missing pattern | Fix |
|---|---|---|
| Same tool and arguments repeat, or the run hits the cap with no answer | Loop termination | Branch on `stop_reason`, add a stop condition, handle the cap |
| Reply ends abruptly, stop reason is `pause_turn` or `max_tokens` | Loop termination | Send the content back to continue, or raise `max_tokens` |
| A big search result buries the task; later steps ignore the goal | Subagent isolation | Delegate the search, take back a summary |
| The agent redoes work or forgets decisions after a reset | Memory | Write notes to a store outside the message list |
| Quality and speed fall as the run grows | Context-window management | Prune old tool results or compact |

### How to do it

1. Log every request, result, stop reason and token count.
2. Find the first wrong step in order.
3. Name the pattern from the table above.
4. Make the smallest fix, then replay the same trace.

```text
turn 1  tool_use search_tickets("refund")   -> 40 results (9k tokens)
turn 2  tool_use search_tickets("refund")   -> same 40 results
turn 3  tool_use search_tickets("refund")   -> same 40 results
turn 8  turn cap reached, error result, no answer
```

Diagnosis: turns 2 and 3 add nothing, so the loop has no stop condition, and turn 1's 9k tokens are stale weight. Fix: stop on a repeated call, keep only the top five hits, and handle the cap.

### Exam Trap ⚠️

<div class="note-trap">Treating every repeated-call trace as a reason for a bigger model or a framework leaves the missing stop condition or memory in place. Name the pattern the trace shows, then fix that.</div>

### Go deeper

- [How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop)
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

---

## Deep Dive: Making Agents and Workflows Click

### 1. The connective narrative

The spine of this domain is least autonomy. Lesson 1.1 starts you at a fixed workflow and gives the questions for moving up to a single agent, then a supervisor with subagents, and for choosing who runs the harness. Each step up buys flexibility and costs tokens, latency and predictability.

Lesson 1.2 is how you keep that autonomy safe. You choose who owns the loop, cap its turns and budget, and put must-hold rules in hooks that run whatever the model decides. Lesson 1.3 is how you keep it understandable: when an agent misbehaves, the trace shows which pattern is missing, and the fix is that pattern, not a new model.

### 2. Worked scenario

> **Scenario.** Pelham Bookings reschedules about 6,000 appointments a week with a three-step chain: read the request, find slots, confirm. About 1 in 5 requests fall out, such as "move both of us to the same day".
>
> 1. **Workflow or agent?** They weighed widening the chain against giving the model a slot-search tool and a calendar tool. They chose an agent, because the failing requests depended on what the calendar returned. Fall-outs dropped, but average tool calls rose from 3 to 9.
> 2. **Where does the cancellation rule live?** The business rule is no free cancellation within 24 hours, and auditors want each cancel logged. In week one the prompt version waived the fee on 14 requests. They moved the rule into a PreToolUse hook that denies the cancel tool inside the window, with `on_failure="block"`, and waivers fell to zero.
> 3. **Diagnose a trace.** Some runs ended with "I found these slots:" and nothing more. The trace showed stop reason `pause_turn` at the end. The loop treated it as done. Branching on the stop reason fixed it.
> 4. **Back to a chain for the easy majority.** Cost per request had tripled. They routed the routine 80% back through the chain and sent only the odd cases to the agent. Average cost fell by about half, and coverage stayed.

### 3. Memory aid

Before adding autonomy, ask five questions:
- Can I list the steps in advance?
- What does a wrong step cost?
- Which rules and audit entries must hold every time, and are they in code?
- Who runs the loop and where do the tools run?
- Can I explain every step the loop took?

When it misbehaves, ask **L-I-M-C**: Loop end, Isolation, Memory, Context.

### 4. Exam strategy for this domain

- Wrong options add autonomy, agents or frameworks the scenario does not need, trust a prompt to enforce a hard rule, or assume a self-hosted sandbox keeps all data in your network.
- Right options choose the simplest design that handles the stated variability, add limits or a hook where failure is costly, and name the pattern a trace is missing.
- Five minutes before the exam: "Fixed steps mean a workflow; a must-hold rule means a hook; a misbehaving trace means a missing pattern."

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Steps are known in advance | Build a fixed workflow (chain, route or parallel) |
| Path depends on tool results | Use a single agent loop |
| Work is broad, parallel and too big for one context | Use a supervisor with subagents, and budget the extra tokens |
| Audit needs a step to run every time | Put it in code or a hook, not the prompt |
| Agent runs far too long | Set a maximum number of turns and a spend budget |
| A rule must always hold | Enforce it in a `PreToolUse` hook, with `on_failure="block"` |
| Guard matcher is `Write\|Edit` | A Bash command can still write the file; cover every route |
| Need Claude Code's loop and tools in your app | Use the Claude Agent SDK |
| Want Anthropic to run the harness | Managed Agents (beta), cloud sandbox by default |
| Tools must run inside your network | Managed Agents self-hosted sandbox; history and tool results still reach Anthropic |
| Trace repeats the same call | Missing stop condition: branch on `stop_reason` |
| Trace ends on `pause_turn` | Send the content back and continue |
| Side task floods context | Subagent isolation |
| Agent forgets after a reset | Memory outside the message list |
