# D6: Responsible Use, Data Protection, and Governance

> **Exam weight**: 17% · **Questions**: 33 in the bank

## Overview

This domain is about using Claude responsibly at work: which uses are fine, which need safeguards and which are off-limits; how to handle sensitive and regulated data; and how to read usage against your organisation's policy and the ethics of being open and owning the result. The AI Fluency competency it exercises is **Diligence**, taking responsibility for how AI is used.

> 💡 **Human Angle**: Most AI incidents at work aren't dramatic. They're a spreadsheet of customer data pasted into the wrong place, or an AI-drafted decision nobody checked.

---

## 6.1 Use-Case Appropriateness

### Key Concept

**Who is affected, and what happens if Claude is wrong, decides whether you go, add safeguards, or stop.**

Drafting, summarising and research are fine when a person owns the result. Decisions about people need more: the Usage Policy requires a qualified person who can change the recommendation, and the person affected must be told AI was involved. **Think of traffic lights.** Green means go, amber means go with safeguards, and red means stop.

![Three zones of use: green for drafting, summarising and research with a human owner; amber for anything affecting health, money, legal rights, livelihood, housing or education, which needs a qualified person with authority to change the outcome and disclosure to the person affected; red for prohibited uses; a decision wholly in the person's favour may not need review first where the law allows.](/content/skillup/ccao/images/ccao-6-1-use-zones.svg)

### Real use

A citizens' advice charity drafts outreach leaflets with Claude (appropriate). For hardship-grant cases, Claude summarises, an adviser decides and the client is told AI helped (with safeguards). A plan to auto-reject applications below a score is stopped (inappropriate).

### How it works

Letting Claude score applications and reject anyone below 60 puts decisions about people's money where no qualified person reviews them.

- **Appropriate (green):** a person reviews and owns the result, and a mistake would do little harm.
- **Appropriate with safeguards (amber):** anything affecting health, legal rights, finances, livelihood, housing, education or essential services. A qualified person reviews before anyone acts, can change it and stays responsible; the person affected is told. Signing without reading isn't meaningful review. Where the law allows, a decision wholly in the person's favour needs no review first; a partial approval does.
- **Inappropriate (red):** uses the Usage Policy or your organisation prohibits, or that need a certainty nobody qualified can check.
- **Third-party Skills and connectors:** treat them as code you are trusting. A Skill can carry hidden instructions (prompt injection) and a connector can send data out, so install only from trusted sources and read the bundled files first, even from a colleague.
- **Write the rationale:** record the zone, the reason and the safeguard, so the decision can be reviewed.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Appropriate | Low impact, and a person owns the result | Still review before use |
| Appropriate with safeguards | It affects someone's health, money, rights or livelihood | Slower; needs a qualified person |
| Inappropriate | Prohibited, or certainty is required | Do it another way |

### How to do it

1. Ask who is affected, what happens if it's wrong, and whether any Skill or connector is trusted.
2. Place the use in a zone and write a one-line rationale.
3. For amber, name the qualified person and the disclosure. A better prompt is not the fix.

### Exam Trap ⚠️

<div class="note-trap">Trying to fix an automated decision about people with a better prompt misses the point. The requirement is a qualified person who makes the call.</div>

### Go deeper

- [Usage Policy](https://www.anthropic.com/legal/aup)
- [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

---

## 6.2 Data Protection in Practice

### Key Concept

**Decide what data may leave your hands before you paste it, not after.**

Once a file is uploaded it has been shared, and no later instruction takes it back. So classify the data, check the rules and plan, then share only what the task needs. **Think of photocopying for an outside meeting.** You black out what the room doesn't need first.

![A membership spreadsheet with the name, email, date of birth and health columns struck out and a non-identifying member key kept alongside club, month and type; before uploading, identify the data, check the rules and plan, and keep only what the task needs, because asking Claude to forget it or using incognito afterwards is not a control.](/content/skillup/ccao/images/ccao-6-2-data-check.svg)

### Real use

A gym chain's marketing analyst wants churn by club from an export holding names, emails, dates of birth and health answers. She keeps only club, month and membership type, drops the health column, and works in the company's Team workspace.

### How it works

Upload the full export and the identities and health answers you didn't need are in a chat; asking Claude to forget them isn't a control.

- **Classify:** personal, sensitive (health, financial), confidential, regulated or public. "It's only internal analysis" isn't an exemption. Your organisation's policy says what laws such as GDPR or HIPAA mean for you.
- **Minimise and anonymise:** keep only the columns the task needs, and swap names, emails and account numbers for a non-identifying key so records still group.
- **Check free text:** comment and notes fields hide identities ("Spoke to Mrs Patel at number 12"). Redact or drop them, not just the name column.
- **Code-executed analysis:** uploads go to a code environment. Hidden instructions in a file or site can trick Claude into sending data out, and connectors can send data even when network access is off. Upload only what the analysis needs, from sources you trust.
- **Memory and incognito:** memory saves as you chat, and deleting a chat doesn't delete its memories. Incognito stays out of history and memory but is kept at least 30 days and, on Team and Enterprise, appears in exports. It changes nothing about what you disclose. In a Project, turn memory off from the + menu before the first message.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Minimise and anonymise first | The task doesn't need identities | A small preparation step |
| Approved workspace only | Policy allows the data in one plan only | May lack features |
| Don't upload | Policy forbids it, or identity is essential and unapproved | Do it another way |
| Ask the policy owner | You can't tell which rule applies | A short delay |

### How to do it

1. Identify the kind of data; check policy and plan.
2. Remove identifiers, including in free text.
3. Upload only in the approved workspace.

### Exam Trap ⚠️

<div class="note-trap">Pasting the full export and asking Claude to forget it afterwards is too late. The data left your hands at upload, and incognito doesn't undo it.</div>

### Go deeper

- [Is my data used for model training? (consumer plans)](https://privacy.claude.com/en/articles/10023580-is-my-data-used-for-model-training)
- [Use incognito chats](https://support.claude.com/en/articles/12260368-use-incognito-chats)

---

## 6.3 Policy, Ethics, and Diligence

### Key Concept

**Compare what people actually do with what policy says, name the gap, and fix the cause: the rule or the skill.**

Policies set which tools, data and uses are approved and how AI use is disclosed. Accountability never moves to the tool: be open about AI's role, check fairness to people affected, and own what you send. **Think of a ghostwriter's client.** Whoever signs the letter answers for it.

![A decision path for policy questions: if the policy covers the tool, data and use, follow it in the approved workspace; if a setting or connector blocks legitimate work, request it through the proper route; otherwise ask the policy owner before acting, never using a personal or colleague's account or asking Claude to interpret the policy.](/content/skillup/ccao/images/ccao-6-3-policy.svg)

### Real use

A law-firm paralegal is tempted to use her personal account because the firm hasn't enabled a document connector. Policy keeps client matters in the firm's Enterprise workspace, so she works there, uses "Request" for the connector, and follows the client-disclosure rule.

### How it works

Someone copies client files into a personal account "because it has the feature", and the firm's data is now outside every control it set up.

- **Compliance gaps:** personal accounts, ignored admin settings and browser workarounds. Admin settings are decisions, not bugs; use "Request" instead.
- **Silence isn't permission:** ask the policy owner, not Claude.
- **Ethical risks:** hiding AI's role is a transparency failure. For fairness, compare how outputs describe different groups, fix the wording, then recheck other outputs; a disclaimer fixes nothing.
- **Diligence lapses:** sending unchecked output, skipping disclosure or review, pasting content you have no right to use. "The AI wrote it" doesn't move responsibility.
- **Policy gap v training gap:** if the policy doesn't cover the case or contradicts itself, it's a *policy gap*: the owner writes or clarifies the rule. If the policy is clear and people still break it, or don't know it, it's a *training gap*: teach the rule and check understanding.
- **Corrective action:** match it to the cause, and to the reach: fix the output, then the rule or training, then recheck similar work.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Clarify or write policy | The rule is missing or unclear | Takes owner time |
| Train and coach | The rule is clear but not followed | Needs follow-up checks |
| Request a change | A setting blocks legitimate work | Takes time to approve |
| Stop and escalate | Data has left the approved workspace | Reported, not hidden |

### How to do it

1. Describe the observed behaviour against the policy.
2. Decide: compliance gap, ethical risk or Diligence lapse; policy gap or training gap.
3. Apply the corrective action that closes that gap, then recheck.

### Exam Trap ⚠️

<div class="note-trap">Retraining staff when the policy itself is silent leaves the gap open, and rewriting the policy when it is clear and ignored changes nothing.</div>

### Go deeper

- [Use connectors to extend Claude's capabilities](https://support.claude.com/en/articles/11176164-use-connectors-to-extend-claude-s-capabilities)
- [AI Fluency: Framework & Foundations](https://anthropic.skilljar.com/ai-fluency-framework-foundations)

---

## Deep Dive: Making Responsible Use Click

### 1. The connective narrative

This domain is Diligence: taking responsibility for how AI is used. It asks "should we, and how safely?" before "how?". Each lesson answers one part.

Sorting the use (6.1) comes first, because it decides how much human control a task needs, and whether a borrowed Skill or connector can be trusted. Then comes the data (6.2): what may go in at all, and in what form. Policy, ethics and diligence (6.3) checks real behaviour against the local rulebook and asks whether the fix is a better rule or better habits.

### 2. Worked scenario

> **Scenario.** A recruitment agency's compliance lead reviews a proposal to use Claude on 340 applications for a client's 12 warehouse-supervisor roles.
>
> 1. **Classify.** "Claude ranks them and the top 10 go forward" leaves nobody qualified to change the outcome, so it's inappropriate as written. "Claude summarises each CV against the client's criteria and a consultant decides" is appropriate with safeguards, and candidates are told AI assisted. *Rationale written down.*
> 2. **Data.** Dates of birth and photos are removed; the free-text "notes" column is dropped because it names referees; candidates get non-identifying keys; work happens in the Enterprise workspace.
> 3. **Observed pattern.** A pilot of 60 summaries shows weaker wording for candidates with career breaks, and two consultants used a personal account for speed.
> 4. **Gap.** The policy already says Enterprise only, so the personal account is a training gap: brief the team. The fairness issue is a missing rule, a policy gap: add a fairness check to the review checklist and recheck the last 50 summaries.

### 3. Memory aid

**ZONE**: **Z**one the use (appropriate, safeguards, inappropriate) · **O**nly approved data and workspace · **N**otify the people affected · **E**thics: own it, check fairness, fix the right gap.

### 4. Exam strategy for this domain

- Wrong answers put speed first: upload as is, use a personal account, let Claude decide, assume silence means yes, rely on incognito, or retrain when the rule is missing.
- Right answers minimise first, use the approved workspace, keep a qualified person in the loop, disclose, ask the policy owner, and match the fix to the cause.
- Five minutes before: "If a person could be hurt by a wrong answer, a qualified person decides."

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Automated decision about people | A qualified person with authority to change it, plus disclosure |
| Decision wholly in the person's favour | Review may not be needed first where the law allows; partial approvals still need it |
| Skill or connector from outside | Install only from trusted sources; read bundled files first |
| Export with identifiers | Keep only the needed columns; non-identifying keys; clean free text |
| "Tell Claude not to retain it" | Not a data control; shared at upload |
| Incognito | Out of history and memory; kept at least 30 days; in Team and Enterprise exports |
| Personal account has more features | Use the approved workspace and Request the feature |
| Policy doesn't mention the case | Ask the policy owner (policy gap) |
| Policy is clear, people ignore it | Training and follow-up (training gap) |
| "The AI is responsible" | No; the sender and organisation are |
