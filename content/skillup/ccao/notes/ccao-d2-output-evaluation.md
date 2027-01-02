# D2: Output Evaluation and Quality Control

> **Exam weight**: 20% · **Questions**: 40 in the bank

## Overview

This is the heaviest domain. It covers judging what Claude produces before anyone relies on it: fitness for purpose, invented content, how much review an output needs, and adapting it for its reader and channel. The AI Fluency competency it exercises is **Discernment**, which means judging what comes back.

> 💡 **Human Angle**: Claude writes fluently whether or not it's right. Fluency is not evidence; the source is.

---

## 2.1 Output Evaluation and Fitness for Purpose

### Key Concept

**Check every output twice, against the request for gaps and against the source for errors, then classify it.**

Accuracy means every statement matches the source; completeness means everything you asked for is there. Fit for purpose adds relevance: does it do the job it's for?

**Think of checking a delivery against the order form**: every item present, and every item the right one.

![Output evaluation as a set of gates: every requirement covered, every fact supported by a source, numbers recomputed, and nothing important missing, before the output is ready to use.](/content/skillup/ccao/images/ccao-2-1-accuracy-completeness.svg)

### Real use

A procurement officer at a university asks Claude to summarise a 30-page catering framework agreement against her eight questions. Ticking off the questions shows the price-review clause was skipped, and checking against the agreement shows the notice period is wrong. She fixes both before anyone relies on the summary.

### How it works

A well-written status report reaches the steering group with one workstream missing and a budget total that doesn't match its own lines.

- **Completeness:** tick off each requirement. Ask Claude to list each requirement and where it answered it, then check that list yourself.
- **Accuracy and relevance:** check facts, names, dates and terms against the source, and recompute totals. Claude confirming its own totals isn't independent.
- **Classify the result:** **ready to use** (meets every requirement, checks out); **needs revision** (right material, fixable by better instructions or feedback); **needs human correction** (errors or judgement only a qualified person can put right).
- **Omissions:** ask what the reader will expect that isn't there.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Quick read-through | Your own low-stakes draft | Errors can slip through |
| Requirement-by-requirement check | It will be sent or used | A few minutes |
| Line-by-line source check | Figures, terms or names matter | Slowest, most reliable |

### How to do it

1. List the requirements and tick each one off.
2. Check facts against the source; recompute numbers.
3. Classify: use, revise with Claude, or hand to a human to correct.

### Exam Trap ⚠️

<div class="note-trap">Treating a fluent, confident summary as accurate lets a missing clause or wrong figure reach the reader, because confidence says nothing about correctness.</div>

### Go deeper

- [AI Capabilities and Limitations (Anthropic Academy)](https://anthropic.skilljar.com/ai-capabilities-and-limitations)
- [AI Fluency: Framework & Foundations (Anthropic Academy)](https://anthropic.skilljar.com/ai-fluency-framework-foundations)

---

## 2.2 Hallucination Detection and Verification

### Key Concept

**Be most suspicious of specifics that look authoritative, and verify against a source outside the conversation.**

A hallucination is confident content that isn't true or isn't in the source. Inconsistency is a contradiction inside the output; bias is one-sided framing or equal things described unequally. Claude checking itself is the same source checking itself.

**Think of a journalist's two-source rule**: a story runs only when independent sources confirm it.

![A mock Claude-drafted article with its red flags marked: an unsupplied statistic and an unsourced quote as possible hallucinations, two launch dates that disagree as an inconsistency, and wording that assumes engineers are men as bias; asking Claude how confident it is does not count as a check.](/content/skillup/ccao/images/ccao-2-2-red-flags.svg)

![The fact-checking path: a claim is matched to a quoted passage or cited source, the source is opened and checked for the same date, units, region and currency, and the claim is kept, corrected or removed; asking Claude whether it is sure, or asking again, is not a check.](/content/skillup/ccao/images/ccao-2-3-fact-check.svg)

### Real use

A sustainability lead at a furniture maker checks a recycled-timber emissions saving before it goes in a brochure. She asks Claude for the source and exact passage, opens it, checks the year, units and region match, and confirms the figure with a second independent source.

### How it works

A briefing repeats an unsupplied statistic and section number, and three later documents copy both before anyone checks.

- **Signals:** exact citations, statistics, quotes, links and names you didn't provide; two figures for one thing; a changing date; equal results described unequally. Reconcile against the source, never average or keep the flattering figure.
- **Ground it:** give the source, ask for the exact passage behind each claim, and allow "not stated" or "I don't know". A self-rating of confidence is no evidence.
- **Open the source:** web search and Research (see 3.1) give citations you can open. Check the same date, units, product, region and currency.
- **Confirm independently:** second source for high-stakes facts; recompute numbers. Correct or remove what you can't confirm.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Spot-check high-risk specifics | Routine internal output | Misses subtle errors |
| Check every claim, open every source | External or published content | Time-consuming |
| Like-for-like comparison, second reviewer | Output describes or rates people | Needs records and a reviewer |

### How to do it

1. Highlight every citation, figure, name, date and quote.
2. Ask for the passage behind each; open the sources and check they're comparable.
3. Confirm key facts with a second source; fix or cut the rest.

### Exam Trap ⚠️

<div class="note-trap">Taking Claude's "yes" to "are you sure?" or its high self-rated confidence as confirmation lets an invented citation through, because the same model produced both.</div>

### Go deeper

- [Enable and use web search](https://support.claude.com/en/articles/10684626-enable-and-use-web-search)
- [Use research on Claude](https://support.claude.com/en/articles/11088861-use-research-on-claude)

---

## 2.3 Review Depth and Escalation

### Key Concept

**Scale review to the consequence of error and who is accountable; the more that rides on it, the more qualified the reviewer.**

Ask who will see it and what happens if it's wrong. Internal drafts tolerate a light check; anything external carries your name and needs a full one. Claude doesn't share accountability: the person who sends it owns it.

**Think of the "four eyes" rule in finance**: bigger payments need more sign-offs.

![A review ladder that rises with the stakes: your own read for personal notes, a quick author check for internal updates, a sample review for routine high-volume replies, and full review by a qualified person for decisions about money, health, legal rights or jobs, who must have authority to change it and must tell the person AI was involved; disclaimers, spelling checks and Claude's own uncertainty flags are not review.](/content/skillup/ccao/images/ccao-2-4-review-matrix.svg)

### Real use

A claims team lead at a home insurer sets three levels: a self-check for internal shift notes, her own review of customer letter templates before use, and a qualified claims handler with authority to change each decline letter. The customer is told AI helped draft it.

### How it works

A team skips review on Claude-drafted refund letters because "it's usually right", and a wrong amount reaches forty customers.

- **Internal draft v external delivery:** an internal working draft can be checked by its author; anything leaving the organisation is verified against sources first.
- **Expertise:** health, legal or financial content needs someone qualified. For uses affecting health, legal rights, finances, livelihood or essential services, Anthropic's Usage Policy calls for a qualified reviewer who can change the outcome, and for telling the person AI was involved.
- **Volume and risk together:** sample routine output, but fully review a risky category such as refunds. A new use gets more review until it earns trust.
- **Not review:** a spelling check, a disclaimer, or replying only where Claude flags doubt.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Author's quick check | Internal, low-stakes draft | Small errors slip through |
| Sample review | Routine, high-volume output | Rare errors get through |
| Full review by a qualified person | External, regulated or people-affecting | Slower; needs that person |

### How to do it

1. Ask who sees it, what happens if it's wrong, and who answers for it.
2. Match the review level; independently verify facts, figures and names.
3. Escalate high-risk work to a qualified person with authority.

### Exam Trap ⚠️

<div class="note-trap">Skipping review on customer letters because "Claude is usually accurate" means a customer finds the first error, and the sender, not Claude, answers for it.</div>

### Go deeper

- [Usage Policy](https://www.anthropic.com/legal/aup)
- [2026 Usage Policy update](https://www.anthropic.com/news/2026-usage-policy-update)

---

## 2.4 Output Adaptation and Format Selection

### Key Concept

**Keep the facts fixed, and choose the audience and format by what happens to the output next.**

Each reader needs a different length, vocabulary and call to action, but the facts never change between versions. Read once means inline; keep, edit or share means an artifact or file; feeding a system means structured data.

**Think of sticky notes, a report and a spreadsheet**: each suits a different next step.

![One checked survey figure rewritten for three readers: a trustee summary with the decision needed, a volunteer briefing in plain words, and a leaflet line for members, each stating the same figure in different language and length.](/content/skillup/ccao/images/ccao-2-5-audiences.svg)

![Messy sign-up emails are first grouped, ordered and de-duplicated, then the same information is shown three ways: a one-line inline answer to read once, a rota artifact the team keeps editing, and CSV rows for the volunteer system.](/content/skillup/ccao/images/ccao-2-6-formats.svg)

### Real use

A research manager at a charity for older people turns one set of survey findings into a trustee summary, a volunteer briefing and a plain-language leaflet, then checks all three state the same figures. A volunteer coordinator at a festival picks an inline answer for a capacity question, an artifact rota the team edits, and a CSV for the volunteer system.

### How it works

One 12-page incident report goes to the board, the support team and customers; the board stops at page two and customers get jargon.

- **Name the audience** and what they must do next; adjust length, vocabulary and tone. Compare 2–3 versions against the reader, combine the best parts, then edit into your own voice and own what goes out.
- **Curate first:** group, order, de-duplicate and summarise before choosing a format.
- **Inline or artifact:** inline for a quick read; an artifact or file (Word, Excel, PowerPoint, PDF) for work you'll keep editing or share. Files need Code execution and file creation.
- **Exact computation:** when numbers must be exact, have Claude run code and return the result, not estimate it in prose. A Skill can produce a standard document in a fixed layout; install Skills only from trusted sources.
- **Structured data:** a table or CSV, one row per item and one column per field.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Inline | Read once and move on | Hard to reuse |
| Artifact or downloadable file | Team edits or shares it | Needs the setting on; check export |
| Code-executed result or table/CSV | Exact figures, or a system will use it | Less readable; verify the method |
| Skill-produced document | A house layout repeats | Depends on a trusted Skill |

### How to do it

1. List each audience and its next action; decide what happens to the output.
2. Ask for that format, naming columns or sections.
3. Check every version states the same figures.

### Exam Trap ⚠️

<div class="note-trap">Simplifying a version by rounding figures or dropping caveats changes the facts, and asking for a polished report when data is headed for a spreadsheet means someone retypes every row.</div>

### Go deeper

- [What are artifacts and how do I use them?](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them)
- [Create and edit files with Claude](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)

---

## Deep Dive: Making Output Evaluation Click

### 1. The connective narrative

This domain is Discernment. Lesson 2.1 judges the output against the request and the source, and sorts it into ready, revise or human correction. Lesson 2.2 hunts the content most likely to be invented and confirms it outside the conversation.

Lesson 2.3 decides how much judging an output needs and by whom, because the person who sends it is accountable. Lesson 2.4 judges fit: the right reader and the right shape. Running through all four is one refusal: fluency is the thing Discernment won't trust.

### 2. Worked scenario

> **Scenario.** A regulatory affairs associate at a pharmacy chain turns new guidance on medicine storage into instructions for 120 stores.
>
> 1. **Checking the summary.** She asked for the passage behind each of 14 instructions rather than asking Claude to confirm itself. One temperature range had no supporting passage, so she removed it.
> 2. **Two fridge-check frequencies.** Daily in one place, weekly in another. Keeping the stricter one could still be wrong, so she reconciled against the source: daily.
> 3. **Review level.** The instructions change what staff do with medicines and go out externally to stores, so the superintendent pharmacist reviewed them before release.
> 4. **Format.** Managers got a checklist artifact they can keep up to date, and the stock system got a CSV of the 38 affected products.

### 3. Memory aid

Before anything leaves your hands, ask: **"What has this been checked against?"** and **"Who is qualified to sign it off?"**

### 4. Exam strategy for this domain

- Tempting wrong answers trust signals that aren't evidence: confidence, fluency, length, a disclaimer, or Claude checking itself.
- Right answers check against an authoritative source, scale review to stakes and accountability, and keep facts fixed across versions.
- Five minutes before the exam: find the source, then find the right reviewer.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Output against its request | Tick off requirements; classify ready, revise or human correction |
| Confident citation or section number | Check it in the official text |
| Tempted to ask "are you sure?" | Not verification; check an outside source |
| Two figures disagree | Reconcile against the source |
| Equal results described unequally | Treat as bias; correct it |
| Internal draft v external delivery | Author check v verified against sources |
| Decision affects money, health, rights or job | Qualified person with authority; tell them AI was involved |
| Same findings for different readers | One version each, same facts |
| Exact figures needed | Code-executed result, then verify |
| Data going into a spreadsheet | Table or CSV, one row per item |
