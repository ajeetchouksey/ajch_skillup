# D6: Stakeholder Communication and Lifecycle Management

> **Exam weight**: 7% · **Questions**: 14 in the bank

## Overview

This domain is about written promises. A requirements note, a draft SLA, a decision record and a handoff pack are all things other people will rely on when you are not in the room. The skill is reading each one and asking: can the architecture keep this promise, does the record tell the truth about what is uncertain, and could a stranger run the system from it?

> 💡 **Human Angle**: A promise is a load on the structure. Check it before you sign.

---

## 6.1 Unsupportable Commitments in Requirements and SLAs

### Key Concept

**A commitment is unsupportable when it depends on something the architecture cannot control or guarantee.**

Three things are usually out of your hands: exact model behaviour, provider capacity and the provider's own availability. Discovery notes and draft SLAs often promise all three without saying so. Your job is to spot the clause and change either the wording or the design.

**Think of a builder signing "never leaks"**: the roof can be good, but the rain is not in the contract.

![Three promises that cannot be supported, each paired with a version that can be tested: a pass rate, cited answers with a measured error rate, and a 95th-percentile time at a stated load.](/content/skillup/ccap/images/ccap-6-1-commitments.svg)

### Real use

A solutions architect at Harbourline Insurance reads a draft SLA before the sales team signs it. She marks three clauses, proposes measurable replacements, and the client signs a version the team can meet and evidence every month.

### How it works

An SLA that promises "identical answers every time" fails in the first month, because current Claude models do not let you set sampling settings, and the same question can be worded differently on a second run. The dispute then starts from a clause nobody could meet.

- **Behaviour promises:** "never wrong" and "always identical" cannot be guaranteed. Replace them with a pass rate on a named evaluation set, a grounding rule and a route to a person.
- **Latency promises:** a fixed ceiling ignores long outputs, overload and rate limits. State a percentile, say what it measures (for example time to first token with streaming) and the volume it holds at.
- **Availability promises:** your uptime cannot beat the services you depend on. Quote a figure only when you have checked each dependency, and define the fallback.
- **Side-effect promises:** "exactly once" needs idempotency keys on the tools, because SDK retries repeat side effects otherwise.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Reword to a measurable target | The promise was about quality or speed | Client must accept a number, not an absolute |
| Change the design | The promise is real business need, for example exact repeats | Adds cost, such as a cache or a rule engine |
| Clarify the requirement | The note is vague, for example "real time" | Needs a meeting and a sign-off |
| Carve out an exclusion | A dependency limits you, for example a spend cap | Client sees a narrower guarantee |

### How to do it

Read the draft SLA below and mark what the architecture cannot keep.

| Draft clause | Problem | Revision |
|---|---|---|
| "Answers are always accurate" | Cannot be guaranteed | "At least 92% correct on the 300-case review set, re-run monthly" |
| "Same question, same answer" | Wording varies between runs | "Exact repeats served from stored answers; others judged on meaning" |
| "Reply within 2 seconds" | Ignores output length and load | "p95 time to first token under 2 seconds, up to 20 requests per second" |
| "Available 24/7, no downtime" | Depends on providers | "99.5% monthly, with fallback to a human queue" |

Every revision names a number, a method and a cadence.

### Exam Trap ⚠️

<div class="note-trap">Promising to "fix" a model-behaviour clause with a stronger prompt. A prompt lowers error rates but cannot turn "always" into a guarantee; the clause itself must change.</div>

### Go deeper

- [Rate limits](https://platform.claude.com/docs/en/api/rate-limits)
- [Reducing latency](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-latency)

---

## 6.2 Architecture Decision Records

### Key Concept

**A good decision record names who it serves, what it costs, what stays uncertain and when to revisit it.**

A record that only lists benefits reads as advocacy. One that says "Claude will get this right" overstates what a probabilistic system can promise. The fix is to write the uncertainty as evidence: a measured rate, a range, a date and a trigger.

**Think of a weather forecast**: "70% chance of rain" helps. "It will not rain" is a promise the sky never made.

### Real use

An architect at Fenwick Bank reviews a colleague's draft. It picks a model tier and a deployment surface but never mentions the compliance team's rule that customer data stays in the UK. She adds the constraint and the residual risk, and the record survives its audit.

### How it works

A record that skips a stakeholder constraint gets overturned the day that stakeholder reads it, and the team loses weeks of build. Check each record against the people affected, not just the technology.

- **Constraint first:** list the stakeholder limits (residency, budget, staffing) and show how each option meets or misses them.
- **Trade-off explicit:** say what you gave up, for example cost for accuracy.
- **Residual risk as evidence:** "93% on 200 cases, roughly 89% to 96% allowing for sample size" beats "highly accurate".
- **Revisit trigger:** model retirement, a new evaluation result or a change in volume reopens the decision.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Add a missing constraint | A stakeholder's rule is not in the record | May rule out the favoured option |
| Replace certainty with a measured rate | The draft promises behaviour | Readers may want a firmer answer |
| Add a revisit trigger | The decision rests on a model or price | Someone must own the trigger |
| Record rejected options | Others may propose them again | A longer document |

### How to do it

Draft sentence and revision:

```
Draft:   Decision: use Claude Haiku. It is fast, cheap and accurate.
Revised: Decision: use the Haiku tier for triage. Constraint met: replies
         under 1.5 s at p95. Constraint missed: UK residency needs the
         regional surface, which costs more; accepted by Finance.
         Measured: 93% correct on 200 cases (about 89-96%). Residual risk:
         7% need human review. Revisit: when the model is deprecated or
         accuracy on the monthly set falls below 90%.
```

### Exam Trap ⚠️

<div class="note-trap">Choosing the revision that sounds most confident. A record that states "accuracy is guaranteed" overstates model behaviour; the honest one shows the measured rate, its range and what happens when it falls short.</div>

### Go deeper

- [Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- [Choosing the right model](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)

---

## 6.3 Operational Handoff Completeness

### Key Concept

**A handoff is complete when the receiving team can run, fix and pay for the system without calling you.**

Teams usually hand over the code and the prompts. What goes missing is everything that keeps the system working: which model it is pinned to, what to do at a spend cap, who holds the keys and which number means "broken".

**Think of a car handed over without the service book**: it drives, until the first warning light.

### Real use

A platform lead at Marlow Logistics finishes a document-routing system. Before leaving the project she walks the operations team through a checklist and a tabletop failure. Three gaps surface, and she closes them in a day rather than a midnight call.

### How it works

A runbook that says "if errors rise, retry" fails when the errors are a spend-cap 429: that response has no retry-after, so retries only burn time. The team needs the documented answer, which is to raise the cap or switch route.

- **Assumptions:** call volume, document sizes, the evaluation baseline and the accuracy floor the design relied on.
- **Dependencies:** model ID and its retirement date, deployment surface, rate-limit tier, spend cap, external systems and their owners.
- **Runbook:** symptom, likely cause, first action, escalation contact, for each failure the design expects.
- **Ownership:** who rotates keys, who watches cost, who re-runs the evaluation set when the model changes.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Add a runbook entry | A known failure has no written response | Needs testing, or it goes stale |
| Document a dependency | The system relies on a pinned model or a cap | Must be updated at each change |
| Hand over the evaluation suite | The team must judge a model change | Needs a place to run it |
| Name an owner | A task such as key rotation has none | One more duty for someone |

### How to do it

Check the pack against this list and write what is absent.

| Item | In the pack? | Fix |
|---|---|---|
| Pinned model ID and retirement date | No | Add to dependencies; set a calendar check |
| Spend-cap 429 response | No | Runbook: alert finance, raise cap or route to fallback |
| Idempotency keys for the filing tool | No | Note that retries repeat filings without them |
| Evaluation set and pass mark | Yes | None |
| Key owner and rotation date | No | Name the person and the schedule |

### Exam Trap ⚠️

<div class="note-trap">Picking "a longer architecture diagram" as the fix. A diagram shows what exists, not what to do at 2 a.m.; the gap is a missing runbook step, dependency or assumption.</div>

### Go deeper

- [Errors](https://platform.claude.com/docs/en/api/errors)
- [Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)

---

## Deep Dive: Making Stakeholder Communication and Lifecycle Management Click

### 1. The connective narrative

Each lesson checks a document against reality. In 6.1 the document promises something, and you test whether the architecture can deliver it. In 6.2 the document explains a choice, and you test whether it meets every stakeholder's constraint and is honest about doubt. In 6.3 the document transfers the system, and you test whether a stranger could operate it.

The common failure is confidence without evidence. "Always", "guaranteed" and "obvious" are the words to distrust. The repair is the same each time: a number, a range, a date, an owner.

### 2. Worked scenario

> **Scenario.** Castle Quay Council wants a claims-triage assistant. The supplier's draft says: "The assistant will never misroute a claim, will answer within one second, and the service will not go down."
>
> 1. **Promises.** "Never misroute" cannot be kept. The team measures 96% on 250 cases and agrees "at least 94%, re-checked monthly, with uncertain claims sent to a clerk". "One second" becomes "p95 time to first token under one second up to 15 requests a second".
> 2. **Decision record.** The draft chose a deployment surface on price alone. The data protection officer's UK-only rule was missing. The revision adds the rule, picks the regional surface, and records the extra cost as accepted.
> 3. **Handoff.** The pack had code and prompts. Review found no model retirement date, no spend-cap response and no key owner. Each gets a line and a name.
> 4. **Result.** The signed SLA names measurable targets, and the operations team ran a failure drill before go-live.

### 3. Memory aid

**PRO**: **P**romise (can the design keep it?), **R**ecord (constraint, cost, risk, trigger), **O**wner (who runs it when you leave?).

### 4. Exam strategy for this domain

- Wrong options add effort that sounds professional: more meetings, a longer diagram, a stronger prompt.
- Right options change the wording to something measurable, add the missing constraint, or fill the named gap.
- Five minutes before: find the absolute word, then ask what evidence would replace it.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| SLA says "always correct" or "identical" | Reword to a pass rate on a named set; add a human route |
| SLA gives a single latency ceiling | State a percentile, what it measures and the load |
| Uptime promise exceeds dependencies | Quote what you can evidence; add a fallback |
| "Exactly once" on a side effect | Idempotency key on the tool |
| Record omits a stakeholder rule | Add the constraint and show how each option meets it |
| Record claims certainty | Replace with a measured rate, its range and a revisit trigger |
| Handoff lacks a failure response | Add a runbook entry: symptom, cause, action, contact |
| Handoff lacks model retirement date | Add it to dependencies and set a check |
