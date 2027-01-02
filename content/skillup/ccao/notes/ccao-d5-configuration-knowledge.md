# D5: Configuration and Knowledge Management

> **Exam weight**: 15% · **Questions**: 30 in the bank

## Overview

This domain is about setting Claude up once so good results repeat: a Project with instructions, knowledge, Skills and scoped memory; uploads and connectors; standing instructions; and the upkeep that stops a setup going quietly wrong. It exercises the AI Fluency competency of **Description**, written down once so every chat starts from it.

> 💡 **Human Angle**: A well-set-up Project means nobody re-explains the house style again, until someone forgets to update it.

---

## 5.1 Project Configuration

### Key Concept

**A Project bundles instructions, knowledge, Skills and memory so every chat in it starts from the same context.**

Instructions set how Claude behaves; knowledge is the files every chat can use. Chats inside a Project don't share their conversations, and each Project keeps its own memory, so unrelated work streams stay apart. **Think of it as a team binder**: the rules on page one and the reference material behind them.

![A Project stacks three layers: instructions that set behaviour for every chat, knowledge files that every chat can use, and the chats themselves, which share the knowledge but not each other's conversation.](/content/skillup/ccao/images/ccao-5-1-project.svg)

### Real use

A theatre's front-of-house manager builds a "Box office help" Project. Instructions set role and tone and say "refer to duty manager" when the policy is silent; knowledge holds the ticket terms and seating notes. She shares it "Can view" with twelve staff, who now answer from the same rules.

### How it works

An agent agrees a refund exception in one chat; next morning a colleague's chat in the same Project knows nothing about it.

- **Pick the right home:** a rule about behaviour is an *instruction*; a fact or document is *knowledge*; a repeatable procedure or format is a *Skill*. Claude can't see the Project's name or description, so anything it needs goes in one of the three.
- **Scoped memory:** in a Project, Claude uses that Project's memory, plus account memory from chats outside Projects if "Use account memory" is on, and never another Project's. Turn that setting off for client work (see 3.3).
- **Isolate work streams:** one Project per client or purpose, so rules, files and memory don't leak between them.
- **Sharing (Team and Enterprise):** "Can view" lets people use it; "Can edit" lets them change instructions and files.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Instruction | A behaviour or format applies to every chat | Must be specific to work |
| Knowledge file | Claude needs reference facts to quote | Goes stale (see 5.4) |
| Skill | A procedure is used sometimes, in any chat | Needs building and upkeep |
| Separate Project | Work streams must not mix | More to maintain |

### How to do it

1. Create one Project per use case; write its instructions.
2. Add one current, clearly named version of each file.
3. Decide what belongs in a Skill, and whether account memory stays on.
4. Share at the right level and test with real questions.

### Exam Trap ⚠️

<div class="note-trap">Assuming what was agreed in one chat is available in the Project's other chats leaves colleagues on old information; shared context comes only from knowledge and instructions.</div>

### Go deeper

- [How can I create and manage projects?](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)
- [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

---

## 5.2 Connector and Knowledge Management

### Key Concept

**Upload what rarely changes; connect what keeps changing.**

An upload is a fixed copy of a file. A connector reaches live information in Gmail, Calendar, Drive and other tools, but only what the connected account can already open. **Think of a printed handbook versus a live dashboard**: one is fixed and dependable, the other is always current.

![An uploaded file is a snapshot that goes stale when the source changes, so replace it by removing the old file first; information that changes often comes through a connector or a synced Google Doc in a private Project, and connectors reach only what your account can open, ask before sending or deleting by default and store retrieved data with the chat.](/content/skillup/ccao/images/ccao-5-2-uploads-connectors.svg)

### Real use

A lettings agency's property manager uploads the tenancy guide and deposit rules, and connects Google Calendar for viewings and Gmail for enquiries. Claude drafts tenant replies and asks before sending. When the deposit rules change, she removes the old upload before adding the new one.

### How it works

A file uploaded on Monday is already wrong by Wednesday if the source changes, and Claude will quote it with full confidence.

- **Curate uploads:** keep only what the workflow needs, named clearly. To update, remove the old file, then add the new; two versions mean two sources. Noise (drafts, duplicates, old exports) dilutes answers.
- **Live documents:** a Google Doc added from Drive keeps syncing, but only in private Projects. In a shared Project, use the Drive connector in the chat or re-upload.
- **Scope and approvals:** Claude inherits your permissions, so it can't reach a colleague's mailbox. By default it asks before sending or forwarding email and before sharing, moving or deleting Drive files.
- **Retention:** retrieved data is stored with its chat, so deleting the chat deletes it.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Upload to knowledge | Stable reference: policies, templates | Goes stale unless replaced |
| Google Doc from Drive | A private Project needs a changing document | Private Projects only |
| Connector in the chat | Information changes daily | Needs access and approvals |
| Both | Fixed rules plus live data | Two things to manage |

### How to do it

1. Upload the stable files; remove anything irrelevant.
2. Connect the live tools the task needs.
3. Review each action Claude proposes before approving it.
4. When a source changes, remove the old upload first.

### Exam Trap ⚠️

<div class="note-trap">Re-uploading this week's inbox export every Monday leaves Claude answering from a copy that's out of date by Tuesday, when a connector would read the live inbox.</div>

### Go deeper

- [Use Google Workspace connectors](https://support.claude.com/en/articles/10166901-use-google-workspace-connectors)
- [Upload files to Claude](https://support.claude.com/en/articles/8241126-upload-files-to-claude)

---

## 5.3 Persistent-Instruction Design

### Key Concept

**Write each standing rule once, at the level where it applies, so it never leaks into unrelated work.**

Standing instructions set the rules once so you stop repeating them. Good ones are specific and positive, show a short example and say what to do when information is missing. **Think of a job description, a project brief and a checklist**: general, specific and on demand.

![Nested scopes: account instructions wrap every chat, Project instructions and knowledge wrap the chats in one Project, and skills plug in from the side only when a task calls for them; a client rule at account level leaks everywhere, and contradictory layers cause inconsistent output.](/content/skillup/ccao/images/ccao-5-3-instruction-layers.svg)

### Real use

A printer manufacturer's technical writer sets account instructions for British spelling and answer-first replies. Her Project for one product line adds naming rules, the warning format and "if a spec is missing, list it under Open questions". A team Skill applies the manual layout when she asks for a chapter.

### How it works

A rule written for one client ("put their product names in capitals") sits in account instructions, so it leaks into every other client's documents.

- **Standing v per-request:** standing instructions hold what is true every time (audience, structure, terminology, fallback). The prompt holds what changes: this task, this source, this deadline. Don't retype the first, don't bury the second.
- **Levels:** account instructions (Settings > Your Claude > Instructions) apply to every chat; Project instructions to one body of work; a Skill loads only when a task calls for it, and needs Code execution and file creation.
- **Anticipate cases:** list the constraints and edge cases that would otherwise vary the output: missing data, a request outside scope, who to escalate to.
- **Avoid clashes:** when two levels conflict, make the broader rule conditional or remove it; repeating a rule three times doesn't make it win.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Account instructions | A preference for everything you do | Applies even where it doesn't fit |
| Project instructions | Rules for one body of work | Only in that Project |
| Skill | A procedure used sometimes, in any chat | Needs building and upkeep |
| Per-request prompt | Something specific to this task | Repeated effort each time |

### How to do it

1. Decide the scope, then write specific, positive rules with an example and a fallback.
2. Check the levels don't contradict each other.
3. Test with real prompts, including an awkward case.

### Exam Trap ⚠️

<div class="note-trap">Vague rules like "be professional" or "never make mistakes" change almost nothing, because they give Claude nothing specific to do.</div>

### Go deeper

- [Understanding Claude's personalization features](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features)
- [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

---

## 5.4 Configuration Lifecycle and Degradation

### Key Concept

**When a working setup gets worse, find the layer that changed: instructions, knowledge, Skill version or memory.**

Configurations go stale quietly: a procedure changes and the Project keeps answering from the old one. Diagnose the layer before fixing anything, because a bigger model only repeats a wrong input more fluently. **Think of a mechanic**: find the failing part before replacing anything.

![The Project maintenance cycle: an owner reviews it on schedule, replaces outdated files with the single current version, updates instructions, tests with real questions, and tells users what changed.](/content/skillup/ccao/images/ccao-5-4-maintain.svg)

### Real use

A credit union's compliance coordinator owns the shared "Member complaints" Project. At the quarterly review she replaces the superseded procedure, adds a dated change line to the instructions, tests five standard questions and posts a note to the team. Before changing role, she hands ownership to a colleague.

### How it works

A stale Project still answers confidently from last year's procedure, and nobody notices because nothing looks broken.

- **Match symptom to layer:** outdated or conflicting facts point to *knowledge* (stale or duplicate files); a rule ignored or applied oddly, to *instructions* (vague, buried or clashing); a changed format or behaviour with no Project edit, to the *Skill version* (a shared Skill updates at next use, while an owner-published one stays on the approved version until a new one is approved); drifting tone or unwanted assumptions, to *accumulated memory* (review and edit it, see 3.3).
- **Change one thing, retest with the same input.** Ask Claude which file it used.
- **One version, one owner:** remove superseded files, add a dated change line, test, and tell users. Hand ownership over before moving role; archiving keeps members and knowledge.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Fix knowledge | Facts are wrong or out of date | Affects everyone; tell them |
| Fix instructions | A rule is ignored or clashes | Check other levels |
| Check the Skill version | Output changed but the Project didn't | Owner must approve updates |
| Edit memory | Old preferences colour new work | Review takes time |

### How to do it

1. Describe the symptom with one example output.
2. Check the four layers in turn; change one thing.
3. Retest, record the change and tell users.

### Exam Trap ⚠️

<div class="note-trap">Adding the new policy alongside the old one "so nothing is lost" gives Claude two conflicting sources, and it may quote either.</div>

### Go deeper

- [How can I create and manage projects?](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)
- [Provision and manage skills for your organisation](https://support.claude.com/en/articles/13119606-provision-and-manage-skills-for-your-organization)

---

## Deep Dive: Making Configuration and Knowledge Click

### 1. The connective narrative

In D1 you practise Description, telling Claude clearly what you need, one prompt at a time. This domain makes that description permanent: you write it down once and every chat starts from it.

Each piece of setup holds one part of the description. Instructions say how to behave (5.3), knowledge says what's true, a Skill says how to do a recurring procedure, and a connector says where the live facts are (5.2). The Project (5.1) is the container that keeps one work stream apart from the next.

Lifecycle (5.4) keeps the description true. A setup fails silently, because Claude answers confidently from whatever it was given, so when quality shifts you look at four layers: instructions, knowledge, Skill version and memory.

### 2. Worked scenario

> **Scenario.** An airport passenger-services team of 18 agents builds a shared "Special assistance" Project.

1. **Where does the 24-page policy go?** Reference documents belong in knowledge and rules in instructions, so the policy is uploaded and the instructions say "quote the section; escalate anything about an individual passenger to the duty manager".
2. **Upload or connect the shift roster?** It changes daily, and the Project is shared, so agents use the Drive connector in the chat and always see today's roster.
3. **Where does the incident write-up format live?** Account instructions would apply to everything each agent writes, so a team Skill applies it only on request.
4. **Three weeks later, write-ups come out in the wrong layout.** The Project wasn't edited, so the owner checks the Skill version: the organisation approved an update. Knowledge and instructions are fine. She tests the same incident, confirms the fix, and tells the team.

### 3. Memory aid

**WHERE** every piece of setup: **W**hat goes in instructions, knowledge or a Skill? **H**ow live must it be (upload or connect)? **E**very chat or one Project (scope)? **R**eview date and **E**ach layer checked when quality slips (owner).

### 4. Exam strategy for this domain

- Wrong options treat chats as shared memory, keep old and new versions side by side, put rules at the wrong level, re-upload live data, or reach for a bigger model when a layer is stale.
- Right options use knowledge for shared context, connectors for live data, rules at the level where they apply, and a named owner who checks the layer responsible.
- Five minutes before: "If it changes, connect it; if it's shared, own it; if it slips, find the layer."

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Behaviour rule / reference fact / recurring procedure | Instruction / knowledge / Skill |
| Chat A's decision missing in chat B | Add it to Project knowledge |
| Unrelated clients or topics | Separate Projects; memory is scoped per Project |
| Information changes daily | Connector (Gmail, Calendar, Drive) |
| Shared Project needs a live Drive file | Connector in the chat (Drive add is for private Projects only) |
| Claude is about to send an email | It asks for approval by default |
| Rule for all chats / one client / occasional procedure | Account instructions / Project instructions / Skill |
| Old and new policy both in knowledge | Remove the old one; add a dated change note |
| Output shifted, Project unchanged | Check the Skill version, then memory |
| Owner moving role | Hand over ownership before leaving |
