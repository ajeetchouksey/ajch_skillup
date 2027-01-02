# D5: Model Selection and Optimization

> **Exam weight**: 12% · **Questions**: 35 in the bank

## Overview

This domain is about spending tokens and model capability where they buy quality. Lesson 5.1 explains how generation works, so you can predict a behaviour and control it. Lesson 5.2 picks a tier and plans for the next release. Lesson 5.3 reads a usage record and cuts the biggest line. One habit ties them together: measure with an eval before you upgrade, cache or batch.

> 💡 **Human Angle**: The cheapest model that passes your eval is the right model.

---

## 5.1 Generation Mechanics and Model Options

### Key Concept

**Claude predicts tokens inside a context window, so output varies from run to run and every input token spends budget.**

Claude writes one token at a time, each drawn from a probability distribution over what could come next, so two runs on the same input can differ. The window holds everything in the request plus the output, thinking included. All four current models have a 1M-token window.

**Think of a very well-read autocomplete**: strong, but not a lookup table.

![A context-window bar split into input and output tokens, and three runs of a quiz classifier that disagree until few-shot examples are added.](/content/skillup/ccdv/images/ccdv-5-1-sampling-tokens.svg)

### Real use

A developer at Lumen Learning labels free-text quiz answers as correct, partly correct or incorrect. She adds three worked examples and a low effort level. Repeated eval runs now agree, and each label costs less.

### How it works

A classifier labels a borderline answer "partly correct" in testing and "incorrect" in production, with no code change between the two. Non-determinism is the cause, and sampling settings are not the cure.

- **Tokens and the window:** the window counts the system prompt, every message (tool results, images and documents too), the tool definitions and the output. On the current tokenizer 1M tokens is about 555k words; before it, about 750k. Input alone over the window returns a 400 ("prompt is too long"). Input plus `max_tokens` over it is accepted, and generation stops with `model_context_window_exceeded`. A bigger window is not a better one: recall degrades as it fills (context rot).
- **Sampling:** you cannot tune it. `temperature`, `top_p` and `top_k` return a 400 on current models (removed outright in API version 2026-10-21). Steer with examples and check outputs in code.
- **Adaptive thinking:** Claude decides whether and how long to think, with no token budget from you. It is always on for Fable 5.2, Opus 5.6 and Sonnet 5.6, where `thinking: {"type": "disabled"}` returns a 400. Haiku 5.5 accepts `disabled` at `high` effort or below. Thinking bills as output and counts toward `max_tokens`, the hard limit on thinking plus text.
- **Effort:** `output_config.effort` (`low`, `medium`, `high`, `xhigh`, `max`) shapes all output tokens, including tool calls: lower effort means fewer, terser calls. It is a behavioural signal, not a budget. Defaults are `medium` on Opus 5.6, Sonnet 5.6 and Haiku 5.5, and `high` on Fable 5.2, so set it explicitly. Changing top-level effort between requests can invalidate a cached prefix.
- **Shots:** zero-shot gives an instruction alone, single-shot adds one example, multi-shot several. The docs suggest 3-5 varied examples in `<example>` tags.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Zero-shot | The task is simple and obvious | Borderline cases drift |
| Few-shot | Edge cases must follow your rule | Examples cost input tokens |
| Adaptive thinking (the default) | Tasks mix easy and hard requests | Thinking bills as output |
| Lower effort | An eval shows quality holds and you need speed or savings | Fewer checks and fewer tool calls |
| Higher effort | An eval shows reasoning errors | Slower, dearer, only soft guidance |

### How to do it

1. Write the label set and rule in the system prompt.
2. Add 3-5 varied examples, including a borderline one.
3. Keep the learner's answer in the user turn.
4. Start at a low effort; raise it only if an eval shows a gap.
5. Leave room in `max_tokens` for thinking, then run the eval several times and measure agreement.

```python
import anthropic
client = anthropic.Anthropic()  # the key comes from ANTHROPIC_API_KEY
SHOTS = """<examples>
<example>Answer: "Two cells result." Label: partly_correct</example>
<example>Answer: "Cells just split." Label: incorrect</example>
<example>Answer: "Two identical diploid cells." Label: correct</example>
</examples>"""
reply = client.messages.create(
    model="claude-haiku-5-5", max_tokens=1000,
    system="Label the quiz answer: correct, partly_correct or incorrect. Label only.\n" + SHOTS,
    messages=[{"role": "user", "content": 'Answer: "Mitosis copies a cell."'}],
    thinking={"type": "adaptive"}, output_config={"effort": "low"})
print(next(b.text for b in reply.content if b.type == "text"))
```

### Exam Trap ⚠️

<div class="note-trap">Sending temperature 0 to make a classifier repeatable fails twice: current models reject the parameter with a 400, and outputs can still vary without it.</div>

### Go deeper

- [Effort](https://platform.claude.com/docs/en/build-with-claude/effort)
- [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)

---

## 5.2 Model Tier Selection and Release Planning

### Key Concept

**Pick the cheapest tier whose eval passes, tune effort before switching tiers, and re-run the evals on every release.**

There are four tiers, priced per million input and output tokens. Fable 5.2 ($8 and $40) is for demanding reasoning and long-horizon agentic work. Opus 5.6 ($4 and $20) is for long-running agentic coding and knowledge work. Sonnet 5.6 ($2 and $10) balances speed and intelligence. Haiku 5.5 (from $0.10 and $0.50) is the fastest, for classification, extraction and routing.

**Think of staffing**: you do not send a senior engineer to file the tickets.

![A content pipeline that routes tagging, drafting and review to different model tiers based on eval scores, with a gate that re-runs the evals when a new model release changes behaviour.](/content/skillup/ccdv/images/ccdv-5-3-model-pick.svg)

### Real use

A platform engineer at Saltmarsh Media routes article tagging to Haiku, drafts to Sonnet and final review to Opus, each with an eval floor. The bill drops and review quality holds.

### How it works

A model upgrade ships on Monday, and by Tuesday the headline parser fails because the new model wraps its JSON in a sentence of preamble.

- **Binding constraints:** quality floor, latency ceiling, budget, and any data-retention rule (check it before choosing Opus 5.6 or Fable 5.2 under zero data retention). Name the one that binds, then choose.
- **Price gaps are large.** Take 1M requests a month, each 1,000 input and 200 output tokens, so 1,000 MTok in and 200 MTok out. Haiku: 1,000 × $0.10 + 200 × $0.50 = $200. Sonnet: 1,000 × $2 + 200 × $10 = $4,000. Opus: $8,000. Fable: $16,000. Each step up is 2x or more, so a tier must earn it in an eval.
- **Two starting points:** efficiency-first begins on Haiku and moves up only where a gap shows. Capability-first begins on Opus 5.6, then tries lower effort or a cheaper tier, and moves to Fable 5.2 only if evals at `xhigh` or `max` still fall short. Tuning effort often works better than switching model.
- **Releases change behaviour, not IDs.** Every model ID, dateless ones included, is a fixed snapshot, so nothing shifts under you. A new ID is a change you make. Read its migration guide: Opus 5.6 defaults to `medium`, one level below earlier Opus models, and rejects `thinking: {"type": "disabled"}`.
- **Plan the move:** Anthropic gives at least 60 days' notice before retiring a released model, and the models table lists "not sooner than" dates. Run your regression evals against the candidate ID well before the date.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Haiku 5.5 | High-volume tagging, extraction, routing, tight latency | Weaker on ambiguous reasoning |
| Sonnet 5.6 | Drafting and tool use that need speed and quality | Dearer than Haiku |
| Opus 5.6 | Long agentic coding and knowledge work; the docs' default start | Moderate latency, 2x Sonnet's price |
| Fable 5.2 | Evals at high effort on Opus still miss the floor | Costliest; check data-retention terms |
| Route by task | Steps differ in difficulty | More IDs to pin and test |

### How to do it

1. List each task; build a labelled eval that checks format too (4.1).
2. Run the cheapest plausible tier first and record its score.
3. Try lower effort before a cheaper tier, and higher effort before a dearer one.
4. Pin the IDs in a routing table kept in version control.
5. On every release or retirement notice, run the gate in CI.

```python
ROUTES = {            # task -> (pinned model id, minimum eval score)
    "tag": ("claude-haiku-5-5", 0.93),
    "draft": ("claude-sonnet-5-6", 0.90),
    "review": ("claude-opus-5-6", 0.95),
}

def gate(task, run_eval):
    model, floor = ROUTES[task]
    score = run_eval(task, model)  # your labelled cases, format check included
    if score < floor:
        raise SystemExit(f"{task}: {model} scored {score:.2f}, floor {floor}")
    return model
```

### Exam Trap ⚠️

<div class="note-trap">Assuming a dateless ID such as claude-sonnet-5-6 quietly follows the newest release is wrong: every Claude ID is a fixed snapshot. An upgrade is a change you make, so it needs a regression run first.</div>

### Go deeper

- [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)
- [Models overview](https://platform.claude.com/docs/en/models/overview)

---

## 5.3 Cost Diagnosis and Optimization

### Key Concept

**Find the biggest line in the usage data, then cut it with the lever that targets that line.**

Every response reports `usage`: `input_tokens`, `output_tokens`, `cache_creation_input_tokens` and `cache_read_input_tokens`. Total input is the three input fields added together, and thinking bills as output. The levers are prompt caching for repeated input, batch for work that can wait, and token budgets for output.

**Think of a phone bill**: read the itemised lines before you change plan.

![A cost worksheet comparing 10,000 requests with and without a cached 2,000-token prefix, showing the saving once the stable prefix comes first.](/content/skillup/ccdv/images/ccdv-5-4-cost-model.svg)

### Real use

A backend engineer at Cobalt Insights runs a report assistant with a long, fixed system prompt. She reads the usage fields, finds the same prefix being written again on every request, and fixes its placement. The projected bill falls enough to approve launch.

### How it works

A team puts a build timestamp on the first line of a long system prompt. Every request has a new prefix, so nothing is ever read from the cache and the prefix is paid for at write price each time.

- **Rates (Sonnet 5.6, per million tokens):** $2 input, $10 output, $2.50 for a 5-minute cache write ($4 for 1 hour), $0.10 for a cache read. A read is 0.05x the input price on Opus and Sonnet 5.5 and 5.6, 0.025x on Fable 5.2, and 0.1x elsewhere.
- **How a cache is built:** the prefix order is tools, then system, then messages. A write happens only at a `cache_control` breakpoint, and it stores a hash of everything up to that block. Changing any block at or before a breakpoint misses. You get up to 4 breakpoints.
- **Layered breakpoints:** put one after each part that changes at a different rate (tools, then system, then reference context), so an edit to one layer leaves the earlier layers cached.
- **Rolling breakpoint:** a top-level `cache_control` (automatic caching) puts the breakpoint on the last cacheable block and moves it forward as the conversation grows. It uses one of the 4 slots.
- **The 20-block lookback:** a read checks at most 20 positions back from the breakpoint for an earlier write. If turn 2 wrote at block 15 and turn 3 ends at block 35, the window covers blocks 35 to 16 and misses. Ending at block 34 (19 new blocks) would hit. Add a second breakpoint nearer the end.
- **Limits:** the minimum cacheable prompt is 512 tokens on current models. Below it the request runs uncached with no error, so check that both cache usage fields are not zero. The default life is 5 minutes, refreshed on each use; 1 hour costs 2x to write. A 5-minute cache pays back after one read, a 1-hour cache after two. An entry exists only once the first response starts, so wait before sending parallel requests.
- **Other levers:** the Batch API takes 50% off input and output; most batches finish within an hour and expire after 24. It stacks with cache multipliers. `max_tokens` is a hard output cap, and lower effort trims thinking and tool calls.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Single breakpoint | One long stable prefix repeats | A change before it misses |
| Layered breakpoints | Tools, system and context change at different rates | Up to 4 slots; order matters |
| Rolling (automatic) | A multi-turn chat should cache its growing history | Breakpoint lands on the last block; a varying tail defeats it |
| Batch | Results can wait, as overnight | Not interactive |
| Smaller tier or lower effort | An eval passes on the cheaper setting | Needs an eval per task |

### How to do it

1. Read `usage` on real requests and price each field.
2. Name the biggest line and the waste in it.
3. Move anything that changes (dates, names) after the stable blocks.
4. Put a breakpoint at the end of each stable layer.
5. Re-read `usage` to confirm reads appear, then compare totals.

Worked saving, 10,000 requests a day with a 2,000-token stable prefix on Sonnet 5.6:

| Case | Arithmetic | Cost |
|---|---|---|
| No cache | 10,000 × 2,000 = 20M tokens × $2 | $40.00 |
| Cached | 1 write: 2,000 × $2.50 / 1M = $0.005. 9,999 reads: 19.998M × $0.10 = $2.00 | about $2.00 |

That saves about $38 a day, on the prefix alone, if requests arrive often enough to keep it warm.

```python
RATES = {"in": 2.00, "out": 10.00, "write": 2.50, "read": 0.10}  # USD per MTok, Sonnet 5.6

def cost(u):
    return (u.input_tokens * RATES["in"] + u.output_tokens * RATES["out"]
            + u.cache_creation_input_tokens * RATES["write"]
            + u.cache_read_input_tokens * RATES["read"]) / 1_000_000

# 150 in, 2,400 written, 0 read, 300 out: 0.0003 + 0.006 + 0.003 = $0.0093 (write is 65%)
# after the fix (2,400 read instead): 0.0003 + 0.00024 + 0.003 = $0.00354, a 62% cut
```

### Exam Trap ⚠️

<div class="note-trap">Putting a timestamp or request id before the stable prefix gives every request a different prefix, so nothing is ever read from cache. Cutting output tokens would not touch this line.</div>

### Go deeper

- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)

---

## Deep Dive: Making Model Selection and Optimization Click

### 1. The connective narrative

Every lever in this domain answers one question: what does this request need, and what is the cheapest way to supply it? Tier sets how much capability you rent. Effort sets how hard that model works. The cache decides how much of the prompt you pay for again. Batch decides how long you are willing to wait.

The levers stack. A Haiku-class model at low effort with a cached prefix, run as a batch, costs a small fraction of the same task on a top tier at default settings. But each lever carries a risk that only an eval can measure: a cheaper tier may miss, low effort may under-think, a cache may never hit, and a batch may arrive too late.

So the order of work is fixed. Define the eval, find the cheapest setting that passes, shape the prompt so the prefix is stable, then batch whatever is not interactive. Re-run the eval whenever a release changes the ground.

### 2. Worked scenario

Zephyr Mobility rents e-scooters, and its rider-support assistant handles 20,000 chats a day. The team had one model, one prompt and a rising bill.

- **Decision 1, tier (5.2).** Options: keep Sonnet 5.6 for everything, or move ticket tagging to Haiku 5.5. The eval gave Haiku 94% on tagging against a 93% floor, and Sonnet 96%. Haiku wins on cost at 20,000 tags a day, so tagging moved. Drafting stayed on Sonnet, where Haiku scored 84% against a 90% floor.
- **Decision 2, effort (5.1).** Options: default effort everywhere, or low effort for tagging and high for refund-dispute drafts. Tagging at low effort held 94%, so it stayed low. Disputes at high effort lifted the draft eval from 88% to 92%, above the floor.
- **Decision 3, cache (5.3).** The drafting prompt had a 3,000-token policy block, and a timestamp sat on its first line. Uncached, 20,000 drafts read 60M input tokens a day: 60 × $2 = $120. After moving the timestamp last and adding a breakpoint, about 300 writes (0.9M tokens × $2.50 = $2.25) and 19,700 reads (59.1M × $0.10 = $5.91) cost about $8.16.
- **Decision 4, batch (5.3).** The weekly review of 40,000 old tickets (60M input, 12M output) cost 60 × $2 + 12 × $10 = $240 synchronously. It is not urgent, so it moved to the Batch API at half price, $120, and finished overnight.

The daily bill fell by about $112 from caching alone ($120 − $8.16), and no rider saw a slower reply. When a later release arrived, the gate re-ran all four evals before the routing table changed.

### 3. Memory aid

Before you ship a model change, ask:
- Which task is this, and what is its eval floor?
- Is this the cheapest tier and effort that clear the floor?
- Does the stable prefix come first, with a breakpoint after each stable layer?
- Can this wait for a batch?
- Did I read the migration notes, pin the ID and re-run the gate?

### 4. Exam strategy for this domain

Read each scenario for the lever it hides: a flaky label points to examples or validation (never a sampling parameter), a surprise bill points to prefix order or missing breakpoints, and a broken parser after an upgrade points to pinning and re-running evals. When two options both work, prefer the one that measures first. Watch for answers that raise a tier or effort without an eval, for any answer that sets temperature, and for savings claims with no arithmetic behind them.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Same input, different labels | Add 3-5 varied examples and validate output in code; do not rely on sampling settings |
| Need deeper reasoning | Keep adaptive thinking and raise `output_config.effort` after an eval shows a gap |
| Answer cut off | Check `stop_reason`; thinking counts toward `max_tokens` |
| Choosing a model for a task | Start cheap (or on Opus 5.6) and move only where the eval misses the floor |
| A new model release arrives | Read the migration guide, keep the pinned ID, re-run evals before switching |
| Long prompt repeated on every request | Stable blocks first, a breakpoint after each stable layer |
| Growing chat | Automatic caching, plus a second breakpoint if a turn adds 20 or more blocks |
| Cache never reads | Check for changing content before the breakpoint and for a prompt under 512 tokens |
| Work that can wait | Batch API, 50% off input and output |
| Forecasting spend | Price input, output, cache write and cache read per request, and show the sum |
