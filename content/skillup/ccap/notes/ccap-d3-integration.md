# D3: Integration

> **Exam weight**: 21% · **Questions**: 40 in the bank

## Overview

This domain is the plumbing around the model: which tools it can reach, who it acts as, what slows it down, how you would know it broke, how it finds facts, how it connects, what it loads, and how it survives a bad day. The exam hands you an artefact, such as a tool list, a trace or a config, and asks which single change fixes the real problem. Read for the binding constraint, then pick the smallest change that relieves it.

> 💡 **Human Angle**: Every connection you add is a door. Lock the ones you do not need, and count the ones you do.

---

## 3.1 Least-Privilege Tool Configuration

### Key Concept

**Give each agent only the tools its job needs, and scope or defer the rest.**

Every tool definition costs context tokens and adds a choice the model can get wrong. Look-alike tools make the wrong choice more likely. Anthropic's tool search guidance says selection accuracy degrades once you pass 30 to 50 available tools.

**Think of a tool belt on a ladder**: carry the three you need, not the whole van.

### Real use

A platform engineer at Brindle Logistics splits one 34-tool "ops agent" into a dispatch agent and a billing agent. Each sees only its own tools. Wrong-tool calls drop because no agent can reach a tool it should never use.

### How it works

An agent asked to "fix the invoice" calls `update_ticket` instead of `update_invoice`, because both sit in one list and look alike.

- **Remove:** a tool nobody on this task needs should not be connected at all.
- **Scope down:** keep the tool but narrow it, for example read-only, one table, or an allowlist of MCP tools.
- **Replace:** swap many fine-grained tools for one access pattern that loads on demand, such as tool search (3.7) or a single query tool.
- **Overlap is the warning sign:** if a person cannot say which of two tools to use, neither can the model.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Remove the tool | No step of this agent's job uses it | Need a second agent if another job does |
| Scope down | The job needs it, but not all of it | You maintain the scope as the tool changes |
| Split by role | Tools group into separate jobs | A coordinator adds a hop |
| Defer with tool search | Many tools, few used per turn | One extra search step on first use |

### How to do it

Read the tool list against one question: which steps of the job call each tool? Here is a review of a billing agent.

```json
{
  "tools_connected": ["read_invoice", "update_invoice", "read_ticket",
                      "update_ticket", "patch_ticket", "delete_customer",
                      "send_email", "run_sql"],
  "calls_in_last_500_runs": {"read_invoice": 500, "update_invoice": 212,
                             "read_ticket": 31, "send_email": 4}
}
```

Keep `read_invoice` and `update_invoice`. Move ticket work to another agent. Remove `delete_customer`, `patch_ticket` and `update_ticket`. Scope `run_sql` to a read-only role, or replace it. Review `send_email` with the owner before keeping it.

### Exam Trap ⚠️

<div class="note-trap">Tuning the prompt to say "choose carefully" while all 34 tools stay connected. A sentence does not remove a tool the agent should never reach.</div>

### Go deeper

- [Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

---

## 3.2 Authentication and Authorization Posture

### Key Concept

**Authentication says who is calling; authorization says what that caller may do. Check both, per call.**

A shared admin credential makes every request look the same, so the agent can do anything the credential can. Injected text in a retrieved page can then steer a powerful key. Use the narrowest identity that fits, and keep secrets out of places the model can read.

**Think of a hotel key card**: it works at the door, but the question is which floors it opens.

### Real use

A developer at Corvane Health connects an agent to an internal records server. Each request carries a short-lived token for the signed-in clinician, so the server enforces what that clinician may see.

### How it works

One service key for the whole agent lets a junior user's request read a senior user's records, because the server only knows "the agent".

- **Credential exposure:** keys in prompts, logs, repos or client-side code. Keep keys on your back end and out of model-readable context.
- **Escalation:** a broad shared identity, or a token passed to a server with more rights than the task needs. The agent then acts as the strongest party in the chain.
- **Workspaces and keys:** the Claude API scopes a key to one workspace or to the organisation, and keys can expire. Use a separate workspace per environment or team.
- **Federation:** Workload Identity Federation and CLI sign-in give short-lived tokens for one workspace, with no key to copy or rotate.
- **MCP connector:** you complete the OAuth flow yourself and pass the token as `authorization_token`. Refresh it as needed.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Per-user token | The server must enforce what each user may see | You manage token issue and refresh |
| Workload federation | CI or a service calls the API | Needs an identity provider |
| Scoped key, per workspace | Simple service, one environment | A leaked key stays valid until it expires or is revoked |
| Shared admin key | Almost never | One leak exposes everything |

### How to do it

Spot the exposure in this connector config, then fix each item.

```json
{
  "mcp_servers": [{"type": "url", "url": "https://records.internal.example/mcp",
    "name": "records", "authorization_token": "<service-admin-token>"}],
  "tools": [{"type": "mcp_toolset", "mcp_server_name": "records"}]
}
```

1. Replace the admin token with the calling user's token, so the server sees the real identity.
2. Add a `default_config` that disables all tools, then enable only the read tools the job needs.
3. Keep the token on your back end, and log request IDs, not token values.

### Exam Trap ⚠️

<div class="note-trap">Rotating the shared admin key every week. Rotation shortens a leak; it does not stop one user's request reaching another user's data.</div>

### Go deeper

- [Authentication](https://platform.claude.com/docs/en/manage-claude/authentication)
- [API keys and expiry](https://platform.claude.com/docs/en/manage-claude/api-keys)
- [MCP connector](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector)

---

## 3.3 Relieving the Binding Performance Constraint

### Key Concept

**Find the constraint that is actually binding, then change only the knob that relieves it.**

If answers are wrong, latency work will not help. If answers are right but slow, a bigger model will not help. Measure first, then move one of four knobs: retrieval depth, model tier, caching and call pattern.

**Think of a traffic jam**: widening the road does nothing if the fault is a broken light.

### Real use

A product engineer at Quillon Travel finds the support bot is accurate but takes 7 seconds. The time sits in three sequential tool calls, so she runs the independent ones in parallel.

### How it works

A team moves to a larger model to fix slow answers. Accuracy was already 96%, latency gets worse, and cost rises.

- **Accuracy binding:** wrong or ungrounded answers. Raise retrieval depth, add reranking, use a stronger tier, or add a verification step. Each costs latency.
- **Latency binding:** right answers, too slow. Cache the stable prefix, run independent calls in parallel, cut sequential steps, shrink retrieved context, or use a smaller tier.
- **Caching helps both:** cache reads are cheaper and faster, and they do not count towards input-token rate limits.
- **Async work:** if nobody is waiting, accuracy wins, and a batch job can spend the time.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| More retrieval depth or rerank | Correct answer exists in the corpus but is missed | Adds a step and tokens |
| Stronger tier | Reasoning, not retrieval, is the failure | Higher cost and usually slower |
| Cache the prefix | Same long prefix on many calls | Needs a stable prefix; first call pays the write |
| Parallel or fewer calls | Time is spent waiting in a chain | Tools must be independent |

### How to do it

Read the timing from a trace. Budget: p95 under 4 s.

```
retrieve   0.4 s    (top 5 chunks)
tool A     1.1 s  -> tool B 1.3 s  -> tool C 1.0 s   (no dependency between them)
model      1.6 s
total      5.4 s   accuracy on 200 graded cases: 95%
```

Latency binds, accuracy does not. Running A, B and C together cuts the chain from 3.4 s to about 1.3 s, for a total near 3.3 s. A bigger model or deeper retrieval would add time and buy nothing.

### Exam Trap ⚠️

<div class="note-trap">Choosing the most accurate configuration when the stated limit is latency. Read the stated SLA first, then keep accuracy at its floor.</div>

### Go deeper

- [Rate limits and cache-aware input tokens](https://platform.claude.com/docs/en/api/rate-limits)

---

## 3.4 Instrumentation and Monitoring Gaps

### Key Concept

**A green dashboard shows the call succeeded, not that the answer was right.**

Agent failures are often silent: a 200 response carrying a wrong or stale answer. Uptime and error rate will not see it. You need traces of each step, quality sampling on live traffic, and alerts on drift.

**Think of a smoke alarm with no battery**: the panel is green until the fire.

### Real use

An SRE at Halden Retail adds a daily sample of 100 live answers, graded against the source documents. Groundedness is the number that falls first when an index goes stale.

### How it works

After a CMS migration the policy index stops updating. The assistant keeps citing last quarter's returns policy. Every call returns 200, latency is normal, and complaints arrive three weeks later.

- **Trace every step:** query, retrieved chunk IDs and dates, tool inputs and outputs, and the final answer.
- **Grade a sample:** automated graders or rules on a slice of traffic, for groundedness, citation validity and task success.
- **Watch drift:** retrieval hit rate, index freshness, tool-selection mix and refusal rate, over time.
- **Alert on the business outcome:** not only on errors.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Error and latency metrics | Always, as the base layer | Blind to wrong answers |
| Step-level tracing | You must find which step failed | Storage, and care with personal data |
| Sampled quality grading | Wrong answers carry a cost | Grader cost and grader bias |
| Drift alerts | Sources or models change over time | Needs a baseline and thresholds |

### How to do it

Find the missing signal in this weekly report.

```
week   requests  5xx   p95     tool_errors   thumbs_down
 41    48,200    0.1%  2.1 s   0.4%          2.0%
 42    49,100    0.1%  2.0 s   0.3%          2.1%
 43    47,900    0.1%  2.2 s   0.4%          2.0%
```

Nothing here measures whether the answer matched the source. Add: newest source date among retrieved chunks, a weekly groundedness score on a 100-answer sample, and an alert when either moves past a set threshold.

### Exam Trap ⚠️

<div class="note-trap">Adding more infrastructure metrics such as CPU, memory and error rate. They were healthy throughout; the missing signal was answer quality.</div>

### Go deeper

- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

---

## 3.5 Retrieval Architecture Selection

### Key Concept

**Match retrieval to the corpus: put small corpora in context, index large stable ones, and search live ones with tools.**

There are three shapes. A pre-built RAG pipeline finds chunks before the model runs. Agentic search lets the model look things up as it goes. Full-corpus context puts everything in the prompt. Corpus size, how often it changes, and the latency you can spend decide which.

**Think of three libraries**: a desk shelf you read end to end, a card catalogue, and a librarian you send to look.

![A retrieval pipeline in two lanes: pages are split, given context and indexed twice every week, and each question searches both indexes with an access filter, reranks and answers with citations, with a fallback when nothing scores well.](/content/skillup/ccap/images/ccap-3-5-retrieval-pipeline.svg)

### Real use

A knowledge engineer at Tallow Insurance indexes 40,000 policy pages once a week with contextual retrieval. Claims handlers ask precise questions and get cited answers in under two seconds.

### How it works

A vector-only index returns pages about "error codes" but misses the page for "TS-999", because the exact string matters and the embedding blurs it.

- **Full corpus in context:** Anthropic's guidance is that a knowledge base under about 200,000 tokens can go straight into the prompt, with prompt caching for speed and cost.
- **Indexed RAG:** for larger, stable corpora. Combine embeddings with BM25, then rerank.
- **Contextual retrieval:** prepend a short, chunk-specific explanation (usually 50 to 100 tokens) to each chunk before embedding and before building the BM25 index. In Anthropic's tests this cut top-20 retrieval failures by 49%, and by 67% with reranking.
- **Agentic search:** for changing or structured sources, or when a lookup is exact (use the database). It is slower, and the model needs good tools and guidance.
- **Fallback:** if the index returns nothing above a score threshold, search live or say so, and never answer from thin air. Use search result blocks so Claude can cite sources.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Full corpus in context | Under about 200k tokens, cached | Cost and context rot as it grows |
| Hybrid RAG with rerank | Large, stable, many queries | Index upkeep; rerank adds latency |
| Agentic search | Live, structured, or exact-lookup data | More steps, slower, needs good tools |
| Hybrid of both | Fast first pass, then explore | More moving parts to monitor |

### How to do it

Read the retrieval failure rates and pick the change. Top-20 failure rate on the team's own test set:

```
embeddings only              5.7%
+ contextual embeddings      3.7%
+ contextual BM25            2.9%
+ reranking                  1.9%
```

These are Anthropic's published figures; measure your own. If the budget allows a little extra latency, take the last row. If latency is tight, stop at 2.9% and skip reranking.

### Exam Trap ⚠️

<div class="note-trap">Sending a live order-status question through a vector index. The answer sits in a system of record, so a direct query is exact, fresher and cheaper.</div>

### Go deeper

- [Introducing Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval)
- [Search results](https://platform.claude.com/docs/en/build-with-claude/search-results)
- [Citations](https://platform.claude.com/docs/en/build-with-claude/citations)
- [Embeddings](https://platform.claude.com/docs/en/build-with-claude/embeddings)

---

## 3.6 Connection Mechanism Selection

### Key Concept

**Use MCP for reusable, discoverable tools, a direct call for a fixed fast path, and agent handoff for work that needs its own reasoning.**

All three connect Claude to something outside itself. They differ in who reuses the connection, how much state it carries, and how much security you must add. The sophisticated choice is not automatically the right one.

**Think of plugging in a lamp**: a standard socket for many devices, a hard-wired cable for one, or hiring an electrician.

![A decision chain: work that needs its own plan goes to another agent, a tool several clients reuse goes behind an MCP server, and one fixed fast call stays a direct API call.](/content/skillup/ccap/images/ccap-3-6-connection-choice.svg)

### Real use

A developer at Oakmere Bank exposes the ledger lookup as one MCP server. The support assistant, the audit tool and the risk agent all reuse it, so nobody rebuilds the connection.

### How it works

A team wraps a single fixed lookup, called millions of times a day by one service, in a full MCP server. It adds a hop and a protocol for a call that never changes or gets reused.

- **MCP:** standard discovery and invocation across clients. Adds a protocol layer and a server to secure. The API's MCP connector reaches remote servers over HTTP and supports tool calls only. Local stdio servers are not reachable through it.
- **Direct API or CLI:** lowest overhead and easiest to audit, but you write and maintain the glue for each system.
- **Agent handoff:** the delegate plans, uses its own tools and keeps its own state. Use it when the sub-task needs judgement, not just data. It costs more tokens and is harder to trace.
- **Statefulness:** a stateless lookup wants a tool. A multi-step job with memory wants an agent.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| MCP server | Several clients reuse the tools; tool set changes | Server to run, secure and trim |
| Direct API or CLI | One fixed, high-volume, latency-critical call | Per-system glue, no reuse |
| Agent handoff | Sub-task needs its own reasoning and tools | Cost, latency, harder tracing |
| MCP connector (API) | Remote HTTP server, no client of your own | Tools only; no local servers |

### How to do it

Decide for each row of this table.

```
need                                   clients  calls/day  state      choose
price lookup for checkout              1        9,000,000  none       ?
CRM search, reused by 4 assistants     4        20,000     none       ?
"investigate this fraud alert"         1        300        multistep  ?
```

Row 1: direct call. Row 2: MCP, because four clients share it. Row 3: agent handoff, because it needs its own plan and notes.

### Exam Trap ⚠️

<div class="note-trap">Treating MCP as always better than a direct call. It standardises discovery, not speed, and it adds a layer a fixed hot path does not need.</div>

### Go deeper

- [MCP connector](https://platform.claude.com/docs/en/agents-and-tools/mcp-connector)
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

---

## 3.7 Progressive Discovery vs. Monolithic Context Loading

### Key Concept

**Load what every turn needs, and discover the rest on demand.**

Loading everything up front guarantees the model sees it, but you pay for it on every turn and focus drops as context grows. Progressive discovery keeps the window lean and costs an extra step when something is needed.

**Think of a reference desk**: keep the dictionary open, fetch the encyclopaedia when asked.

### Real use

A developer at Marlowe Analytics registers 60 tools from five MCP servers with `defer_loading: true`. The model searches for the few it needs, and the first-turn prompt shrinks to a handful of definitions.

### How it works

A five-server setup can use around 55k tokens on tool definitions before any work starts. Tool search typically cuts that by over 85% by loading the 3 to 5 tools a request needs.

- **Tool search:** mark tools `defer_loading: true`. At least one tool, normally the search tool itself, stays loaded.
- **When it pays:** Anthropic recommends it from 10 tools or more, or over 10k tokens of definitions. Keep the 3 to 5 most-used tools loaded.
- **When it does not:** under 10 tools, every tool used on every request, or tiny definitions.
- **Same idea elsewhere:** Agent Skills load instructions on demand. Agents that hold file paths or queries and fetch just in time do the same for data.
- **Cost to watch:** discovery adds a round trip, and weak tool descriptions make the right tool hard to find.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Load all up front | Few tools or documents, all used each turn | Tokens spent on every turn |
| Tool search | Many tools, a few used per turn | Extra step on first use |
| Just-in-time fetch | Large data, referenced by path or query | Slower than precomputed context |
| Hybrid | Core always needed, long tail occasional | Two mechanisms to tune |

### How to do it

Turn this tool list into a config. Of 42 tools, four are used on nearly every turn.

```json
"tools": [
  {"type": "tool_search_tool_regex_20251119", "name": "tool_search_tool_regex"},
  {"name": "get_customer", "description": "...", "input_schema": {}},
  {"name": "create_case", "description": "...", "input_schema": {}},
  {"name": "export_ledger", "description": "...", "input_schema": {},
   "defer_loading": true}
]
```

Leave the four common tools loaded, and add `defer_loading: true` to the other 38, each with a clear description so search can find it. Measure the prompt size before and after.

### Exam Trap ⚠️

<div class="note-trap">Deferring all 6 tools of a small agent that uses each one every turn. You add a search step to every request and save almost nothing.</div>

### Go deeper

- [Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

---

## 3.8 Production Reliability Controls

### Key Concept

**Read the error first, then choose: wait, slow down, stop, route elsewhere, or make the retry safe.**

Not every failure should be retried. A rate limit says wait. A spend cap says stop. A retried side effect can happen twice. The reliable design separates the model call, which is safe to repeat, from tool actions, which are not.

**Think of a lift button**: pressing it again does not bring the lift faster, and it might call a second lift.

### Real use

A reliability engineer at Keswick Couriers puts an idempotency key on the `create_pickup` tool. When a timeout makes the agent retry, the booking service returns the first booking instead of making a second one.

### How it works

A tool call times out after the booking succeeded. The agent tries again, and a driver is sent twice.

- **Read the status:** 429 is a rate limit, with `retry-after` on most. A 429 with `error_code` `enforced_spend_limit_reached` has no `retry-after`, and retrying fails until access resumes. A spend limit you set yourself returns 400. A 529 or 5xx is transient.
- **Rate limits:** limits are per minute for requests, input tokens and output tokens, with a token bucket that refills continuously. Cache reads do not count towards input-token limits.
- **Ramp limits:** a sharp jump in usage can return a 429 even under your limits (`ramp_limit_exceeded`). Hold steady, then rise by at most a step a minute, and spread bulk jobs.
- **SDK retries:** the SDK retries twice by default for connection errors, timeouts, 408, 409, 429 and 500 and above, honours `retry-after`, and otherwise backs off from 0.5 to 8 seconds. It does not retry an error that arrives inside a stream.
- **Idempotency:** the model call has no effect beyond cost, but a tool that sends, books or charges does. Give it a key built from the business operation, not from the model's tool-use ID, because a fresh model response carries new IDs. The service must return the first result for a repeated key.
- **Fallback routing:** a refusal is a normal 200 response with `stop_reason: refusal`, and the docs point to retrying on a fallback model. Fall back only before any tool effect has committed, and reuse the same keys.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Wait per `retry-after`, then retry | Rate-limit 429, 529 or 5xx | Adds delay; cap the attempts |
| Stop, alert, queue | Spend-cap 429 or a 400 spend limit | Work waits until access returns |
| Ramp traffic gradually | `ramp_limit_exceeded` or a new bulk job | Slower start |
| Idempotency key on the tool | Any tool that sends, books, pays or deletes | The receiving service must support it |
| Fallback model or surface | Refusal, or a model unavailable | Different behaviour; re-check output |

### How to do it

Read this trace, then fix it.

```
10:02:11  model 200  tool_use create_pickup(order=A-4471, slot=14:00)
10:02:12  booking service: booked P-9032, response lost (client timeout 10 s)
10:02:22  agent retries create_pickup(order=A-4471, slot=14:00)
10:02:23  booking service: booked P-9033
10:05:40  model 429  rate_limit_error  retry-after: 17
10:05:57  model 429  rate_limit_error  retry-after: 17   (SDK retry 1)
10:06:14  model 429  details.error_code=enforced_spend_limit_reached  (no retry-after)
```

1. Two pickups for one order: add an idempotency key such as `pickup:A-4471:14:00`. The second call returns P-9032.
2. The two `retry-after` waits were correct. Do not add a shorter custom delay.
3. The final 429 is a spend cap: stop retrying, alert the owner, and queue the work. Do not route it to another key to get around the cap.
4. Set retries in one layer only. The SDK's two retries inside your own retry loop multiply attempts.

### Exam Trap ⚠️

<div class="note-trap">Retrying every 429 with a short fixed delay. A spend-cap 429 never clears that way, and a tool that already acted will act again without an idempotency key.</div>

### Go deeper

- [API errors](https://platform.claude.com/docs/en/api/errors)
- [Rate limits](https://platform.claude.com/docs/en/api/rate-limits)
- [Streaming and error events](https://platform.claude.com/docs/en/build-with-claude/streaming)
- [Stop reasons and fallback](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

---

## Deep Dive: Making Integration Click

### 1. The connective narrative

Every lesson here sizes something to what the job truly needs. Lessons 3.1, 3.2 and 3.7 limit exposure: which tools exist, whose identity they use, and what sits in the window. Each extra tool, broad token or loaded document is cost and risk with no return.

Lessons 3.3 and 3.4 are about knowing the truth of the system. First you find the constraint that is binding. Then you make sure you would see a failure that still returns 200.

Lessons 3.5 and 3.6 are the mechanics of reaching information and systems. Lesson 3.8 is what keeps them working when the world misbehaves. Across all eight, the right answer is the smallest change that fixes the stated problem without creating a new one.

### 2. Worked scenario

> **Scenario.** Fenwick Mutual runs a claims assistant. It has 27 tools from four MCP servers, a 90,000-page policy library and a nightly batch that summarises claims.
>
> 1. **Tools.** Tool choice errors are rising. Only 6 tools appear in the last 1,000 runs. They defer 21 with tool search and keep the 6 loaded. Prompt size falls, and look-alike tools no longer compete.
> 2. **Identity.** The servers use one admin token. They move to per-user tokens, so a handler sees only their own region's claims.
> 3. **Retrieval.** Policy pages are large and stable, so they index with contextual retrieval and hybrid search. A live claim-status question goes to the claims database, not the index.
> 4. **Night failure.** The batch starts 40 workers at once and gets `ramp_limit_exceeded` 429s. They start at 5 workers, add 5 a minute, and the errors stop. One worker then hits a spend-cap 429. They stop that job and alert finance rather than retry.
> 5. **Duplicate letters.** A `send_letter` tool timed out after sending, and was retried. They add a key `letter:claim-812:acknowledge`, and the print service returns the first job.

### 3. Memory aid

**TRACE** the failure before you change anything:

- **T**ools: what is connected, and what is used?
- **R**ights: whose identity does each call carry?
- **A**nswer quality: would a wrong 200 be noticed?
- **C**ontext: what is loaded every turn that is needed rarely?
- **E**rror: which status, which code, and is the action safe to repeat?

### 4. Exam strategy for this domain

- Wrong options add something impressive: more tools, a bigger model, rotation, a new protocol. Right options remove, scope or measure.
- Find the binding constraint or the error code in the artefact before reading the options.
- Anything that sends, books, pays or deletes needs an idempotency key before a retry is safe.
- Five minutes before the exam: fix the named problem with the smallest change that does not create a new one.

---

## Cheat Sheet 📋

| Situation | What to do |
|---|---|
| Agent has many look-alike tools | Remove, scope down, split by role, or defer with tool search |
| One shared admin token behind the agent | Use per-user or short-lived identity; enforce authorization per call |
| Answers right but too slow | Cache the prefix, run independent calls in parallel, cut steps |
| Answers wrong, latency fine | Deeper retrieval, rerank, stronger tier, or verify |
| 200 responses, quality falling | Trace steps, sample and grade answers, alert on drift |
| Corpus under about 200k tokens | Put it in context and cache it |
| Large stable corpus, exact terms matter | Contextual retrieval, hybrid BM25 plus embeddings, rerank |
| Exact lookup in a system of record | Query it directly, not a vector index |
| Many clients need the same tools | MCP server |
| One fixed hot call | Direct API or CLI |
| Sub-task needs its own planning | Agent handoff |
| 10 or more tools, few used per turn | Tool search with `defer_loading` |
| 429 with `retry-after` | Wait that long, then retry, with a cap |
| 429 `enforced_spend_limit_reached` | Stop, alert, queue; do not retry |
| 429 `ramp_limit_exceeded` | Hold level, rise one step a minute |
| Tool may have acted before the timeout | Idempotency key from the business operation |
| Refusal (HTTP 200) | Fall back before any effect has committed |
