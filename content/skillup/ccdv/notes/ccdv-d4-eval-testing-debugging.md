# D4: Eval, Testing, and Debugging

> **Exam weight**: 10% · **Questions**: 29 in the bank

## Overview

This domain is about knowing whether your application works, and finding out why when it does not. Lesson 4.1 builds the measuring stick: a labelled set of cases, a grader you can trust, and metrics that match your goal. Lesson 4.2 uses it on a failing system: name the failure mode, find the layer that owns it, and fix the cause. Every fix you make becomes a new case in the set.

> 💡 **Human Angle**: Before you blame the model, read the request. Before you trust a score, read the grader.

---

## 4.1 Evaluation Design

### Key Concept

**A good eval states one quality goal, tests it on labelled cases, and uses the cheapest grader you can trust.**

A golden set is a collection of real inputs with known-good answers. A regression set is every past failure, kept so it cannot return. Behavioural checks test what the system does (calls the right tool, refuses, asks a question) rather than how it words things.

**Think of a driving test**: a fixed route, a marking sheet, and examiners who have been checked against each other.

![A decision flow for choosing a grader at Brindle Travel: use a code grader when code can check the answer, use an LLM judge only when it agrees with human labels, and otherwise fix the rubric first.](/content/skillup/ccdv/images/ccdv-4-1-eval-design.svg)

### Real use

A developer at Brindle Travel wants a refund assistant that quotes the right amount and stays calm. She labels 200 past requests, checks the amount with code, and scores tone with a judge model that first matched two people's labels. A prompt edit now gets a number instead of a feeling.

### How it works

A team edits a prompt, reads five chats, says "looks fine" and ships. Refund amounts are wrong for a week because nobody measured them.

- **Success criteria:** make each goal specific and measurable, such as "F1 of at least 0.85 on a held-out set". Most applications need several: accuracy, safety, latency and price.
- **Test cases:** mirror real traffic, including empty, very long and ambiguous inputs. Many automatically graded cases beat a few hand-graded ones. Keep a held-out slice that prompt tuning never sees.
- **Grader order:** code first (exact match, string match, schema, arithmetic). Then an LLM judge with a clear rubric, a fixed output such as "correct" or "incorrect" or a 1-5 scale, and thinking on so it reasons before it scores. Human grading is slow and dear, so use it sparingly, but it is the reference.
- **Calibration:** score one sample with people and with the judge, compare, and fix the rubric where they disagree. Repeat until agreement is acceptable, and again whenever the rubric or judge model changes.
- **Defensible metrics:** pick the number that matches the cost of being wrong. If 10 of 200 requests are fraud and a grader always says "not fraud", accuracy is 190 / 200 = 95% but recall is 0 / 10 = 0%. Report per-category pass rates, not only the average.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Code grader | The answer is checkable: a category, an amount, a schema | Cannot judge tone or helpfulness |
| LLM judge | Quality is a judgement, such as tone or completeness | Needs a rubric and calibration against people |
| Human grading | You need the reference labels, or stakes are high | Slow and expensive; keep the sample small |
| Regression set | A failure was fixed and must stay fixed | Grows with every incident; prune duplicates |

### How to do it

1. Write the goal as a number on a held-out set.
2. Collect labelled cases, edge cases included; add every fixed bug.
3. Grade with code wherever code can.
4. Calibrate any judge on a shared sample; fix the rubric, then re-measure.
5. Run the whole set before every prompt or model change, and block on a drop.

```python
def grade(case, reply, judge):
    amount_ok = f"£{case['refund']:.2f}" in reply      # code grader
    tone_ok = judge(case["request"], reply) >= 4       # calibrated 1-5 judge
    return amount_ok and tone_ok

def agreement(human, judged):                          # same sample, both graders
    return sum((h >= 4) == (j >= 4) for h, j in zip(human, judged)) / len(human)
```

### Exam Trap ⚠️

<div class="note-trap">Trusting a judge model because its scores look sensible, without comparing them with human labels on the same sample, measures the judge's habits rather than your quality goal.</div>

### Go deeper

- [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)

---

## 4.2 Failure-Mode Diagnosis

### Key Concept

**Name the failure mode from the trace, prove which layer owns it, then fix the cause, not the symptom.**

Two questions come in order. First, does the fault start in your integration (the request, the credential, the parsing) or in the model's output? Second, which of six output modes is it: hallucination, refusal, under-acting, context loss, format drift or inconsistent output?

**Think of a triage desk**: sort first, treat second.

![A debugging chain for intermittent payment-assistant failures: classify the error, back off on rate limits, fix bad requests, and replay the trace to decide whether the fault is in the integration or the model output.](/content/skillup/ccdv/images/ccdv-4-1-isolate-origin.svg)

### Real use

A support engineer at Halden Pay inherits a payment assistant that fails "sometimes". She adds a wrapper that logs the request id and classifies each outcome. The failures sort into buckets, and each bucket has an owner.

### How it works

A team rewrites a prompt for a week, yet answers stay cut off because `max_tokens` was too low and nobody read `stop_reason`.

- **Isolate the layer:** log the request id, input, tool calls and output, and find the first divergence. Replay the same input against a fixed request. A failure that repeats points at the integration; one that varies points at the model's output.
- **Integration classes:** 400 (fix the request), 401 or 403 (fix the credential), 429, 500 and 529 (back off, retry, then fall back), `max_tokens` (raise the limit). A spend-cap 429 has no `retry-after`, and an error can arrive mid-stream after a 200.
- **Model-output modes** (each with its telltale sign and the fix at the cause):

| Mode | Telltale sign | Cause-level fix |
|---|---|---|
| Hallucination | A confident claim that no supplied source supports | Supply the source, allow "not found", quote first, cite (6.4) |
| Refusal | `stop_reason: "refusal"` on an HTTP 200, or a prose decline | Read `stop_details`, retry on a fallback model, reword a legitimate request |
| Under-acting | Answers from memory, skips a tool call, stops early | Say in the tool description when to use it; raise effort once an eval shows a gap |
| Context loss | An early rule ignored late, though the window is not full | Prune tool output, pin the rule through compaction, start fresh (6.1) |
| Format drift | Valid JSON yesterday, prose around it today | Structured outputs or strict tool use, plus validation (6.3) |
| Inconsistent output | Same input, different answers | Add 3-5 varied examples and a tighter rubric; sampling settings cannot be tuned |

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Retry | Transient: 429 with `retry-after`, 500, 529 | The SDK already retries twice; stacked loops multiply waits |
| Fix the request | Status 400 or truncation | Needs a code or config change |
| Fall back | Refusal or sustained overload | A second model may behave differently |
| Repair prompt | Valid request, output fails validation | Extra call; cap the loop |
| Escalate | Spend cap, 401, repeated failure | Needs a human |

### How to do it

1. Log the request id and check `stop_reason` before parsing.
2. Map each exception class to one recovery.
3. Replay the failing input against a fixed request to find the layer.
4. Match the output to a mode and apply its cause-level fix.
5. Save the case to the regression set (4.1).

```python
import logging, anthropic
log = logging.getLogger("halden")
client = anthropic.Anthropic()  # key comes from the environment

def ask(messages):
    try:
        r = client.messages.create(model="claude-sonnet-5-6",
                                   max_tokens=1024, messages=messages)
    except anthropic.BadRequestError as e:
        log.error("fix_request %s", e.message); raise
    except (anthropic.RateLimitError, anthropic.InternalServerError):
        log.warning("retries exhausted: fall back or escalate"); raise
    log.info("id=%s stop=%s", r._request_id, r.stop_reason)
    return r
```

Trace excerpt, read top to bottom:

| Step | Logged | Finding |
|---|---|---|
| 1 | `req_001`, refund question | Valid, `end_turn` |
| 2 | `req_002`, `get_balance(id="")` | First divergence: empty argument |
| 3 | replay of step 2 | Fails 1 time in 5: inconsistent output, so fix the tool description and add examples |

### Exam Trap ⚠️

<div class="note-trap">Adding "never invent facts" to the prompt to stop a hallucination treats the symptom: the model still has nothing to check against. Supply the source and make "not found" an allowed answer.</div>

### Go deeper

- [API errors](https://platform.claude.com/docs/en/api/errors)
- [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

---

## Deep Dive: Making Eval, Testing, and Debugging Click

### 1. The connective narrative

This domain is one loop with five verbs: measure, classify, isolate, fix, pin. Lesson 4.1 supplies measure and pin. A labelled set and a trustworthy grader tell you that something broke, and they keep it from breaking again. Lesson 4.2 supplies classify, isolate and fix: read the status code and `stop_reason`, replay one input, and change one layer.

The two lessons feed each other. A failure found in production becomes a regression case, and the regression set is what proves the fix worked. A judge model sits inside the loop too, so it needs the same scrutiny as the system it grades: compare it with people, and repair the rubric when they disagree.

### 2. Worked scenario

Ember Streaming ran a viewer-help assistant that returned cut-off answers for about 8 percent of chats.

**Decision 1: what to check first.** Options: rewrite the prompt, or read logs. They classified 200 failed requests by `stop_reason` and found 164 ended in `max_tokens`. That pointed at the request, not the prompt.

**Decision 2: how to confirm.** Options: change the limit in production, or replay the 164 inputs against a fixed request. They replayed with `max_tokens` raised from 256 to 1024, and 161 completed.

**Decision 3: the other 36 failures.** Thirty-two were 529 errors that cleared on retry and 4 were bad tool arguments, which went to the tool-description owner. 164 + 32 + 4 = 200, so every failure had an owner.

**Decision 4: how to stop a repeat.** They saved 20 of the replayed inputs as a regression set, graded by code on whether the answer ended with `end_turn`. **What happened:** cut-off answers fell from 8 percent to under 1 percent, and the set caught a regression two weeks later.

### 3. Memory aid

- What status or `stop_reason` came back?
- Integration or model output: does the same input fail again against a fixed request?
- Which of the six modes fits the sign?
- Does the fix change the cause, not the wording?
- Is the case pinned, and is the grader checked against people?

### 4. Exam strategy for this domain

Read the symptom for a status code or `stop_reason` before choosing an answer. If an option rewrites the prompt, check that the stem shows a valid request with a bad answer. Prefer the option that changes one layer and adds a case to the set over one that changes several. Distrust any option that reports a single average, or a judge score, with no comparison against labelled data.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Asked to "measure quality" | State the goal as a number on a held-out labelled set |
| Answer is checkable | Grade with code first |
| Answer is a judgement | Use an LLM judge with a clear rubric, then calibrate it against human labels |
| Classes are lopsided | Report recall and per-category rates, not only accuracy |
| Bug fixed | Add it to the regression set |
| 400 invalid request | Fix the request; do not retry |
| 401 or 403 | Fix the key, scope or permission |
| 429 with `retry-after` | Wait that long, then retry; the SDK retries twice by default |
| 429 spend cap, no `retry-after` | Stop retrying; escalate until the cap resets |
| `stop_reason` is `max_tokens` | Raise the limit; check before parsing |
| Refusal (HTTP 200) | Read `stop_details`, fall back or escalate; do not resend the same request |
| Hallucination, under-acting, context loss, format drift, inconsistent output | Fix the cause: grounding, tool description, context pruning, structured outputs, examples |
