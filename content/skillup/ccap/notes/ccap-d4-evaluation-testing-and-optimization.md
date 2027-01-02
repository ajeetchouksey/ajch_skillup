# D4: Evaluation, Testing, and Optimization

> **Exam weight**: 17% · **Questions**: 36 in the bank

## Overview

This domain is about evidence. You decide what "good" means before you ship, you grade it with methods you can trust, you compare two configurations fairly, and you read a trace to find the real fault. Then you spend less without losing quality, and you move to a new model without guessing. Every lesson asks the same thing: what did the number really measure?

> 💡 **Human Angle**: A score is a thermometer reading. It only helps if you know what was measured, on whom, and how often.

---

## 4.1 Evaluation Coverage Gaps

### Key Concept

**A suite can only catch the failures it measures, so start from the failure and find the missing dimension.**

A green suite is not a safe system. It is a system that passed the questions someone thought to ask. When a failure reaches production, the useful question is not "why did the suite pass?" but "what would a test for this failure have to measure?"

**Think of a smoke alarm that only detects smoke**: it stays silent through a gas leak.

### Real use

An engineer at a retailer's support team reads a post-incident report. The assistant's answers matched the reference answers, yet it promised a refund the policy no longer allowed. She adds a check that compares each claim with the policy passage the assistant was given.

### How it works

The reference answers were written from last year's handbook, so the suite graded the assistant against a stale truth and called it right.

- **Name the dimension:** accuracy, groundedness (is each claim supported by the supplied source?), latency, cost, safety and security. A suite usually measures two or three.
- **Name the grading target:** the final answer, the outcome in the system, or the transcript. Anthropic's guidance prefers grading what the agent produced over the exact path it took.
- **Make the criterion measurable:** "safe outputs" is not testable. "Fewer than 0.1% of 10,000 outputs flagged by the content filter" is.
- **Check the grader too:** read transcripts to see whether a failure is the agent's fault or the grader's.

| Production failure | What the suite measured | Missing |
|---|---|---|
| Refund promised against current policy | Match to reference answer | Groundedness against the live policy text |
| p95 latency 11 s after a prompt change | Answer accuracy | Latency at a percentile |
| Injected line in an email changed a record | Helpfulness | A security set with hostile inputs |

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Add a groundedness grader | Answers must follow a source that changes | Needs the retrieved text logged with each case |
| Add a latency or cost metric | A limit is contractual or budgeted | Needs percentile reporting, not an average |
| Add adversarial cases | The system reads outside text or has write tools | Someone must keep writing new attacks |
| Refresh reference answers | The business rule changed | Old scores are no longer comparable |

### How to do it

1. Write the failure as one sentence: who was harmed, and by what. "A customer was promised a refund the policy no longer allows."
2. List what each grader in the suite measures. Cross out every grader that would have passed this answer.
3. Name the dimension nobody measured. Here it is groundedness against the live policy.
4. Add the failing case, with the source text the assistant was given, and a grader for that dimension.
5. Run the old version against the new test. If it still passes, the test does not measure the failure yet.

### Exam Trap ⚠️

<div class="note-trap">Adding more cases of the same kind. A bigger accuracy set cannot detect a failure on a dimension it never graded.</div>

### Go deeper

- [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

---

## 4.2 Deriving Evaluations from Business Processes

### Key Concept

**Take the evaluation from the decision it must support, and build the success criterion from the business outcome.**

Not every step of a process is worth testing. Test the part that carries the decision: a model change, a prompt change or a release gate. Then ask what outcome the business pays for, and turn that into a number.

**Think of a driving test**: it samples the road you will actually drive, not every road.

![A table of four test sets (golden, real failures, synthetic and adversarial), what each one tells you and which grader usually fits.](/content/skillup/ccap/images/ccap-4-2-test-sets-graders.svg)

### Real use

A product owner at a logistics firm must decide whether to move a delivery-exception assistant to a cheaper model. The business outcome is fewer parcels stuck for more than two days. She builds the evaluation around the classification and the next action, not around polite wording.

### How it works

If you test the easy part of the process, the score rises and the decision stays unsupported.

- **Pick the slice:** the step where a wrong answer costs money or trust.
- **Derive the criterion:** outcome first ("at least 95% of exceptions routed to the right team"), then the method.
- **Mix methods to match traffic:** a golden set for the stable core, cases taken from real failures, synthetic variants for breadth, adversarial cases for the risky edge. Anthropic's advice is that 20 to 50 cases from real failures is a good start, and that balanced sets test both when a behaviour should occur and when it should not.
- **Keep a regression set:** it should pass at nearly 100%. A capability set should start low, so it has room to climb.
- **Hold cases out:** do not tune the prompt on the cases you judge it with.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Cases from real failures | You are in production | Skews to past problems |
| Synthetic variants | You need breadth cheaply | Can share the generator's blind spots |
| Rule-based grading | The answer has one correct form | Too rigid for open text |
| Human review | The stakes are high or the task is subjective | Slow, so sample it |

### How to do it

1. Write the decision first: "Can we move delivery exceptions to the smaller model?"
2. Name the step where a wrong answer costs money. Here it is routing to the right team.
3. Turn the business outcome into a number with a threshold, before you see any results.
4. Collect 20 to 50 real cases, including some where the right answer is to do nothing.
5. Choose the simplest grader that fits. Routing has one right answer, so a rule will do; keep people for the cases in dispute.
6. Set some cases aside and do not open them while you tune the prompt.

### Exam Trap ⚠️

<div class="note-trap">Choosing a well-known public benchmark because it is rigorous. It does not match your traffic, so it cannot support your release decision.</div>

### Go deeper

- [Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests)

---

## 4.3 LLM-as-Judge Design and Bias

### Key Concept

**A judge model is a measuring instrument with known biases, so calibrate it against people and correct the bias you see.**

When a judge disagrees with human review, the pattern of disagreement tells you which bias is at work. Fix that bias, not the whole judge.

**Think of a referee who favours the home side**: you do not replace the game, you fix where the referee stands.

### Real use

A quality lead at a legal-services firm sees the judge prefer whichever summary is listed first. She runs every pair in both orders and only counts a win when the two runs agree.

### How it works

A judge left uncalibrated quietly rewards the wrong thing, and the team optimises towards it.

- **Position bias:** the judge favours an answer because of where it sits. Swap the order and keep only verdicts that survive the swap.
- **Verbosity bias:** longer answers score higher regardless of quality. Score against a rubric that rewards correctness, and compare answers of similar length or penalise padding.
- **Self-preference:** a judge favours text written by its own model. Use a different model to judge, or check the scores against a human-labelled set.
- **Judge drift:** scores move over time. The model ID is a fixed snapshot, so the usual causes are an edited judge prompt, a changed rubric or a swapped judge model. Re-run a fixed anchor set after every change.
- **General hygiene:** Anthropic's guidance is to calibrate judges with human experts, let the judge answer "Unknown", and grade each rubric dimension with its own judge.

```text
pair 17  order A,B -> A     order B,A -> B    => inconsistent, discard
pair 18  order A,B -> A     order B,A -> A    => consistent, A wins
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Swap and require agreement | Pairwise comparison shows order effects | Doubles judge calls |
| Length-aware rubric | Scores climb with word count | Rubric needs care and review |
| Different judge model | The judge grades its own family | May be less skilled |
| Anchor set of human labels | Scores shift with no product change | Labels must be kept current |

### How to do it

1. Have two people grade the same 50 to 100 answers, and settle their differences. This is your reference set.
2. Run the judge on that set. Report how often it passes the answers people passed, and how often it fails the ones they failed. One overall percentage hides a judge that passes everything.
3. Run each pair in both orders and count the reversals.
4. Compare scores with answer length, then with which model wrote the answer.
5. Fix the one bias you found, and repeat step 2.
6. Re-run the same set after any change to the judge prompt, rubric or model.

### Exam Trap ⚠️

<div class="note-trap">Replacing the judge with a larger model to fix a bias. A bigger judge can still favour the first answer or the longer one, so diagnose the bias first.</div>

### Go deeper

- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

---

## 4.4 Experimental Design for Configuration Comparison

### Key Concept

**Compare two configurations on the same cases, several trials each, and look at the paired difference.**

A single run of each configuration mixes two kinds of noise: which cases you happened to pick, and how the model happened to answer that day. Good design separates them.

**Think of a taste test**: same plates, same tasters, several tastings, then compare plate by plate.

### Real use

A data scientist at an insurer wants to know if a reworded prompt beats the current one. She runs both on the same 60 cases, five trials each, and compares results case by case.

### How it works

Without this, a 5-point gain on one run gets shipped, and it vanishes the following week.

- **Same cases for both:** the shared list lets you compare differences case by case, which removes variation in case difficulty. Anthropic's statistics paper shows this tightens the error bar because models tend to get the same questions right and wrong.
- **Several trials per case:** average a case's trials before you compare. This shrinks run-to-run variance.
- **More cases versus more trials:** if most cases pass every time or fail every time, extra trials add little, so add cases. If many cases flip between runs, add trials. This follows from the variance split in the paper.
- **Report the uncertainty:** an error bar on the difference, and a power check on how large a gap your sample could ever detect.
- **Consistency needs its own metric:** with a 75% per-trial pass rate, passing 3 of 3 happens about 42% of the time (0.75³). Use pass^k when users expect it to work every time, pass@k when one success is enough.

```text
60 cases, prompt A 72%, prompt B 77%  (one trial each)
B wins 9 cases, A wins 6, 45 tie      difference 3 cases = 5 points
standard error of the difference ~ 6.4 points  ->  not separable from noise
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| More trials per case | Cases flip between runs | Costs calls, no new coverage |
| More cases | Results are stable per case | Labelling effort |
| pass^k | A user needs it to work every time | Falls fast as k grows |
| Stop and keep current | The gap sits inside the error bar | You forgo a possible gain |

### How to do it

1. Write down the smallest gain worth shipping, for example 5 points.
2. Run both configurations on the same cases. Change one thing only.
3. Give each case several trials, and average them per case.
4. Subtract case by case, then work out the average difference and its standard error.
5. Ship if the difference is clearly larger than the error, roughly twice its size. Otherwise add cases or keep the current version.

### Exam Trap ⚠️

<div class="note-trap">Declaring a winner from a 5-point gap on one run each. With 60 cases the error bar is wider than the gap.</div>

### Go deeper

- [A statistical approach to model evals](https://www.anthropic.com/engineering/statistical-approach-to-model-evals)
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

---

## 4.5 Root-Cause Isolation from Logs and Traces

### Key Concept

**Read the trace from the inputs forward, and name the first place the answer went wrong.**

A wrong answer is a symptom. The trace shows what was retrieved, what was sent, what the model did and what each tool returned. The first wrong step is the cause, and the fix belongs there.

**Think of a plumber tracing a damp patch**: the stain is on the ceiling, the leak is in the pipe upstairs.

![A decision chain that asks whether the needed text was in the context, whether tools returned the right values, whether the answer stayed within the text and whether the instructions were clear, naming the fault at each no.](/content/skillup/ccap/images/ccap-4-5-root-cause.svg)

### Real use

An engineer at a software vendor is told the help assistant quotes a wrong plan limit. She opens the trace, sees the retrieval step returned last year's pricing page, and fixes the index rather than the prompt.

### How it works

Guessing "the model hallucinated" sends a team to rewrite prompts for a problem that sits in search.

- **Retrieval failure:** the right text was never in the context. Fix chunking, ranking or freshness.
- **Hallucination:** the right text was there and the answer went beyond it. Require quotes or citations, allow "I don't know", and verify claims.
- **Prompt failure:** the instructions were ambiguous or clashed. Rewrite them.
- **Tool or subagent error:** a tool returned an error or a wrong value and the agent carried on. Fix the tool, its error message or the handling.
- **Model mismatch:** the context and instructions were fine but the task is beyond the tier. Change the tier or effort.

```text
step 1 search_docs("enterprise seat limit")  -> 3 chunks, top hit pricing-2025.md
step 2 model answer: "Enterprise allows 50 seats"   (pricing-2026.md says 250)
step 3 cited chunk: pricing-2025.md
=> retrieval failure: stale source ranked first; the model was faithful to it
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Fix the index or ranking | The needed text was absent or stale | Re-index takes time |
| Add citation and "I don't know" rules | Answer went beyond good context | Can raise refusals |
| Rewrite the prompt | Instructions were vague or clashed | Risk of over-constraining |
| Change tier or effort | The task is beyond the model | Higher cost and latency |

### How to do it

Ask these in order, and stop at the first "no".

1. Was the text needed for a right answer in the context? No: retrieval failure.
2. Did every tool return a correct value, and were errors handled? No: tool or subagent error.
3. Does the answer stay within that text? No: hallucination.
4. Would a new colleague read the instructions only one way? No: prompt failure.
5. Does a stronger tier, or more effort, get the same input right? Yes: model mismatch.

Then replay the trace with only that fault fixed. If the answer comes right, you have the cause.

### Exam Trap ⚠️

<div class="note-trap">Calling every wrong fact a hallucination. If the trace shows the model repeated a stale chunk faithfully, the fault is retrieval.</div>

### Go deeper

- [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

---

## 4.6 Cost and Latency Optimization

### Key Concept

**Find where the tokens and seconds go in the telemetry, then change that part and nothing else.**

Spend is usually concentrated: a big prefix repeated on every call, a model too large for easy requests, or work that did not need to be live. Optimising the wrong part costs quality and saves nothing.

**Think of a leaking tap versus a dripping one**: fix the one that fills the bucket.

### Real use

A platform engineer at a telecom firm sees a support bot billed for 620 million input tokens a day. She finds the same 12,000-token policy prefix sent on every call and puts a cache breakpoint after it.

### How it works

Downgrading the model is the reflex, and it cuts quality on hard cases while the repeated prefix keeps costing the same.

- **Read the usage fields:** `cache_read_input_tokens`, `cache_creation_input_tokens` and `input_tokens` add up to the total input. `input_tokens` counts only what follows the last breakpoint.
- **Caching:** a read costs a fraction of base input (0.05x on Opus and Sonnet 5.5 and 5.6, 0.1x on other models); a 5-minute write costs 1.25x.
- **Batch:** the Message Batches API gives a 50% discount for work that can wait.
- **Model tier and effort:** route easy requests to a smaller tier, and set effort from a sweep on your evaluations. Changing effort between calls can break a cache.
- **Streaming:** it does not cut tokens, but first words arrive sooner.

```text
50,000 calls/day, 12,000 cached prefix + 400 new tokens, Sonnet 5.6, warm cache
uncached:  50,000 x 12,400                    = 620M token-units
cached:    50,000 x (12,000 x 0.05 + 400)     =  50M
           + ~288 writes x 12,000 x 1.25      =   4.3M   -> about 54M (roughly 11x less)
telemetry of a broken cache: read 0, creation 12,000 on every call (a timestamp sits in the prefix)
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Cache the stable prefix | The same prefix repeats within minutes | Any change in the prefix misses |
| Batch | Nobody waits for the result | Not real time |
| Smaller tier for easy cases | Most traffic is simple | Needs a reliable router |
| Lower effort | An effort sweep shows no quality loss | May hurt hard cases |

### How to do it

1. Group a week of usage by feature, and split the tokens into cached reads, cache writes, fresh input and output.
2. Take the largest block. Ask whether it repeats, whether anyone is waiting for it, and whether it needs this model.
3. Repeats: cache it. Nobody waits: batch it. Easy work: try a smaller tier or lower effort.
4. Change one thing, then run the evaluation set again next to the cost figure.
5. Keep the change only if quality holds. Then take the next largest block.

### Exam Trap ⚠️

<div class="note-trap">Choosing streaming to cut cost. It improves perceived speed only; the tokens billed are the same.</div>

### Go deeper

- [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing)

---

## 4.7 Model Version Migration

### Key Concept

**Migrate on a schedule you set, with your own regression results, before the retirement date sets it for you.**

Each model ID is a fixed snapshot, so behaviour changes only when you change the ID. That gives you time, but not unlimited time. A deprecated model still works. A retired one fails.

**Think of moving house before the lease ends**: you choose the weekend, not the landlord.

### Real use

An engineering manager at a billing company gets a deprecation notice. She runs her regression set on the replacement, finds one format regression, and plans the move for the week her team has capacity.

### How it works

Without a plan, retirement day arrives and requests fail with a 404 `not_found_error`.

- **Read the timeline:** Anthropic gives at least 60 days' notice for publicly released models. Bedrock and the Google-managed service set their own retirement schedules, so check the dates for your platform.
- **Separate drift from hard failures:** behaviour differences need evaluation. Settings that current models reject (manual thinking budgets, sampling settings, prefilled replies, forced `tool_choice`) fail at once, so fix the code.
- **Pick the response that fits the evidence:**
  - **Pin:** stay on the current ID while it is still active and you need time.
  - **Re-tune prompts:** the regressions trace to wording the new model reads differently.
  - **Re-baseline evaluations:** the cases encode the old model's phrasing, not the business rule.
  - **Defer:** the date is far off and the gain is small.

```text
Decision record
Model X retires in 75 days. Candidate Y, 120-case regression set:
  task accuracy 91% -> 92%      format compliance 98% -> 89% (prefill no longer accepted)
  p95 latency 3.1 s -> 2.4 s    cost per 1,000 calls -6%
Decision: re-tune (replace prefill with a structured-output schema), re-run, ship by day 45.
Residual risk: 20 production-only edge cases not in the set. Mitigation: 10% canary.
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Pin | The model is active and you are not ready | A dated deadline still comes |
| Re-tune prompts | Regressions trace to instructions or format | Prompt work and a re-test |
| Re-baseline evals | Expected outputs encode old style, not the rule | Old and new scores are not comparable |
| Defer | Retirement is distant and gains are small | Risk grows as the date nears |

### How to do it

1. Look up the retirement date for your model on your platform, and count back from it.
2. Search the code for settings the new model rejects, and fix those first.
3. Run the regression set on both models with the same cases.
4. Sort every regression: a rejected setting, a wording the new model reads differently, or a test that only encoded the old style.
5. Choose pin, re-tune, re-baseline or defer, and write down the evidence, the date and the risk that remains.
6. Send a small share of traffic to the new model before the rest.

### Exam Trap ⚠️

<div class="note-trap">Treating "pin to the current version" as a permanent answer. A pin stops drift but not retirement, so it buys time only.</div>

### Go deeper

- [Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- [Model IDs and versions](https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions)

---

## Deep Dive: Making Evaluation, Testing, and Optimization Click

### 1. The connective narrative

This domain is one loop around a single idea: a number is only as good as what it measured. Lesson 4.1 asks what the suite left out. Lesson 4.2 asks whether you are testing the right slice of the business. Lesson 4.3 asks whether the grader itself can be trusted.

Lesson 4.4 turns a score into a comparison, and it shows that one run is a guess. Lesson 4.5 is the same discipline applied to a failure: name the first wrong step. Lessons 4.6 and 4.7 spend what you have learned, on cost and on a model move, without losing the quality floor you set earlier.

### 2. Worked scenario

> **Scenario.** A lender's assistant summarises loan documents for underwriters. The team wants to move to a cheaper tier and use a reworded prompt.
>
> 1. **Decision and criterion.** The decision is a release gate. The outcome is summaries underwriters accept without rework, so the bar is 90% accepted, grounded in the document, p95 under 4 seconds.
> 2. **Judge check.** The judge scored the new prompt 8 points higher, but its summaries were 40% longer. Swapping pair order changed 22% of verdicts. They fixed the rubric to reward correctness, then re-ran against 50 human-labelled summaries.
> 3. **Comparison.** On 80 cases, five trials each, cheaper tier plus new prompt showed +2 points with a paired standard error of 2.5. Not separable. Separately, the prompt alone showed +4 with error 1.8, and the tier alone showed -3.
> 4. **Trace.** The tier lost points on documents over 60 pages, where retrieval returned the wrong appendix, so it was a retrieval fault that the smaller model exposed.
> 5. **Decision.** Ship the new prompt on the current tier. Fix retrieval, then re-test the cheaper tier.

### 3. Memory aid

Six questions before you trust a number: **Decision** (what does it support?), **Gap** (which dimension is missing?), **Referee** (who checks the judge?), **Trials** (how many runs?), **Trace** (where did it first go wrong?), **Price and pin** (what does it cost, which model ID?).

### 4. Exam strategy for this domain

- Wrong options add volume: more cases, a bigger judge, a cheaper model, a longer prompt. Right options change what is measured or where the fault is fixed.
- The exam rewards a named bias with a matching correction, and a named fault with a fix at that stage.
- Watch for one-run comparisons and for pins offered as permanent.
- Five minutes before: find the first wrong step, and check what the number really measured.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Failure in production, suite was green | Find the missing dimension or grading target |
| Need an evaluation for a release decision | Derive the criterion from the business outcome, mix methods |
| Judge prefers first or longer answers | Swap order and require agreement; reward correctness, not length |
| Judge favours its own model's text | Use another judge model; check against human labels |
| Two prompts differ by a few points | Same cases, several trials, paired difference, error bar |
| Wrong answer with a trace to read | Retrieval, then faithfulness, then instructions, then tool, then tier |
| Bill is high, prefix repeats | Cache breakpoint after the stable prefix; check read and creation tokens |
| Work can wait | Batch at 50% off |
| Deprecation notice arrives | Run regression set; pin, re-tune, re-baseline or defer by evidence |
