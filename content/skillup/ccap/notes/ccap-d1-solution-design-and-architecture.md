# D1: Solution Design and Architecture

> **Exam weight**: 18% · **Questions**: 35 in the bank

## Overview

This domain is about deciding what to build, and what to leave out. You split work between Claude and people, check a design for the part that breaks first, pick the simplest pattern that fits, and split work across agents only when it pays. Then you count the cost and choose where the system runs. Every lesson asks for a judgement you can defend to a budget holder.

> 💡 **Human Angle**: A structural engineer is judged by the building that is still standing in a year, not by how clever the drawing looked.

---

## 1.1 Task Delegation Between Claude and Humans

### Key Concept

**Give Claude the steps you can undo and check; keep people on the steps you cannot.**

Three tests decide each step: can a mistake be reversed cheaply, how high are the stakes, and who answers if it goes wrong. Claude can draft, extract and classify at scale. It cannot be held accountable, so a named person must own any step with money, safety or legal weight.

**Think of a pilot and autopilot**: the autopilot flies the long stretch, the pilot owns take-off, landing and the call to divert.

### Real use

A finance lead at Harbourline Insurance lets Claude read incoming supplier invoices and propose a coding. A clerk approves anything that changes a supplier's bank details or releases a payment. Clerks stop typing and start checking, and no payment leaves without a named approver.

### How it works

Delegate the whole process to Claude, and one forged "new bank details" email becomes a paid fraud, because nobody was positioned to say no.

- **Reversible and checkable:** Claude alone, with sampling and monitoring.
- **Irreversible or high stakes:** a person decides. Claude may prepare the evidence.
- **Shared:** Claude proposes, a person approves. The approval only counts if the reviewer sees the evidence and has time to use it.
- **Accuracy is not the test.** A 99% accurate step that pays out money still needs an owner.

| Step | Owner | Reason |
|---|---|---|
| Read invoice, extract fields | Claude | Reversible, checked against the purchase order |
| Suggest account code | Claude, spot-checked | Wrong code is fixed at month end |
| Change supplier bank details | Human | Irreversible once paid, fraud target |
| Release payment over the limit | Shared | Claude assembles evidence, clerk approves |

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Claude alone | Step is reversible, low stakes, cheap to sample | Errors surface late unless you monitor |
| Shared | Claude's output is a proposal someone can check quickly | Reviewer fatigue turns approval into a rubber stamp |
| Human only | Irreversible, regulated, or a person must be accountable | Slowest and dearest |

### How to do it

1. List every step of the process as it runs today.
2. Mark each for reversibility, stakes and who is accountable.
3. Assign Claude, shared or human, and write the reason beside it.
4. For shared steps, say what evidence the reviewer sees.

### Exam Trap ⚠️

<div class="note-trap">Assigning a step to Claude because its measured accuracy is high. Accuracy does not make an irreversible step safe, and it does not name who is accountable.</div>

### Go deeper

- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

---

## 1.2 End-to-End Architecture Evaluation

### Key Concept

**Walk the design from input to feedback and find the component that fails first.**

Every production design has four parts: input (intake, clean-up, context assembly), processing (the Claude call and any tools), output (parse, validate, deliver) and feedback (logs, review, corrections that flow back). Judge each against load, change and who may see what.

**Think of a chain**: the strength that matters is the weakest link under the load you expect.

![Production architecture: input, processing, output and delivery in sequence, with output feeding a feedback loop that sends corrections back to input and prompt updates back to processing.](/content/skillup/ccap/images/ccap-d1-feedback-loop.svg)

### Real use

An architect at a logistics firm reviews a proposed customs-document pipeline before launch. She finds one shared index holding every client's files, and a missing return path. Both are fixed on paper, and neither needs a rewrite.

### How it works

Without a feedback path the system drifts silently, and the team learns of it from a customer.

- **Scalability:** compare load with limits. Example: 3,000 documents an hour at 6,000 input tokens each is 300,000 tokens a minute. If the account's limit is 200,000 a minute, the Claude call fails first, retries pile up and the queue grows.
- **Maintainability:** prompts and schemas are versioned, and one change does not need five edits.
- **Access control:** enforce it in retrieval and tools using the caller's identity. A prompt line saying "only show this client's files" is not control.
- **Output:** validate before delivery. Feedback: log inputs, outputs and corrections, and re-score live samples.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Queue plus workers | Load is bursty, latency can stretch | More moving parts, needs idempotency (3.8) |
| Synchronous call | User waits, volume is low | Limits hit the user directly |
| Per-tenant index or filter | Tenants must never see each other's data | Cost and operations grow with tenants |
| Sampled human review | Stakes are moderate, volume is high | Needs a reviewer budget |

### How to do it

1. Draw the four stages and every data store.
2. Put a number on load at each stage and compare it with its limit.
3. For each store, ask whose identity the read uses.
4. Name the feedback path, or add one.

### Exam Trap ⚠️

<div class="note-trap">Judging only the model call. A diagram can have a perfect prompt and still fail first at a shared rate limit, a tenant-blind index or a missing return path.</div>

### Go deeper

- [Rate limits](https://platform.claude.com/docs/en/api/rate-limits)

---

## 1.3 Architectural Pattern Selection

### Key Concept

**Choose the least autonomous pattern that still does the job.**

An augmented LLM is one call with retrieval, tools or memory. A workflow is code that fixes the order of calls: chaining, routing, parallelisation, orchestrator-workers or evaluator-optimizer. An agent lets the model choose the next step. A Skills-based design packages a reviewed procedure that many agents load on demand.

**Think of a railway, a taxi and a rule book**: a workflow runs on rails, an agent drives where it judges, and a Skill is the rule book both consult.

![Decision on whether the steps can be fully specified in advance: a single step leads to an augmented LLM, a fixed multi-step sequence to a workflow, and discovery-dependent steps to an agentic system.](/content/skillup/ccap/images/ccap-d1-architecture-patterns.svg)

### Real use

A platform team at a retailer runs returns triage as a routing workflow: one call classifies the request, then fixed code runs the matching handler. Cost per return is predictable, and support leads can read the whole flow on one page.

### How it works

An agent for a task whose steps you can list gives you variable cost and a trajectory to reconstruct every time it misbehaves.

- **The delegation boundary is who picks the next step.** Workflow: your code. Agent: the model. Skill: a human-written procedure the model chooses to load.
- **Agents add cost and compounding error,** so Anthropic advises the simplest solution that works and extensive sandbox testing.
- **Governance:** a reviewed Skill gives one approved procedure many users, but it must be reviewed like code (5.2). Skills are not offered on every platform (1.6).

| Use case | Steps fixed? | Reuse | Risk | Pattern |
|---|---|---|---|---|
| Classify and extract a form | Yes | Low | Low | Augmented LLM |
| Returns triage, five handlers | Yes | Medium | Medium | Routing workflow |
| Investigate a billing dispute | No | Low | High | Agent with gates |
| House style for 30 teams' reports | Yes | High | Low | Skill |

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Augmented LLM | One step, maybe with retrieval | No multi-step control |
| Workflow | You can write the sequence down today | Rigid when input surprises you |
| Agent | The path depends on what is found | Variable cost, harder audit |
| Skill | A procedure is reused across agents or teams | Needs review, not available everywhere |

### How to do it

1. Try to write the call sequence as a flowchart.
2. If you can, pick the workflow sub-pattern that fits.
3. If you cannot, use an agent and add tool limits and gates.
4. Package anything reused across teams as a Skill.

### Exam Trap ⚠️

<div class="note-trap">Calling a design "agentic" because it has several calls. If your code fixes the order, it is a workflow, and it is the better choice whenever you can write the order down.</div>

### Go deeper

- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

---

## 1.4 Orchestrator and Subagent Decomposition

### Key Concept

**A split earns its cost only if each subagent gets a clear brief and the lead can trust what comes back.**

An orchestrator breaks a job into parts, subagents work in their own context windows, and the lead combines results. It helps with breadth: many independent directions, or more material than one context holds. It hurts with tightly coupled work.

**Think of a newsroom editor**: vague assignments produce three reporters writing the same story.

![An orchestrator receives a query, dispatches three subagents with their own context and scoped tools, receives their results, synthesises them and returns the final output.](/content/skillup/ccap/images/ccap-d1-orchestrator-subagents.svg)

### Real use

An analyst team at an investment firm asks a lead agent to compare 12 suppliers. The lead gives each subagent one supplier, a fixed output format and named sources. Subagents write findings to a shared store and return references, so the lead never retypes them.

### How it works

Anthropic's research system reports that short briefs like "research the chip shortage" sent subagents to repeat each other's searches. It also reports agents using about 4 times the tokens of chat and multi-agent systems about 15 times.

- **Task boundaries:** each brief carries an objective, an output format, tools and sources, and what is out of scope.
- **Control flow:** add scaling rules (one agent for a simple fact, more only for broad questions) or a lead may spawn dozens. Waiting synchronously blocks everything behind the slowest subagent.
- **Synthesis:** passing everything through the lead loses detail. Have subagents store outputs and return references.
- **Observability and recovery:** trace decisions, not only errors. Resume from a checkpoint, and tell the agent when a tool fails so it can adapt.

```text
lead -> sub-1 "Supplier A: price, lead time, ISO 27001; table; sources: tender file only"
lead -> sub-2 "research suppliers"            <- too vague: duplicates sub-1
trace: sub-2 ran the same 4 searches as sub-1; lead merged both; A appears twice
```

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Single agent | Steps depend closely on each other | Context fills on large jobs |
| Parallel subagents | Independent parts, high task value | About 15 times chat tokens |
| Fixed pipeline | Stages are known and sequential | No parallel speed-up |

### How to do it

1. Draw the dependency graph between parts.
2. Fan out only the parts with no edges between them.
3. Write each brief with objective, format, sources and limits.
4. Add tracing, a checkpoint and a cap on subagent count.

### Exam Trap ⚠️

<div class="note-trap">Adding subagents to speed up a chain where step B needs step A's output. The steps still run in order, and you pay coordination cost for nothing.</div>

### Go deeper

- [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)

---

## 1.5 Value-Based Architectural Decisions

### Key Concept

**Choose the option that delivers the most measurable value inside the cost or SLA ceiling.**

Name the pillar each option serves: efficiency, transformation, productivity, solution cost or performance SLA. Then put a number on it and test it against the ceiling. An option that breaks the ceiling is out, however capable.

**Think of a budget holiday**: the best hotel is the best one you can actually pay for.

### Real use

A product manager at a SaaS company must pick between an agent that resolves tickets end to end and a three-step workflow. She prices both per ticket, sees that only the workflow fits the ceiling, and ships it with a human queue for the hard tickets.

### How it works

Without a number, the loudest proposal wins and the project is cancelled at the first cost review.

Assumed workload: 3 calls per ticket, 4,000 input and 500 output tokens each, on Claude Sonnet 5.6 ($2 per million input, $10 per million output).

- Workflow: 12,000 input tokens = $0.024; 1,500 output tokens = $0.015; total about $0.039 per ticket.
- Agent: Anthropic reports agents use about 4 times the tokens of chat, so about $0.16 per ticket.
- Ceiling $0.10 per ticket: the agent fails it, the workflow passes with room for caching.

| Proposal | Pillar | Measure | Fits ceiling? |
|---|---|---|---|
| Three-step workflow | Solution cost, efficiency | $0.039 per ticket | Yes |
| Agent resolves end to end | Productivity | About $0.16 per ticket | No |
| Proactive outage alerts | Transformation | New capability, no baseline | Pilot only |

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Cheaper tier or workflow | A cost or latency ceiling binds | May cap quality, so test it |
| More capable option | Quality gain is worth more than its cost | Spend rises with volume |
| Pilot for transformation | The capability is new and unproven | No payback figure yet |

### How to do it

1. Write the ceiling: cost per task, or latency target.
2. Price each option with real token counts.
3. Name the pillar and the metric it moves.
4. Drop options that break the ceiling, then compare the rest.

### Exam Trap ⚠️

<div class="note-trap">Picking the most impressive option because the scenario praises it. Read the stated number: if the ceiling is $0.10 and the option costs $0.16, it is out.</div>

### Go deeper

- [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)

---

## 1.6 Deployment Surface and Agent Runtime Selection

### Key Concept

**Pick the surface for who operates it and where data sits; pick the runtime for who runs the loop.**

Two choices are easy to mix up. The surface is where Claude is served: the Anthropic API, Amazon Bedrock, Google Cloud (the guide says Google Vertex AI; the docs now call it Claude Models on Google Cloud) or Microsoft Foundry. The runtime is what runs the agent loop: your own Messages API loop, the Agent SDK or headless Claude Code on your machines, or Claude Managed Agents.

**Think of renting a kitchen versus hiring a caterer**: the surface is the building, the runtime is who cooks.

![A decision chain for the agent runtime: a Messages API loop for control of every step, the Agent SDK or headless Claude Code on your own machines, a self-hosted sandbox when only the tools must stay inside, and otherwise Managed Agents with a cloud sandbox.](/content/skillup/ccap/images/ccap-1-6-agent-runtime.svg)

### Real use

A platform lead at a German lender needs inference kept in the EU, an audit trail inside AWS, and an agent that works in a repository for hours. She picks Bedrock, runs Managed Agents in a listed EU region, and puts the tools on her own workers.

### How it works

Choose a surface for its name alone and you can find Skills, the Files API or Managed Agents missing on launch day.

| Surface | Who operates | Missing or different |
|---|---|---|
| Anthropic API | Anthropic | Full features. `inference_geo` is `global` or `us` (1.1x price). |
| Bedrock (`bedrock-mantle`) | AWS; Anthropic staff have no access to inference | No Agent Skills, MCP connector, programmatic tool calling, code execution, web search, Files API or Batches. Managed Agents has its own endpoint there, in beta, without web search or web fetch. Regional endpoints cost 10% more. |
| Claude Platform on AWS | Anthropic, billed via AWS Marketplace | Features near same-day; no OAuth or fast mode. Choose Bedrock if AWS must be sole processor. |
| Google Cloud, Google managed | Google | No Skills, MCP connector, Files API, Batches or Managed Agents. Regional endpoints serve Sonnet 4.6 and earlier only. |
| Google Cloud, Anthropic managed | Anthropic | Managed Agents in beta. Workspace geo fixed to `us`. |
| Foundry, hosted on Azure | Anthropic service on Azure | No code execution, Skills, programmatic tool calling or Files API (400 error). |
| Foundry, hosted on Anthropic | Anthropic | All Foundry models, Global Standard only. |

Managed Agents is in beta and is not offered on Foundry or Google-managed. Cloud environments run tools in Anthropic's sandbox. With a self-hosted sandbox, tools run on your machines, but Anthropic still runs the service, so conversation history and tool results reach it, and that form is not eligible for zero data retention. On Bedrock, AWS runs the service instead. By arrangement with Anthropic you can also host the whole service, storage included, and choose the model provider.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Messages API loop | You need fine control of every step | You build state, retries and sandboxing |
| Agent SDK or headless Claude Code | You want Claude Code's tools in a process you run | You host, secure and scale it |
| Managed Agents, cloud sandbox | Long, asynchronous tasks, nothing to host | Beta, data in Anthropic's sandbox |
| Managed Agents, self-hosted sandbox | Tools must run inside your network | You harden hosts; history still reaches the service operator |
| Managed Agents, fully self-hosted | You must store sessions and history yourself | You run the server and database; access is by request, and some features are missing |

### How to do it

1. List constraints: residency, who may process data, retention, needed features.
2. Remove surfaces that lack a needed feature or model.
3. Check regions and endpoint type against the residency rule.
4. Pick the runtime, then check the surface offers it in that region.
5. Write the trade-off down in the decision record.

### Exam Trap ⚠️

<div class="note-trap">Assuming a self-hosted sandbox keeps all data on your side. Tool execution is local, but the conversation and every tool result still reach whoever runs the service: Anthropic, or AWS on Bedrock.</div>

### Go deeper

- [Claude in Amazon Bedrock](https://platform.claude.com/docs/en/build-with-claude/claude-in-amazon-bedrock)
- [Claude Platform on AWS](https://platform.claude.com/docs/en/build-with-claude/claude-platform-on-aws)
- [Claude in Microsoft Foundry](https://platform.claude.com/docs/en/build-with-claude/claude-in-microsoft-foundry)
- [Claude Models on Google Cloud](https://platform.claude.com/docs/en/build-with-claude/claude-models-on-google-cloud/overview)
- [Self-hosted Managed Agents](https://platform.claude.com/docs/en/managed-agents/self-hosted)
- [Choosing an agent environment](https://platform.claude.com/docs/en/managed-agents/choosing-an-environment)
- [Data residency](https://platform.claude.com/docs/en/manage-claude/data-residency)

---

## Deep Dive: Making Solution Design Click

### 1. The connective narrative

The six lessons are one conversation with a sceptical budget holder. First, what may Claude do alone? That sets the human gates. Second, does the whole design hold under load and trust limits? Third, what is the simplest pattern that fits the work? Fourth, if you split it across agents, are the briefs and the hand-backs sound? Fifth, does the cost fit the ceiling? Sixth, can you run it where the rules say you must?

Each answer narrows the next. A step that needs a person rules out a fully autonomous pattern. A pattern that needs Skills or Managed Agents rules out some surfaces. Complexity always costs something: every extra agent, hop or platform feature must pay for itself in a number.

### 2. Worked scenario

> **Scenario.** Harbourline Insurance wants Claude to handle motor claims. Constraints: EU-only inference, under $0.10 per claim, fraud checks by a person.
>
> 1. **Delegation.** Extracting claim details is reversible and sampled: Claude. Approving a payout above 1,000 euros is irreversible and regulated: a handler, with Claude assembling the evidence.
> 2. **Pattern.** The steps are known (extract, check policy, draft decision), so a three-call workflow. Cost on Sonnet 5.6 at 4,000 input and 500 output tokens per call is about $0.039, inside the ceiling. An agent at about 4 times the tokens would be about $0.16 and fails it.
> 3. **Failure point.** Load is 1,200 claims an hour at 12,000 input tokens each, which is 240,000 input tokens a minute. Against an assumed limit of 200,000, the queue needs a limit increase or a slower release before launch.
> 4. **Surface.** EU residency and AWS audit point to Bedrock with an EU inference profile. That rules out Skills, so the shared house style lives in the prompt. Outcome: a defensible decision record, with the limit and the missing Skills listed as residual risks.

### 3. Memory aid

Ask six questions in order: **Who** decides (1.1)? What fails **first** (1.2)? Is it the **simplest** pattern (1.3)? Does the **split** hold (1.4)? Does the **sum** fit the ceiling (1.5)? Can it run **there** (1.6)?

### 4. Exam strategy for this domain

- Distractors are the impressive option: an agent, a swarm, the most capable model. The right answer is usually the simplest design that meets every stated constraint.
- Read every number in the stem. Cost, limits and regions are the deciding evidence.
- Eliminate options that lack a needed platform feature before comparing the rest.
- Five minutes before: name the owner, the first failure, the simplest pattern and the sum.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Step is irreversible or regulated | Human decides, Claude prepares evidence |
| Shared step | Reviewer must see the evidence |
| Reviewing an architecture | Check load against limits, identity in retrieval, feedback path |
| Steps can be written down | Workflow, not agent |
| Task depends on discoveries | Agent with tool limits and gates |
| Reused procedure across teams | Skill, after review |
| Subagent brief | Objective, format, sources, scope limits |
| Option breaks cost ceiling | Drop it, whatever its capability |
| Skills, Files API, MCP connector needed | Not on Bedrock or Google-managed; check each surface |
| Tools must run in your network | Self-hosted sandbox, but history still reaches Anthropic |
