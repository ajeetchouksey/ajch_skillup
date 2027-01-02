# D2: Claude Models, Prompting, and Context Engineering

> **Exam weight**: 13% · **Questions**: 27 in the bank

## Overview

This domain covers the levers you set before any orchestration code runs: which model, which prompt, which technique, how much context and for how long. They trade cost against latency and quality, so you tune them together against evidence from your own evals. Get them wrong and every later layer inherits the bill and the inconsistency.

> 💡 **Human Angle**: A system prompt is closer to a contract than a greeting. The gaps you leave are the gaps the model fills by guessing.

---

## 2.1 Model Tier Selection

### Key Concept

**Pick the cheapest tier that meets every binding constraint, and be able to say why each other tier fails.**

The current tiers are Fable, Opus, Sonnet and Haiku. Each model ID is a fixed snapshot, so behaviour does not shift under you. Effort (2.6) changes reasoning depth inside one model, so tune it before you move tier.

**Think of hiring**: you do not put your most senior engineer on data entry, and you do not give the hardest audit to a trainee.

### Real use

A product engineer at a telecoms firm routes two million short support messages a day to Claude Haiku 5.5 for intent tags. Only rare escalations go to a stronger tier. The tagging bill stays small and replies stay fast.

### How it works

Default every call to the top tier and a classification step becomes your largest line item. Default to the cheapest and an ambiguous, high-stakes task fails quietly.

| Tier | ID | Price per million tokens (in / out) | Latency | Use for |
|---|---|---|---|---|
| Fable 5.2 | `claude-fable-5-2` | $8 / $40 | Moderate | Hardest reasoning, long-horizon agents |
| Opus 5.6 | `claude-opus-5-6` | $4 / $20 | Moderate | Long-running agentic and knowledge work |
| Sonnet 5.6 | `claude-sonnet-5-6` | $2 / $10 | Fast | Speed with strong quality |
| Haiku 5.5 | `claude-haiku-5-5` | from $0.10 / from $0.50 | Fastest | Classification, extraction, routing, subagents |

All four have a 1M-token context window. Check data-retention rules before choosing Opus 5.6 or Fable 5.2 under zero data retention.

Daily cost, 2,000,000 requests, 800 input and 50 output tokens each (1.6 billion in, 100 million out, thinking tokens extra):

- Haiku 5.5: $160 + $50 = $210.
- Sonnet 5.6: $3,200 + $1,000 = $4,200.
- Opus 5.6: $6,400 + $2,000 = $8,400.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Haiku 5.5 | Narrow task, tight latency, high volume | Weaker on ambiguous reasoning; at low effort may skip checks in long prompts |
| Sonnet 5.6 | Quality matters and latency is still tight | Middle price |
| Opus 5.6 | Complex, long-running, accuracy over speed | Moderate latency, higher price |
| Fable 5.2 | Evals at Opus `xhigh` or `max` still fall short | Highest price |

### How to do it

1. Write the binding constraints: latency target, cost per call, quality floor.
2. Build a small eval from real inputs.
3. Start with Haiku for simple work or Opus for hard work.
4. Move one tier at a time, and tune effort before you switch.

### Exam Trap ⚠️

<div class="note-trap">"Use the most capable model to be safe". A stated latency target or per-call budget makes that option fail, and the question wants you to say which constraint rules it out.</div>

### Go deeper

- [Models overview](https://platform.claude.com/docs/en/models/overview)
- [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)

---

## 2.2 System Prompt Diagnosis and Revision

### Key Concept

**Poor output usually means the prompt left something unsaid: scope, format or what to do when unsure.**

Diagnose the gap first. Then revise to close it with a reason attached, and leave room for variation that is legitimate. A prompt that forbids everything produces stiff, wrong answers in the cases you did not foresee.

**Think of a job brief**: "handle customers" gets ten different jobs done, and "never deviate, ever" gets none of the judgement you hired for.

### Real use

A support lead at a bank sees replies that vary from one line to five paragraphs. She rewrites the prompt to name the audience, the length, the format and a hand-off rule. Reply length tightens and escalations go to the right queue.

### How it works

An underspecified prompt gives inconsistent output that no amount of shouting fixes. Anthropic's guidance: be explicit, give the reason behind a rule, set a role, and use XML tags to separate instructions, context and input.

```text
BEFORE  You are a helpful support bot. Answer questions. NEVER give advice. ALWAYS be short.
DIAGNOSIS  No scope (what products?), no format, no rule for "unsure", and two absolutes
           that clash with a customer asking how to reset a card.
AFTER   <role>Support assistant for Altair retail banking customers.</role>
        <scope>Card, account and app questions only. For lending or complaints, offer a
        human hand-off.</scope>
        <format>Two to four sentences, plain language, then one next step.</format>
        <why>Customers read on phones; long answers get abandoned.</why>
        <unsure>If the answer is not in the provided context, say so and hand off.</unsure>
```

- **Prompt is a strong preference, not a lock.** Anything with money, data exposure or irreversible action needs a code check too.
- **Over-constraining** shows up as refusals of ordinary requests and robotic tone.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Add scope and format | Output varies in length, topic or shape | More text to maintain |
| Add a reason to a rule | Model follows the letter but misses the point | Slightly longer prompt |
| Add an examples block | Format is subtle (2.3) | Uses context on every call |
| Code-level check | Violation has a high blast radius | Engineering work |

### How to do it

1. Collect five bad outputs and say what each prompt left open.
2. Add the missing scope, format and unsure rule, each with a reason.
3. Soften absolutes that hit legitimate cases.
4. Re-run the same inputs and compare.

### Exam Trap ⚠️

<div class="note-trap">Fixing inconsistency with louder words (ALWAYS, NEVER, capitals). That adds rigidity and leaves the real gap, missing scope or format, exactly where it was.</div>

### Go deeper

- [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)

---

## 2.3 Prompting Technique Selection

### Key Concept

**Match the technique to the failure you see, and pay for extra tokens only where they fix it.**

Zero-shot means instructions only. Few-shot adds three to five varied examples, wrapped in `<example>` tags. Prompted reasoning asks Claude to work step by step in the text. Native thinking lets the model decide how much to think, steered by effort. Structured output forces a schema.

**Think of a toolbox**: you pick the spanner that fits the bolt you are looking at.

### Real use

A data engineer at a clinic sees a model getting meanings right but returning dates in three formats. She adds four examples and a schema, and the formats settle. She leaves thinking off that call because the task is simple.

### How it works

Reasoning on every call adds tokens and latency to tasks that never needed it.

| Observed failure | Technique | Why |
|---|---|---|
| Right content, wrong or drifting format | Few-shot or structured output | Showing beats describing |
| Output must parse every time | Structured output | Schema enforced, no prefilled reply |
| Plausible but wrong on multi-step problems | Native thinking, raise effort | Model spends tokens where needed |
| Simple, common task done well | Zero-shot | Cheapest, nothing to fix |

- On current models, manual `budget_tokens`, sampling settings, prefilled replies and forced `tool_choice` are rejected. Use effort, structured outputs and instructions instead.
- Thinking tokens count toward `max_tokens`, so leave room.
- Few-shot examples should be relevant and diverse, or Claude copies their accidental pattern.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Zero-shot | Task is common and format is easy to state | Format may drift |
| Few-shot | Format or edge cases are subtle | Examples cost tokens every call (cache them, 2.5) |
| Native thinking | Multi-step reasoning fails | More output tokens and latency |
| Structured output | Downstream code parses the result | Schema maintenance |

### How to do it

1. Read 20 failures and name the pattern: format, reasoning or neither.
2. Apply the matching technique to that call site only.
3. Compare cost and quality on the same set.

### Exam Trap ⚠️

<div class="note-trap">Adding step-by-step reasoning to fix a format problem. Reasoning fixes wrong answers, examples and schemas fix wrong shapes, and the extra tokens are wasted on the wrong one.</div>

### Go deeper

- [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)

---

## 2.4 Context Composition and Token Economics

### Key Concept

**List what fills the context, price each part, and cut what the task does not need.**

Tool definitions, system prompt, examples, retrieved text, history and tool results all share one window, and you pay for them on every call. The fastest saving is usually a stable block you resend and could cache.

**Think of a suitcase**: a bigger one does not pack itself, and you pay to carry everything in it.

![Context window budget split across system prompt, tools, few-shot examples, retrieved context, conversation history and reserved output; retrieve relevant chunks rather than the whole corpus, and compact history when it grows.](/content/skillup/ccap/images/ccap-d2-context-window-budget.svg)

### Real use

A cost engineer at an insurer finds 30,000 of a 32,000-token request repeats on every call. She caches that block and moves the changing question after it. The bill falls by about 85% with identical answers.

### How it works

Resend a long stable prefix uncached and volume multiplies the waste. Quality also drops as context fills with material the task does not use.

Example on Sonnet 5.6 ($2 per million input): 10,000 calls a day, 30,000 stable tokens plus 2,000 changing.

- Uncached: 320M tokens × $2 = **$640**.
- Cached reads: 300M × 0.05 × $2 = $30. Changing part: 20M × $2 = $40. Up to 288 five-minute writes, 8.64M × $2.50 = about $22. Total about **$92**.

Read the `usage` fields: `cache_read_input_tokens`, `cache_creation_input_tokens` and `input_tokens`. `input_tokens` counts only what follows the last breakpoint, so the total is the three added together. Other cuts that keep what matters: retrieve chunks, not whole corpora (3.5); load tools on demand (3.7); clear stale tool results (2.6).

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Cache the stable prefix | Same large block on many calls | Only helps if the prefix is byte-identical |
| Retrieve chunks | Corpus is large, questions narrow | Retrieval can miss; measure it |
| Trim or clear old results | Long sessions full of tool output | Cached prefix is rewritten when content is cleared |
| Bigger window | A task truly needs more at once | Costs more, does not improve relevance |

### How to do it

1. Log the token count of each part of a typical request.
2. Mark the parts identical across calls.
3. Remove parts the task never uses.
4. Re-run your eval to confirm quality held.

### Exam Trap ⚠️

<div class="note-trap">Reading `input_tokens` as the whole prompt size. With caching it is only the uncached tail, so a tiny number can hide a large cached prompt.</div>

### Go deeper

- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)

---

## 2.5 Cache Breakpoints and Reusable Packaging

### Key Concept

**Put stable content first and changing content last, and mark the end of the stable part.**

Caching follows the order tools, system, messages. A cache entry is written only at a breakpoint, and it matches only if everything before it is identical. Skills package a repeated procedure so it loads on demand instead of sitting in every prompt.

**Think of a printed form**: the boilerplate is pre-printed, and only the blanks change per customer.

![Prompt caching sequence: a static prefix ends at a cache_control breakpoint, the first request writes the cache, and later requests with different user questions read the cached prefix within the time to live.](/content/skillup/ccap/images/ccap-d2-prompt-caching.svg)

### Real use

A developer at a legal-tech firm puts tool definitions, house rules and a 20-page template first, with one breakpoint after them. The contract text and question follow. Hit rates stay high all day.

### How it works

A timestamp near the top of a system prompt gives every request a new prefix, so you pay for a write each time and never get a read.

- **Breakpoints:** up to 4. A write happens only at a marked block. Reads look back about 20 blocks for an earlier write, so a growing conversation needs another breakpoint closer in.
- **Lifetime:** 5 minutes (write 1.25x) or 1 hour (write 2x). A read costs 0.1x base input, and 0.05x on Opus and Sonnet 5.5 and 5.6. Each hit refreshes the timer.
- **Invalidation:** changing a tool definition invalidates tools, system and messages. Changing the system prompt invalidates it and the messages after.
- **Minimum length:** 512 tokens on current models. A shorter prompt is processed uncached with no error, so check both cache fields for zero.
- **Skills:** about 100 tokens of metadata always loaded, the body (under 5,000 tokens) when triggered, and bundled files only when read. Skills are not offered on Bedrock, Google-managed or Azure-hosted Foundry (1.6).

```text
tools[ ... ]                       <- stable
system "house rules ..."           <- stable
system "contract template ..."     <- stable   [cache_control: breakpoint]
user   "Today is 14:02. Clause 7?" <- changes per call (timestamp after the breakpoint)
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| 5-minute cache | Calls arrive within minutes of each other | Expires in quiet periods |
| 1-hour cache | Gaps are longer, still repeated | 2x write; pays back after two reads |
| Extra breakpoint | Conversation grows past 20 blocks | Uses one of 4 slots |
| Skill | Procedure is rarely needed, or reused across agents | Not on every platform |

### How to do it

1. Order the prompt: tools, system, reference material, then the variable part.
2. Remove anything that changes per call from the front.
3. Put a breakpoint at the end of the stable part.
4. Check `cache_read_input_tokens` on the second call.

### Exam Trap ⚠️

<div class="note-trap">Placing the current time or user name at the top of the system prompt. Every request then has a different prefix, so nothing is ever read from cache.</div>

### Go deeper

- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

---

## 2.6 Reasoning Effort and Context Lifecycle

### Key Concept

**Set effort for the hardest step, then keep the context healthy with editing, memory or compaction.**

Effort (`low`, `medium`, `high`, `xhigh`, `max`) steers adaptive thinking. It is a behavioural signal, not a token budget. Long sessions then need a plan for what to drop, what to save and what to summarise.

**Think of a long journey**: you decide how hard to drive, then whether to throw out rubbish, write notes for tomorrow, or repack the bags.

### Real use

An engineer at a software house runs a three-hour migration agent. Effort is `xhigh` with a large `max_tokens`. Old tool output is cleared, and progress notes go to memory files so a restart resumes where it left off.

### How it works

Too low an effort makes an agent skip checks. Too high or no cleanup makes a long run slow, dear and worse as context fills.

- **Defaults:** `medium` on Opus 5.6, Sonnet 5.6 and Haiku 5.5; `high` on Fable 5.2. Test levels on your own tasks. Try `high` and `xhigh` before `max`. At `xhigh` or `max`, set `max_tokens` high (start at 64,000) because thinking counts toward it.
- **Context editing:** server-side, beta. `clear_tool_uses_20250919` drops old tool results, `clear_thinking_20251015` manages thinking blocks. Clearing invalidates cached prefixes, so clear enough to be worth it (`clear_at_least`).
- **Memory tool:** client-side. Claude reads and writes files under `/memories` through your code, so notes survive across sessions. Your handler must reject paths outside `/memories`.
- **Compaction:** the server replaces older turns with a summary, on demand or at a token threshold. Recent turns can stay word for word.

```json
{"betas": ["context-management-2025-06-27"],
 "context_management": {"edits": [{"type": "clear_tool_uses_20250919"}]}}
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Context editing | Bulky tool results go stale | Lost detail; cache rewritten |
| Memory tool | Facts must outlive the session or a restart | You build and secure the store |
| Compaction | One long conversation must continue | Summary loses detail |
| Higher effort | Hard reasoning steps fail | More tokens and latency |

### How to do it

1. Set effort per call site, starting from the model default.
2. Measure where context grows: tool results, history or both.
3. Clear stale results, save durable facts to memory, compact the rest.
4. Re-run the long-session eval to confirm accuracy held.

### Exam Trap ⚠️

<div class="note-trap">Using compaction to keep facts across separate sessions. A summary lives inside one conversation, so durable facts belong in the memory tool.</div>

### Go deeper

- [Effort](https://platform.claude.com/docs/en/build-with-claude/effort)
- [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing)
- [Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction)
- [Memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

---

## Deep Dive: Making Models, Prompts and Context Click

### 1. The connective narrative

Every lesson here is a way of spending tokens well. The model tier sets the price and speed of each token. The prompt and technique decide whether the tokens are aimed at the right problem. Composition and caching decide how many you pay for, and effort decides how many the model spends thinking.

Long runs add a time dimension. Context fills, so you clear what is stale, save what must last, and summarise what must continue. None of these settings stands alone. A cheaper tier may need more explicit prompts, and a cached prefix is only as good as its ordering.

### 2. Worked scenario

> **Scenario.** An insurer runs a policy-wording assistant: 10,000 calls a day, a 30,000-token policy pack, 2,000 tokens of question, answers checked by a claims lawyer. Complaints: replies vary in length, and the bill is too high.
>
> 1. **Prompt.** Length varies because no format is stated. Add scope, a two-to-four sentence format and an "unsure" rule, each with a reason. No technique change is needed, because content is right and only shape varies.
> 2. **Economics.** The policy pack repeats on every call. Uncached on Sonnet 5.6: $640 a day. Cached with a breakpoint after the pack: about $92.
> 3. **Ordering check.** The prompt began with "Today is ...". It moves after the breakpoint, or every call would write a new cache entry.
> 4. **Tier and effort.** Haiku 5.5 fails the lawyer's sample on two wordings, so Sonnet 5.6 stays at `medium`. Outcome: same quality, about 86% cheaper, consistent length.

### 3. Memory aid

Work down the request in cache order: **Tools, System, Messages**. Then ask four things of each block: is it **needed**, is it **stable**, is it **ordered** first, is it **cheap enough** at this tier and effort?

### 4. Exam strategy for this domain

- Distractors are absolute: always the biggest model, always step-by-step reasoning, always a louder prompt, always a bigger window.
- Match the fix to the failure: format to examples or schema, reasoning to thinking, repeated tokens to caching, long sessions to editing, memory or compaction.
- Do the arithmetic when the stem gives volumes. The cheapest option that meets every constraint wins.
- Five minutes before: stable first, changing last, and name the constraint that rules out each wrong tier.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| High volume, narrow task, tight latency | Haiku 5.5, low or medium effort |
| Long-running agentic work | Opus 5.6; Fable 5.2 only if Opus at `xhigh` or `max` falls short |
| Output varies in length or shape | Add scope, format, reason and an unsure rule |
| Right answers, wrong format | Few-shot or structured output |
| Wrong answers on multi-step problems | Native thinking, raise effort |
| Large stable prefix, many calls | Cache it, timestamp and user data after the breakpoint |
| Read cost on Opus and Sonnet 5.5 and 5.6 | 0.05x base input |
| Stale tool results fill the window | Context editing |
| Facts must survive a new session | Memory tool |
| One conversation outgrows the window | Compaction |
