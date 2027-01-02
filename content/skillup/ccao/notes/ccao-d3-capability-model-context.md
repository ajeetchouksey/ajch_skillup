# D3: Capability, Model, and Context Selection

> **Exam weight**: 15% · **Questions**: 31 in the bank

## Overview

This domain is about choosing the right part of Claude for the job, then keeping long work on track. Lesson 3.1 covers capabilities, 3.2 covers model tier and effort, and 3.3 covers context and memory. The AI Fluency competency at work is **Delegation**: deciding what to hand to which tool, and at what size.

> 💡 **Human Angle**: The most capable option isn't the best one for every task. Match the tool to the job, and be ready to say why.

---

## 3.1 Capability Selection

### Key Concept

**Pick the lightest capability, or combination, that fits the shape of the work.**

The shape comes from three questions: is the work one-off or recurring, does it draw on one source or many, and will you read the output once or keep it? Heavier capabilities cost setup, time or usage, so they pay off only when the work needs them. Real tasks often need two or three together.

**Think of a toolbox, not a single tool**: you pick the few that the job needs and leave the rest shut.

![A decision path for choosing a feature: recurring files and rules lead to a Project, an answer spread across many sources to Research, numbers to calculate from a file to code execution, something to keep or share to an artifact, and otherwise a plain chat with web search; a procedure repeated the same way is a skill.](/content/skillup/ccao/images/ccao-3-1-features.svg)

### Real use

An events officer at a community arts charity writes one sponsor thank-you in chat. Her funding-report work runs in a Project that holds the report template, reads last year's reports through a Google Drive connector, charts uploaded attendance figures with code execution, and uses a house-style Skill to format the final Word document.

### How it works

Someone runs Research to check an opening time and waits for a long report, while retyping the same template into a new chat every Monday. Neither choice fitted the work.

- **Chat with web search:** fastest for one-off tasks and quick current facts. Context lasts only for that chat.
- **Project, Research, artifact:** a Project shares instructions and files with every chat in it (see 5.1). Research chains many searches (paid plans, web search on) and is slower. Artifacts open beside the chat for things you'll keep, edit or share.
- **Code execution and Skills:** code execution runs code on an uploaded file, so sums and charts come from the data. Skills are saved procedures, with built-in ones for Excel, Word, PowerPoint and PDF. Both need **Code execution and file creation** turned on.
- **Connectors and memory:** connectors bring in live material such as Drive or Gmail (see 5.2), but they can send data out, so connect only what the task needs. Memory carries preferences across chats; each Project has its own (see 3.3).

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Chat with web search | A one-off task or quick current fact | Context isn't reused |
| Project (plus connector) | The same files and rules recur, or live sources matter | Setup and upkeep |
| Research | The answer is spread across many sources | Slower; open the sources |
| Code execution or Skill | Exact numbers, or a procedure done the same way each time | Check the method; someone maintains it |

### How to do it

1. Ask: one-off or recurring, one source or many, read or keep?
2. Choose the lightest capability, then add others only for a named need.
3. Check the settings and connectors it depends on are on.

### Exam Trap ⚠️

<div class="note-trap">Reaching for Research, or every capability at once, when chat with web search answers in seconds burns time and usage on work nobody needed.</div>

### Go deeper

- [Use research on Claude](https://support.claude.com/en/articles/11088861-use-research-on-claude)
- [Use Skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)

---

## 3.2 Model and Effort Selection

### Key Concept

**Match model tier and effort to the task, and be able to say why the alternatives lose.**

The menu has four tiers, from most to least capable: Fable, Opus, Sonnet and Haiku. Effort (Low, Medium, High, Extra high, Max) sets how thorough Claude is on each response. Judge the task's difficulty, stakes, speed and volume first.

**Think of a courier**: standard post for routine letters, express when it really matters.

![A step-up path: run a sample on the lightest option at default effort, keep it if quality is good enough, raise effort if answers are right but shallow on the hard steps, and step up the model family only if that still falls short, remembering that volume multiplies every choice.](/content/skillup/ccao/images/ccao-3-3-tradeoffs.svg)

### Real use

A data steward at a public library service tests 25 of 4,000 catalogue blurbs on Haiku at its default effort. Quality holds, so she runs the batch. For a tricky comparison of two lending policies, she stays on Opus and raises effort first, checking the result before she considers Fable.

### How it works

A weekly batch of 300 short summaries runs at maximum effort on the heaviest model, takes all afternoon and eats the week's usage. A sample would have shown a lighter setting was enough.

- **Where to start:** Opus is the default on Pro, Max, Ultra and Team, and the Academy advises starting there for most knowledge work. Free plans have Haiku and Sonnet; paid plans add Opus; Fable depends on your plan.
- **Too weak:** raise effort first, then move to a more capable model. **More than you need:** lower effort or use a lighter model. Thinking can't be turned off on current models, so effort is the lever, not "think harder" in the prompt.
- **Lighter is right:** for high-volume, simple, repeatable work, test the lightest option on a sample and keep it if quality holds.
- **Defending the choice:** name the requirement (quality, speed or cost), show the sample evidence, and say why the nearest alternatives lose. Each model marks its recommended effort as Default.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Lightest tier, tested on a sample | High volume, simple, time-sensitive | May miss nuance |
| Raise effort | Right answers, but shallow on hard steps | Slower; more usage |
| More capable tier | Quality still short at higher effort | Slower and costlier on every run |
| Lower effort on the current tier | Routine task, more than needed | Recheck if the task changes |

### How to do it

1. Run 20–25 real items on the option you would choose.
2. Fix shallow steps with effort, then tier.
3. Write one line defending the choice.

### Exam Trap ⚠️

<div class="note-trap">Setting maximum effort on the top tier for every task, including quick replies, makes routine work slower and drains usage without better quality.</div>

### Go deeper

- [Choosing a Claude model for work (Anthropic Academy)](https://academy.claude.com/tutorials/choosing-a-claude-model-for-work)
- [Change the model, effort, and thinking settings](https://support.claude.com/en/articles/8664678-change-the-model-effort-and-thinking-settings)

---

## 3.3 Context and Memory Management

### Key Concept

**When a chat drifts, carry a summary into a fresh chat; persist what you'll reuse, and keep memory clean.**

A chat can hold only so much of the conversation in view (its context window). Long chats drift as early details compete with later ones. Anything you'll need again belongs in a Project or in memory you have checked.

**Think of a full whiteboard**: photograph the key points, wipe it and start again.

![A chat timeline: decisions made early get mixed up a hundred messages later, so you ask for a summary and start a new chat from it, and save anything every chat needs to Project knowledge; for one sensitive chat, use incognito outside a Project or turn memory off inside one.](/content/skillup/ccao/images/ccao-3-4-context.svg)

### Real use

A programme coordinator at an international development charity sees a two-hour workshop-planning chat mixing up venues. She asks for a summary of decisions, restarts in the workshop Project and saves the agreed agenda to Project knowledge. Later she opens her memory settings and deletes an outdated entry about a cancelled venue.

### How it works

Three hours into one planning chat, Claude mixes up which venue was agreed, because early decisions are buried under a hundred later messages.

- **Restart or persist:** ask for a summary of decisions, facts and open questions and start again from it. Put what every future chat needs into Project knowledge or instructions. Chats in a Project share its instructions and knowledge, not each other's conversation.
- **Project memory:** each Project has its own. Inside one, Claude uses that Project's memory plus account memory from chats outside Projects, never another Project's. "Use account memory" on the Project page turns the second off.
- **Memory quality:** memory is saved as you chat. Review, edit or delete at Settings > Your Claude > Claude's memory. Deleting a chat doesn't delete memories made from it. Pause keeps memories and stops new ones; reset deletes everything, permanently. Check whether memory is on, because on Team and Enterprise owners control it.
- **One sensitive chat:** incognito (outside Projects only) stays out of history and memory, but is kept at least 30 days and, on Team and Enterprise, included in exports. Inside a Project, turn memory off for that chat from the + menu before the first message.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Continue the chat | Still short and focused | Grows heavier over time |
| Summarise and restart | Long, drifting or slow chat | Left-out detail is lost |
| Persist to a Project | Needed in many future chats | Must be kept current |
| Rely on memory | Stable preferences and background | Review it; it can go stale |
| Incognito, or memory off | A sensitive one-off | Doesn't change what you disclose |

### How to do it

1. When a chat drifts, ask for a summary and start a new chat.
2. Move reusable material into the Project.
3. Review memory now and then: edit or delete what is wrong.

### Exam Trap ⚠️

<div class="note-trap">Deleting a chat to remove something Claude remembered leaves the memory in place. Edit or delete the memory entry itself.</div>

### Go deeper

- [Use Claude's chat search and memory to build on previous context](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context)
- [Use incognito chats](https://support.claude.com/en/articles/12260368-use-incognito-chats)

---

## Deep Dive: Making Capability, Model, and Context Selection Click

### 1. The connective narrative

Every lesson here is Delegation: deciding what work goes to which tool, and at what size. Capabilities fit the shape of the work (3.1), model tier and effort fit its difficulty, stakes and volume (3.2), and context habits keep long work honest (3.3).

The same habit runs through all three: begin with what fits, gather evidence, and step up only where the work shows it needs more. A chat is a temporary workspace, a Project holds what is reusable, and memory is a shared notebook that needs tidying. Each choice must be explainable in a sentence.

### 2. Worked scenario

> **Scenario.** A facilities manager at a university department is planning an office move.
>
> 1. **Where it lives.** Floor plans and supplier quotes come up in every chat, so she creates a Project and adds them as knowledge. Her account memory holds an old note about a cancelled building, so she deletes it.
> 2. **Capability.** Quick price checks go to chat with web search. One question spans many sources, the rules on moving laboratory equipment, so she uses Research and opens the sources behind her conclusions.
> 3. **Model and effort.** For 200 asset-label descriptions she tests 20 on Haiku at default effort. Quality holds, so the other 180 run the same way. For the supplier comparison on Opus, answers are right but shallow, so she raises effort before changing tier.
> 4. **Drift.** On day three the chat confuses room numbers. She asks for a summary, restarts from it and saves the final layout to the Project.

### 3. Memory aid

**W-T-S-C-M**: Work shape (once or again, one source or many), Tier (lightest that holds), Sample (test before volume), Context (summarise, restart or persist), Memory (review, edit, delete).

### 4. Exam strategy for this domain

- Wrong answers reach for the biggest option: the top tier at maximum effort, Research for a quick fact, or one endless chat.
- Right answers fit the option to the work, test on a sample, raise effort before tier when a model is too weak, and keep memory tidy.
- Five minutes before: fit first, prove it on a sample, and be ready to say why the alternatives lose.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Same files and rules every week | Use a Project |
| Quick current fact | Chat with web search |
| Answer spread across many sources | Research (paid plans; web search on) |
| Exact sums or charts from a file | Code execution (setting on) |
| Repeatable format or procedure | A Skill |
| Live Drive or Gmail material | A connector, with only what's needed |
| High-volume simple work | Lightest tier, tested on a sample |
| Output too weak | Raise effort, then move to a more capable tier |
| Output more than you need | Lower effort or use a lighter tier |
| Long chat confusing details | Summarise and start fresh |
| Wrong or stale memory | Edit or delete the entry; deleting the chat won't |
| Sensitive one-off | Incognito outside Projects; memory off inside one |
