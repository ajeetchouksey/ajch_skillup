# D4: Workflow Design and Integration

> **Exam weight**: 18% · **Questions**: 36 in the bank

## Overview

This domain moves from single tasks to ways of working. Lesson 4.1 covers a whole research, analysis or planning deliverable, 4.2 decides which steps Claude should carry, 4.3 makes a recurring task repeatable and hands it on, and 4.4 explains honestly what Claude adds. It exercises two AI Fluency competencies: **Delegation** (deciding what to give AI) and **Diligence** (taking responsibility for how it's used).

> 💡 **Human Angle**: The best Claude workflows rarely start as a big redesign. They start with one annoying step that someone stopped doing by hand.

---

## 4.1 End-to-End Deliverable Workflows

### Key Concept

**Use Claude at every stage of a deliverable, and have people confirm each stage before the next builds on it.**

A research, analysis or planning deliverable moves through four stages: requirements, cited research, data analysis, and a plan. Claude can speed each one, but it knows only what you give it or what it can reach.

**Think of a sharp analyst at each stage**: tidy work, plus the questions nobody answered.

![From messy input to a decision: notes, emails and interviews are turned by Claude into grouped requirements, contradictions and open questions, which people confirm before choosing what to automate, what to augment and what to keep human.](/content/skillup/ccao/images/ccao-4-1-requirements.svg)

### Real use

A business analyst in city parking services turns notes from six resident-permit interviews into grouped requirements, two contradictions about the renewal window and seven open questions. After follow-up calls, Research gathers how other councils handle renewals, and code execution analyses a year of permit data. A phased plan follows.

### How it works

A team builds from Claude's tidy requirements list unchecked, and finds in week three that two departments meant different approval limits.

- **Requirements:** extract needs, constraints and people affected; flag contradictions and open questions and take them back to stakeholders. Set success criteria before anything changes.
- **Research:** several linked searches (paid plans, web search on). Open the sources your key facts rest on and confirm prices and availability with the supplier.
- **Data analysis:** upload the file and let code execution calculate, rather than reading figures off by eye (setting on). Ask for the method, check a few results by hand, and upload only the columns needed (see 6.2).
- **Plan:** give goal, deadline, team and dependencies; get steps, owners, risks and open questions. The people doing the work test it, and Claude commits nobody to dates.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Claude organises raw input | Lots of unstructured notes | Must confirm with people |
| Research | Current facts across many sources | Slower; open the sources |
| Code execution | Numbers must be calculated from real data | Check the method and a few results |
| Planning prompt | Turning findings into steps | Only as good as the constraints you give |

### How to do it

1. Ask for requirements, conflicts and open questions; confirm them.
2. Research and analyse, verifying sources and a sample of results.
3. Synthesise into a plan and test it with the team.

### Exam Trap ⚠️

<div class="note-trap">Treating Claude's requirements list as final skips the stakeholders, so the contradictions it flagged as questions become built-in mistakes.</div>

### Go deeper

- [Use research on Claude](https://support.claude.com/en/articles/11088861-use-research-on-claude)
- [Create and edit files with Claude](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)

---

## 4.2 Delegation and Workflow Redesign

### Key Concept

**Judge each step of a workflow by its consequences, then assign it: AI-executed, human-retained or human-reviewed.**

Four questions decide it: can the step be undone, how high are the stakes, does it need human judgement or empathy, and who is accountable? Start by augmenting one step and measure it; redesign the process only when the evidence supports it.

**Think of adding a dishwasher before redesigning the kitchen.**

![Two paths: augmenting adds Claude to one step of the existing workflow, such as drafting the weekly report from notes, while redesigning changes the process itself once the gains are proven.](/content/skillup/ccao/images/ccao-4-4-augment-redesign.svg)

### Real use

A lettings agency sorts incoming maintenance requests by type, which is AI-executed because it is reversible, low in stakes and sampled weekly. Claude drafts tenancy-renewal letters for an agent to check and send (human-reviewed). Telling a tenant about a rent increase after a bereavement stays human-retained.

### How it works

A department rebuilds its reporting around Claude in week one, drops the review step to save time, and can't tell which change caused the first wrong figures.

- **AI-executed:** reversible, low stakes, well defined, spot-checked afterwards.
- **Human-reviewed:** Claude drafts, a named person checks before anything leaves or changes. Use it where errors are costly or the output goes outside.
- **Human-retained:** decisions needing judgement or empathy, or where a person must be accountable: dismissals, complaints, advice on someone's rights.
- **Over-delegation:** an irreversible or high-stakes step with no review, a sensitive conversation handed to Claude, or nobody accountable for the result. Accountability stays with a person whatever Claude did.
- **Measure, then redesign:** record time, quality and rework before and after. If a step gets slower or worse with Claude, narrow or remove its role there.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| AI-executed | Reversible, low stakes, easy to sample | Needs spot checks |
| Human-reviewed | Costly errors or external output | Review time remains |
| Human-retained | Judgement, empathy or accountability needed | No time saved |
| Redesign the process | Augmenting proved its value and steps exist only because of manual limits | Change for the whole team |

### How to do it

1. Map today's steps and pick one frequent, easy-to-check step.
2. Score each step on reversibility, stakes, judgement and accountability.
3. Measure before and after; redesign only on evidence, keeping checks that matter.

### Exam Trap ⚠️

<div class="note-trap">Removing the human review step to speed up a redesigned process trades a time saving for errors nobody catches.</div>

### Go deeper

- [AI Fluency: Framework & Foundations (Anthropic Academy)](https://anthropic.skilljar.com/ai-fluency-framework-foundations)
- [Claude 101 (Anthropic Academy)](https://anthropic.skilljar.com/claude-101)

---

## 4.3 Repeatable Workflow Design

### Key Concept

**Make a recurring task repeatable by moving what varies into shared setup, so any user gets the same result.**

A task done by hand or by fresh prompting gives a different result each time and for each person. Projects, Skills, connectors and code-executed steps hold the instructions, method and sources in one place. Faster but worse isn't an improvement.

**Think of a well-organised kitchen**: ingredients prepped, recipe written down, and any cook can follow it.

![Before and after: fifteen messages a day that re-paste the same policy become a cached Project, batched questions, a lighter model for summaries and a weekly quality sample; if quality holds the change stays, and faster but worse is not an optimisation.](/content/skillup/ccao/images/ccao-7-3-optimize.svg)

### Real use

A travel coordinator at an engineering consultancy sent about 15 messages a day about the same policy. She moved the policy into a Project, put the request format in its instructions, batched each traveller's questions and started a weekly quality sample. When she changed teams, a colleague took over from her written handover note.

### How it works

Pasting the same brief into every new chat means each colleague gets a slightly different answer, and nobody knows which version is right.

- **Build the parts:** a Project for instructions and knowledge, a connector for live sources (see 5.2), a code-executed step where numbers must be exact, and a Skill for a fixed procedure or document format.
- **Same result every time:** fix the output format, keep the method in one place and batch related requests. Use a lighter model for simple, frequent steps (see 3.2). Sample quality after every change.
- **Skills can change without the Project changing:** people using a shared Skill get the updated version at next use, while an owner-published Skill stays on its approved version until a new one is approved. Install Skills only from trusted sources and read the bundled files first, even from a colleague.
- **Hand it over:** write down the purpose, inputs, steps, where the Project and Skill live, the review checkpoints and known limits. Give the new owner edit access (Project sharing has "Can view" and "Can edit"), and make sure one person owns each part.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Project with instructions | The same context across many chats and users | Needs maintaining |
| Skill | A procedure or document format must be identical | Someone owns its versions |
| Connector | Live material changes often | Access and data exposure to manage |
| Code-executed step | Exact calculation each run | Check the method |

### How to do it

1. List what varies between runs and users, and what should never vary.
2. Move the fixed parts into the Project, Skill or code step.
3. Sample results across two users, then write the handover note.

### Exam Trap ⚠️

<div class="note-trap">Keeping the workflow in one person's head, chat history or private prompts leaves it unrepeatable the day they move on.</div>

### Go deeper

- [Provision and manage Skills for your organisation](https://support.claude.com/en/articles/13119606-provision-and-manage-skills-for-your-organization)
- [How can I create and manage projects?](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)

---

## 4.4 Capability Communication

### Key Concept

**Show measured results on real work, and say plainly what Claude can't do and who checks it.**

Stakeholders trust evidence, not enthusiasm. State value as a before-and-after measure, state limits in the same conversation, and name the human oversight that stays. Understating is also a failure: it hides real gains.

**Think of a good pilot report**: what worked, what didn't, and what happens next.

![A balanced stakeholder message: measured value such as time saved and consistency on real tasks, stated limits such as errors and knowledge gaps, the safeguards in place such as human review, and the recommended next step.](/content/skillup/ccao/images/ccao-4-5-communicate.svg)

### Real use

An IT service-desk manager at a hotel group presents an eight-week pilot of Claude-drafted knowledge articles. Drafting time fell from 3 hours to 1, three errors were caught in review, editors still check everything, and Claude can't see the ticket system. She recommends extending the pilot to the guest Wi-Fi FAQs.

### How it works

A pilot is sold to leadership as "removing the need for review", and the first error that reaches a client ends the programme.

- **Baseline, then measure:** the same tasks before and after, shown with real examples, including corrected ones.
- **Limits:** confident errors, and knowing only what it's given or can reach. It doesn't automatically know last week's decisions or read everyone's email.
- **Oversight and outcomes:** who reviews what, and which data rules were followed. Promise a realistic range, not "always accurate" and not "can't be trusted".
- **The ask:** a clear recommendation to extend, adjust or stop. Competitors' use and future possibilities aren't evidence.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Metrics plus examples | Asking for adoption or budget | Needs a baseline first |
| Live demo on real work | Stakeholders are sceptical | Can go wrong live; rehearse it |
| Written limits and safeguards | Others will rely on the output | Less exciting, more trusted |

### How to do it

1. Capture a baseline before Claude joins the work.
2. Report measured results with real examples, including fixes.
3. State limits and oversight, then recommend a next step.

### Exam Trap ⚠️

<div class="note-trap">Promising that Claude "is always accurate" damages trust the first time it's wrong. Playing its value down is also a miss.</div>

### Go deeper

- [AI Capabilities and Limitations (Anthropic Academy)](https://anthropic.skilljar.com/ai-capabilities-and-limitations)
- [AI Fluency: Framework & Foundations (Anthropic Academy)](https://anthropic.skilljar.com/ai-fluency-framework-foundations)

---

## Deep Dive: Making Workflow Design Click

### 1. The connective narrative

This domain runs on two AI Fluency competencies. **Delegation** is deciding what work to give AI and how: 4.1 shows Claude across a whole deliverable, 4.2 decides which steps it carries and which stay with people, and 4.3 turns a proven step into a shared, repeatable setup.

**Diligence** is taking responsibility for how AI is used. Lesson 4.4 is Diligence in public: honest results, honest limits and named oversight. The thread is evidence: confirm before you build, measure before you redesign, write it down before you hand it over, and report what you measured.

### 2. Worked scenario

> **Scenario.** A primary-school business manager spends 6 hours a week on trip letters and payments.
>
> 1. **Where to start.** Redesigning all parent communication would change too much at once. She chose one step, chasing unreturned consent forms: frequent, reversible and easy to check. Claude drafts the reminders and she approves them (human-reviewed).
> 2. **Assigning the rest.** Sorting replies into "returned" and "missing" is AI-executed with a weekly sample. A call with a parent about a family's circumstances is human-retained, since it needs empathy and she is accountable.
> 3. **Evidence.** She measured four weeks before and four after. Her time fell from 6 hours to 2, and review caught one wrong date.
> 4. **Repeatable and handed on.** The instructions and letter format went into a Project, so the office manager gets the same result. A handover note names her as owner of the Project.
> 5. **Report.** She told governors the time saved, the error caught, and that Claude can't see the payment system.

### 3. Memory aid

**S-M-O-A**: Stage it (deliverable stages, people confirm), Measure it, Own it (reversibility, stakes, judgement, accountability; handover), Ask honestly (results and limits).

### 4. Exam strategy for this domain

- Wrong answers jump too far: automate everything, redesign on day one, drop review, leave the workflow in one person's chat, or promise no errors.
- Right answers start small, classify each step, measure, keep a person accountable, write the workflow down and tell the truth about limits.
- The sentence to carry in: "Small, measured, owned, and honest."

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Messy interview notes | Ask for requirements, conflicts and open questions; confirm with people |
| Current facts across many sources | Research, then open the sources your facts rest on |
| Exact figures from a file | Code execution; check the method and a sample |
| Findings to act on | Synthesise into a plan; the team tests it |
| Assigning a step | Reversibility, stakes, judgement or empathy, accountability |
| Costly or external output | Human-reviewed |
| Sensitive or accountable decision | Human-retained |
| First rollout | Augment one step and measure it |
| Recurring task that varies by user | Project, Skill or code step; fixed output format |
| Handing a workflow on | Written note, named owner, edit access |
| Pitching to leadership | Measured results, honest limits, named oversight, clear ask |
