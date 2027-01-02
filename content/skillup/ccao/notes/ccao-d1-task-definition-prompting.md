# D1: Task Definition and Prompting

> **Exam weight**: 15% · **Questions**: 30 in the bank

## Overview

This domain is about getting a useful first response, splitting big jobs into steps you can check, and working out why a prompt fell short. It exercises **Description**, the AI Fluency competency of telling Claude clearly what you need, and the first half of the Description–Discernment loop.

> 💡 **Human Angle**: Claude can't read your mind or your inbox. Most disappointing answers trace back to something the person knew and didn't say.

---

## 1.1 Prompt Construction

### Key Concept

**Give Claude what it can't guess: the goal, context, audience, format and an example.**

Claude works only from what's on the page, so it fills every gap with a safe, generic default. Technical tasks are no different: a formula request needs the actual columns, a sample row and the rule.

**Think of briefing a capable new colleague**: sharp, but absent from last week's meeting.

![A vague one-line request compared with a strong brief whose lines are marked goal, context, audience, format and example; for technical tasks the brief adds the columns, a sample row, the rule and the exact error text.](/content/skillup/ccao/images/ccao-1-1-prompt-anatomy.svg)

### Real use

A finance assistant at a regional bus operator needs a formula that flags invoices unpaid after 30 days, and the reason her first attempt gave `#VALUE!`. She supplies the column layout, one example row, the rule and the exact error text, and gets a working formula with a plain explanation.

### How it works

"Write something about our loyalty scheme" comes back generic and twice the length the newsletter allows, because Claude filled every gap with a default.

- **The parts:** role, context (facts and decisions Claude can't know), task, and output format and length, all aimed at your objective, audience, constraints and source material. Two or three short examples show a house style better than describing it.
- **Technical tasks need no coding:** a formula needs the columns, one example row and the rule; an error needs its exact text; a clean-up needs its rules and a request to list any row it can't fix. For a CSV, see 3.1.
- **Label what you paste** with a heading or tags such as `<notes>…</notes>`, and say what to do when information is missing: "write 'not provided' instead of estimating".
- **Batch a complete first message:** put related questions and all the context in one message, so it needs few follow-ups. "Please" and capitals supply no missing information.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Short, direct prompt | Simple, low-stakes task | Generic if context matters |
| Full brief | You'll send, rely on or reuse it | A minute longer to write |
| Brief plus 2–3 examples | Style or layout must match | May copy one example too closely |

### How to do it

1. Start with the goal and the reader, then add what Claude can't know.
2. State format and length; add examples if style matters.
3. Say what to do when information is missing.

### Exam Trap ⚠️

<div class="note-trap">Adding "please" or "be creative" to a vague prompt changes nothing, because the goal, audience and facts are still missing.</div>

### Go deeper

- [My prompt isn't giving me a helpful answer](https://support.claude.com/en/articles/7996857-my-prompt-isn-t-giving-me-a-helpful-answer)
- [Create and edit files with Claude](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)

---

## 1.2 Task Decomposition and Sequencing

### Key Concept

**Split a big job into steps you can check, and match each step's prompt to its task type.**

One giant request gives every part shallow attention, and one wrong part can't be fixed without redoing the lot. A checkpoint between steps catches errors before the next step builds on them.

**Think of building a house**: you check the foundations before anyone puts up walls.

![One large request produces a shallow result that is hard to fix, while a decomposed chain of outline, sections and assembly lets you check and correct each step before moving on.](/content/skillup/ccao/images/ccao-1-2-decomposition.svg)

![Four real prompts side by side: an analysis prompt that uses only the attached data and separates observations from explanations, a research prompt that asks for linked sources, a drafting prompt that sets length, tone and next step, and a brainstorming prompt that asks for twenty varied ideas without judging them.](/content/skillup/ccao/images/ccao-1-4-task-types.svg)

### Real use

A programme manager at a city museum writes a touring-exhibition proposal. She agrees an outline, drafts each section with only its own material, assesses three host venues separately against the same four criteria, and finishes with an assembly pass. Her grants colleague meets all four task types in a week and shapes each prompt differently.

### How it works

A whole quarterly business review in one message gives eight thin sections, and one wrong figure has no clean fix.

- **Plan first, one part per step:** get an outline and edit it, or ask Claude to propose the steps. Follow-ups refine a step; a Project (see 5.1) keeps shared files in one place.
- **Independent options:** assess each against the same criteria, then compare. Deciding first and justifying afterwards is rationalisation.
- **Vary the strategy by task type:** analysis uses only your data, shows the figures and separates observation from explanation; research asks for sources you can open (Research, see 3.1); drafting sets audience, tone and length; brainstorming asks for quantity and range, then judges in a separate step.
- **Validation checkpoint:** review each output before the next step uses it.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Single request | Short, well-defined task | Hard to fix if wrong |
| Step-by-step chain | Later parts depend on earlier ones | More turns to manage |
| Separate assessments, then compare | Independent options, same criteria | One extra combining step |

### How to do it

1. Name the task type and include what it needs: data, sources, audience or range.
2. Work one step at a time, checking each before moving on.
3. Finish with an assembly and consistency pass.

### Exam Trap ⚠️

<div class="note-trap">Packing every part into one detailed prompt "so Claude sees the whole picture" gets a shallow answer, and asking it to analyse your survey "from what you know about the sector" swaps your data for general knowledge.</div>

### Go deeper

- [My prompt isn't giving me a helpful answer](https://support.claude.com/en/articles/7996857-my-prompt-isn-t-giving-me-a-helpful-answer)
- [Use research on Claude](https://support.claude.com/en/articles/11088861-use-research-on-claude)

---

## 1.3 Prompt Diagnosis and Iteration

### Key Concept

**Diagnose before you fix: trace the weak output to its specification gap, change one thing, then retest.**

A gap is missing context, an ambiguous instruction, an absent constraint or the wrong strategy for the task type. Vague feedback gets a random change; specific feedback gets the change you meant.

**Think of a mechanic and a tailor**: find the failing part first, then point at the seam that's wrong, not the whole jacket.

![A yes/no diagnosis path: check that the context is present, that facts come from one current source, that the instruction is specific and not contradicted, and that the chat is still short, fixing the first 'no' found; only then raise effort or step up the model, changing one thing and retesting with the same input.](/content/skillup/ccao/images/ccao-7-1-diagnose.svg)

![The iteration loop: write a prompt, read the output against your goal, give specific keep-and-change feedback, and before reusing the prompt test it on several different inputs and save it as a template; 'make it better' and 'try again' are not feedback.](/content/skillup/ccao/images/ccao-1-3-iterate.svg)

### Real use

A hospice fundraising officer's thank-you drafts turned generic after she left the "Donor care" Project for a plain chat: Project knowledge only reaches chats inside it. Moving back fixed it, and she then refined the prompt with keep-and-change feedback and tested it on three other donor records.

### How it works

Rewording the question for a week doesn't fix answers built on missing context; a bigger model just repeats the gap more fluently.

- **Name the symptom** with one example, then check causes in order: context present, ambiguous or conflicting instruction, absent constraint, wrong strategy for the task type.
- **Be specific:** name the part, the change and the reason, and say what to keep. "Try again" or regenerating isn't a method.
- **Iterate, restart or change approach:** iterate when the draft is nearly right; edit and resend the prompt when the prompt caused the miss; summarise and restart when a long chat gets muddled; change approach when the task type was wrong.
- **Prove it before reuse:** run the refined prompt on several inputs against one checklist, then save a template.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Specific feedback | One output needs adjusting | The fix lives in this chat only |
| Edit and resend the prompt | The prompt caused the miss | You lose the earlier answer |
| Raise effort or model | Reasoning is shallow on a well-briefed task | Slower; masks a spec gap |

### How to do it

1. Describe the symptom, check causes in order, change one thing.
2. Retest on the same input, then on three or more different ones.
3. Save the prompt that holds up as a template.

### Exam Trap ⚠️

<div class="note-trap">Switching to the most capable model, or pressing regenerate, when the cause is missing context gets the same gap more fluently, and you never learn why the prompt missed.</div>

### Go deeper

- [My prompt isn't giving me a helpful answer](https://support.claude.com/en/articles/7996857-my-prompt-isn-t-giving-me-a-helpful-answer)
- [AI Fluency: Framework & Foundations](https://anthropic.skilljar.com/ai-fluency-framework-foundations)

---

## Deep Dive: Making Task Definition and Prompting Click

### 1. The connective narrative

Every lesson here is **Description**: telling Claude clearly what you need. Lesson 1.1 describes one task well. Lesson 1.2 describes a plan, so each step can be checked before the next builds on it, and shapes each step to its task type.

Lesson 1.3 closes the loop. When output disappoints, you judge it, trace the fault to a specification gap and describe again more precisely. Each technique adds information Claude didn't have; none adds effort for its own sake.

### 2. Worked scenario

> **Scenario.** A wedding-venue sales manager must answer a corporate enquiry by Friday: 120 guests, two possible dates and a dietary list.
>
> 1. **One big prompt or steps?** Pricing depends on which date the client picks, so she chose outline, sections, then assembly. The outline revealed no accessibility section, so she added one before drafting.
> 2. **Menu section.** She pasted two past proposals as examples instead of describing the house style, and the tone matched first time.
> 3. **Local hotels.** This was research, not drafting, so she asked for sources and opened all three before quoting distances.
> 4. **Draft too formal.** Regenerating would be a gamble. One round of keep-and-change feedback fixed it, and she saved the final prompt as a template.

### 3. Memory aid

**GCAFE**: **G**oal, **C**ontext, **A**udience, **F**ormat, **E**xample. When output falls short, ask which letter is missing.

### 4. Exam strategy for this domain

- Wrong options add effort without information: regenerate, be polite, write longer, use a bigger model.
- Right options add what was missing, split the work into checkable steps, or match the prompt to the task type.
- Five minutes before the exam: "If the answer is vague, ask what Claude didn't know."

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Output is generic | Add goal, context, audience and format |
| Style must match exactly | Include 2–3 examples |
| Formula or error message | Give the columns, a sample row and the exact error text |
| Some data is missing | Tell Claude to write "not provided" |
| Big multi-part deliverable | Outline first, then one part at a time |
| Comparing independent options | Assess each on the same criteria, then compare |
| Analysing data | Use only your data, with evidence for each finding |
| Weak output | Trace it to context, instruction, constraint or strategy; change one thing |
| Prompt you'll reuse | Test on several inputs, then save as a template |
