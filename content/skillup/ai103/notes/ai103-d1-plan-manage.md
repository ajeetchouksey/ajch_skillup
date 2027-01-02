# D1: Plan and manage an Azure AI solution

> **Exam weight**: 25–30% · **Questions**: 52 in the bank

## Overview

This domain is about the choices you make before and after the code: which model, which service, which deployment, and who may do what. You will also keep the solution healthy, safe and affordable. **Pick the smallest thing that meets the need, then prove it with evaluation and logs.**

> 💡 **Human Angle**: Think of opening a clinic. You hire staff, set up rooms, lock the drug cabinet, keep records and check results. An AI solution needs the same five habits.

---

## 1.1 Choose a model for each task

### Key Concept

**Start from the task and its limits, not from the biggest model.**

A large language model (LLM) handles open reasoning. A small language model (SLM) is cheaper and faster for narrow jobs. Multimodal models accept more than text. Foundry Tools are ready-made services for jobs such as speech, translation and document reading.

**Choosing a model is like choosing a vehicle: you do not hire a lorry to deliver one letter.**

![Decision chain: a ready-made tool first, then a small model for narrow tasks, model router for mixed prompts, otherwise a capable LLM.](/content/skillup/ai103/images/ai103-1-1-model-choice.svg)

### Real use

A vet group needs three things: transcripts of phone calls, sorting of short email requests, and advice drafts for unusual cases. They use Speech for the calls, a small model for sorting and a reasoning LLM for the drafts.

### How it works

- The model catalogue holds models sold by Azure (Microsoft support and terms) and models from partners and the community.
- Filter by region, deployment option, lifecycle and features such as tool calling.
- Model leaderboards (preview) compare quality, safety, cost and throughput. They cover text language models, with a separate board for embeddings.
- **Model router** is one deployment that picks a model for each prompt. Its modes are balanced (default), quality and cost.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Foundry Tool | The job is a known service, such as speech or translation | Less freedom to shape behaviour |
| SLM | Narrow, high-volume tasks, or edge and local use | Weaker on open reasoning |
| Multimodal model | Input includes images or other media | Check region and cost |
| Model router | Prompts vary widely in difficulty | The model answering changes per call |
| One fixed LLM | You need repeatable behaviour | You pay its price for easy prompts too |

### How to do it

1. Write down input types, output quality, latency, region and budget.
2. Shortlist models with catalogue filters and leaderboards.
3. Evaluate the shortlist on your own data.
4. With model router, put its deployment name in `model` and log the response `model` field.

### Exam Trap ⚠️

<div class="note-trap">A top leaderboard place does not prove a model suits your data. Also, model router does not accept audio input, and naming another model in the request bypasses it.</div>

### Go deeper

- [Foundry models overview](https://learn.microsoft.com/en-us/azure/foundry/concepts/foundry-models-overview)
- [Model leaderboards](https://learn.microsoft.com/en-us/azure/foundry/concepts/model-benchmarks)
- [Configure model router](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/model-router-configure)

---

## 1.2 Choose Foundry services for generation, grounding, and agents

### Key Concept

**Match the service to who runs the logic: your code, a configured agent, or your own agent in a container.**

Generation comes from a model deployment. Grounding comes from search tools. Agent workflows run on Foundry Agent Service. Multimodal processing often belongs to Content Understanding.

**The services are stations in a kitchen: one cooks, one fetches ingredients, one runs the order.**

### Real use

A museum wants a visitor guide that answers from its catalogue and can book a tour. The team uses a prompt agent, Foundry IQ for the catalogue and a function tool for bookings.

### How it works

- **Responses API**: call a model with instructions and tools kept in your code.
- **Prompt agent**: you configure instructions, model and tools, and Foundry runs it. Voice prompt agents use Voice Live.
- **Hosted agent**: your code, built with a framework such as Agent Framework or LangGraph, runs in a managed sandbox.
- **Grounding**: file search for uploaded files, web search for public facts, and Foundry IQ for organisation knowledge. The exam skill says Azure AI Search; current docs call it **Foundry IQ (Azure AI Search)**.
- **Multimodal**: Content Understanding turns documents, images, audio and video into structured output.

### Choose when

| Need | Choose | Trade-off |
|---|---|---|
| One model call with your own loop | Responses API | You manage definitions and state |
| Agent without custom orchestration | Prompt agent | Less control over the run |
| Custom code or framework | Hosted agent | Container compute cost |
| Vector and hybrid search over your index | Foundry IQ | A separate resource to run |
| Quick grounding on a few files | File search | Less control over indexing |
| Fields from forms, images or video | Content Understanding | Generative output to validate |

### How to do it

1. List the jobs: generate, ground, act, read media.
2. Pick a prompt agent unless you need your own code.
3. Add only the tools the jobs need.
4. For fixed-layout forms at low latency, compare Document Intelligence with Content Understanding.

### Exam Trap ⚠️

<div class="note-trap">Web search is not a way to ground on private company files. It searches public information. Use file search or Foundry IQ for your own content.</div>

### Go deeper

- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [What is Foundry IQ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq)
- [Choose the right AI tool for documents](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/choosing-right-ai-tool)

---

## 1.3 Choose a method for retrieval and indexing

### Key Concept

**Decide two things separately: how content gets into the index, and how it comes out.**

Content goes in by push or pull. It comes out by keyword, vector, hybrid or agentic retrieval.

**An index is a library: someone must shelve the books before anyone can find them.**

![Two paths into one index, push from your code or pull by an indexer, then two ways out, classic hybrid query or agentic retrieval.](/content/skillup/ai103/images/ai103-1-3-retrieval-paths.svg)

### Real use

A ferry operator updates sailing notices every few minutes, so their code pushes each change. Their manuals sit in Blob storage, so an indexer pulls them on a schedule.

### How it works

- **Push**: your code uploads documents through the API. Any source, any timing, up to 1,000 documents or 16 MB per batch.
- **Pull**: an indexer reads a supported source, tracks changes and can run as often as every 5 minutes. Skillsets for enrichment and integrated vectorisation attach to indexers.
- **Hybrid search** runs keyword and vector queries together and merges them with Reciprocal Rank Fusion. Semantic ranking can then reorder results.
- **Agentic retrieval** uses a model to plan subqueries across knowledge sources and return citations.
- **Chunking** splits long documents into passages before embedding. File search does this for you, by default 800 tokens with 400 overlap.
- The agent's Azure AI Search tool needs a project connection and an index name, and uses one index per tool. Include a source URL field so answers can cite.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Keyword | Exact codes, names, dates | Misses different wording |
| Vector | Meaning matters more than words | Weak on exact identifiers |
| Hybrid + semantic | Classic RAG, predictable speed | One query, your orchestration |
| Agentic retrieval | Complex or multi-part questions | More moving parts and model calls |
| Push | Freshness or unsupported source | You write the ingestion |
| Pull | Supported source, scheduled refresh | Not instant |

### How to do it

A hybrid query with semantic ranking:

```json
{
  "search": "cabin heating fault E41",
  "vectorQueries": [{ "kind": "vector", "vector": [0.01, 0.02],
                      "k": 50, "fields": "contentVector" }],
  "queryType": "semantic",
  "semanticConfiguration": "manuals-config",
  "top": 10
}
```

The vector is shortened here.

### Exam Trap ⚠️

<div class="note-trap">An <code>orderby</code> clause overrides relevance ranking. And integrated vectorisation needs an indexer with a skillset, not just a push of raw text.</div>

### Go deeper

- [RAG overview](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview)
- [Data import: push and pull](https://learn.microsoft.com/en-us/azure/search/search-what-is-data-import)
- [Hybrid search](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview)

---

## 1.4 Choose memory, tools, and knowledge for agents

### Key Concept

**Memory remembers the user, knowledge holds the organisation's facts, and tools act.**

A conversation keeps short-term context. **Memory** (preview) keeps long-term facts across sessions. Knowledge comes from Foundry IQ or file search. Tools call systems.

**Memory is a notebook about the customer, knowledge is the company handbook, tools are the keys and telephone.**

### Real use

A gym's coaching agent remembers that a member has a sore knee (memory), quotes the class policy (knowledge) and books a session (tool).

### How it works

- Memory has three types: user profile, chat summary and procedural. It needs a chat and an embedding deployment.
- A **scope** separates users. The memory tool can use `{{$userId}}`.
- A **toolbox** gives one MCP-compatible endpoint for a curated set of tools, with central authentication, guardrails and versions.
- **Function calling**: your application runs the function. **MCP** and **OpenAPI** tools call a server or an API.
- Project connections hold secrets. Treat tool descriptions and results as untrusted input.
- Memory extracts facts, consolidates duplicates and then retrieves what fits. It is open to poisoning, so keep sensitive data out and offer deletion.
- Toolboxes have versions, so you can change the default tool set without redeploying agents. Function calling and SharePoint are added to the agent directly.

### Choose when

| Need | Choose | Trade-off |
|---|---|---|
| Learned preferences of a user | Memory | Preview; risk of poisoned memories |
| Curated company content, shared by agents | Foundry IQ | A search service to run |
| Documents the user supplies | File search | Limited tuning |
| Your own code or local action | Function calling | You execute and secure it |
| Existing tool server | MCP tool | Trust the server first |
| Many agents, same tools | Toolbox | Approval setting is not enforced there |

### How to do it

```python
tool = MemorySearchPreviewTool(
    memory_store_name="member_memory",
    scope="{{$userId}}",
    update_delay=300,
)
```

Create the store first, and give the project managed identity the Foundry User role.

### Exam Trap ⚠️

<div class="note-trap">Memory is not a document store. Putting policy manuals into memory is wrong; use knowledge. Memory stores also do not support virtual network integration.</div>

### Go deeper

- [Agent memory](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory)
- [Use memory](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/memory-usage)
- [Tool catalogue and toolboxes](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/tool-catalog)

---

## 1.5 Design Azure infrastructure for AI apps and agents

### Key Concept

**The Foundry resource is the shared platform; each project is an isolated workspace inside it.**

Models, networking and security sit on the resource. Agents, files and evaluations sit on the project. Storage, Key Vault and search stay separate resources with their own access rules.

**The resource is an office building, projects are locked suites, and the connected services are outside suppliers.**

![A Foundry resource holds projects; storage, database, search and key vault sit outside and connect to it.](/content/skillup/ai103/images/ai103-1-5-infrastructure.svg)

### Real use

A law firm must keep client data in its own accounts. They choose the **standard** agent setup with their own Storage, Cosmos DB and search, and one project per matter team.

### How it works

- **Basic setup**: conversations, files and vector stores live in Microsoft-managed storage.
- **Standard setup**: they live in your Azure Storage, Cosmos DB and Azure AI Search.
- Projects isolate data; agents in one project share files and indexes.
- A default managed Key Vault holds connection secrets, or you bring your own.
- There is no automatic cross-region failover. Deploy per region if you need it.
- Data at rest stays in the chosen geography.
- Customer-managed keys need a Key Vault in the same region with soft delete and purge protection.
- Creating the account and project needs the Foundry Account Owner role; standard setup also needs someone who can assign roles.

### Choose when

| Decision | Choose it when | Trade-off |
|---|---|---|
| Basic setup | Prototypes and simple apps | Less control over stored data |
| Standard setup | You must own data or use customer-managed keys | More resources and cost |
| New project | Teams or data must not mix | More role assignments |
| Second region | You need resilience | You build the failover |

### How to do it

1. Decide region and data residency.
2. Choose basic or standard agent setup before production.
3. For standard, give each Cosmos DB container at least 1,000 RU/s: three containers per project.
4. Plan inbound and outbound networking at creation.

### Exam Trap ⚠️

<div class="note-trap">Switching from basic to your own storage later does not move existing agent data. Choose the setup early.</div>

### Go deeper

- [Foundry architecture](https://learn.microsoft.com/en-us/azure/foundry/concepts/architecture)
- [Agent environment setup](https://learn.microsoft.com/en-us/azure/foundry/agents/environment-setup)
- [Use your own resources](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-your-own-resources)

---

## 1.6 Choose and configure model and agent deployments

### Key Concept

**A model deployment fixes where and how you pay; an agent endpoint fixes which version callers get.**

Deployment types differ by data processing location, billing and capacity. Agents have a stable endpoint and immutable versions.

**The deployment type is your travel ticket; version pinning is reserving the same seat each time.**

![Decision chain for deployment type: offline work to batch, steady load to provisioned, data zone rules to data zone, otherwise global standard.](/content/skillup/ai103/images/ai103-1-6-deployment-type.svg)

### Real use

A seed bank classifies 400,000 old records overnight with batch. Its public chat assistant uses global standard. After testing, they pin the agent to version 2.

### How it works

- **Global** can process anywhere, **Data Zone** stays in a zone such as the EU, **Standard** (regional) stays in the Azure geography.
- **Provisioned** reserves capacity for predictable latency. **Batch** costs half and targets 24 hours.
- **DeveloperTier** is only for testing fine-tuned models and is deleted after 24 hours.
- `versionUpgradeOption` controls model upgrades. With `NoAutoUpgrade`, the deployment stops at retirement.
- An agent version selector defaults to latest. Pin one version at 100 percent; there is no traffic split.
- Provisioned deployments do not upgrade themselves. Plan model changes before retirement dates.
- Any change to an agent makes a new version. Callers can still ask for an older one, so delete versions that are unsafe.
- Azure Policy can refuse deployment types you do not want.

### Choose when

| Type | Choose it when | Trade-off |
|---|---|---|
| Global Standard | Default start, high quota | Processing location varies |
| Data Zone Standard | Processing must stay in a zone | Less global capacity |
| Standard (regional) | Processing must stay in the geography | Lower quota |
| Provisioned | Steady, high, latency-sensitive load | You pay for reserved capacity |
| Batch | Large jobs that can wait | Not interactive |

### How to do it

```python
project_client.agents.update_details(
    agent_name="seed-helper",
    agent_endpoint=AgentEndpointConfig(
        version_selector=VersionSelector(version_selection_rules=[
            FixedRatioVersionSelectionRule(
                agent_version="2", traffic_percentage=100)
        ])))
```

Callers of the agent endpoint use Entra ID and the Foundry Agent Consumer role. API keys do not work there.

### Exam Trap ⚠️

<div class="note-trap">Calling the project Responses API with an agent reference and no version ignores your pin and uses the latest version.</div>

### Go deeper

- [Deployment types](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types)
- [Configure agents](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/configure-agent)
- [Model versions and upgrades](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/working-with-models)

---

## 1.7 Integrate Foundry projects with CI/CD pipelines

### Key Concept

**Ship agent changes like code: sign in without secrets, deploy, then gate on evaluation.**

A pipeline signs in with a federated identity, deploys the agent, calls it once and evaluates it. A failed gate stops the release.

**The evaluation gate is the taster at a bakery: nothing goes on the shelf untasted.**

![Pipeline stages: sign in with federated identity, deploy, smoke test, evaluate, then a quality gate.](/content/skillup/ai103/images/ai103-1-7-pipeline.svg)

### Real use

A charity's helpline agent is changed by three people. Each merge to main deploys to a test project and runs evaluation before anyone promotes it.

### How it works

- GitHub Actions uses **OIDC**: `id-token: write`, no client secret, and a federated credential tied to the repository and branch.
- `azd deploy` publishes the agent (prompt-agent support is preview). It does not create infrastructure.
- The `microsoft/ai-agent-evals` action (preview) evaluates named agent versions and can compare with a baseline.
- `azd ai eval run show` with `--fail-on` turns a score into a pass or fail step.
- Treat the evaluation data file as code: queries, expected answers and the evaluators to run are reviewed with the change.
- Do not run a full evaluation on every commit, because each run costs tokens. Fork pull requests should skip it, and do not use `pull_request_target`.
- Pin third-party actions to a commit, so the pipeline does not change under you.

### Choose when

| Step | Use it when | Trade-off |
|---|---|---|
| Smoke call | Check the deployment answers | Says nothing about quality |
| Evaluation action | Review results and compare versions | Preview; costs tokens |
| Fail-on threshold | Block a bad release automatically | Also fails on operational errors |
| Scheduled run | Evaluation is slow or costly | Feedback comes later |

### How to do it

```yaml
permissions:
  id-token: write
  contents: read
steps:
  - run: azd auth login --client-id "$CLIENT_ID" --tenant-id "$TENANT_ID"
      --federated-credential-provider github --no-prompt
  - run: azd deploy --all --no-prompt
  - run: azd ai eval run show "$RUN_ID" --eval helpline
      --wait --fail-on pass-rate=0.8
```

The workflow identity needs **Foundry User** on the project.

### Exam Trap ⚠️

<div class="note-trap">Giving the pipeline identity Contributor is not enough. Contributor manages Azure resources but gives no Foundry data actions.</div>

### Go deeper

- [CI/CD for prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/quickstarts/set-up-cicd-prompt-agent)
- [Evaluation in GitHub Actions](https://learn.microsoft.com/en-us/azure/foundry/how-to/evaluation-github-action)

---

## 1.8 Manage quotas, scaling, rate limits, and cost

### Key Concept

**Quota is your share of tokens per minute; cost controls and budgets limit what you spend.**

Quota is set per subscription, region, model and deployment type. Each deployment takes a slice. Going over returns HTTP 429.

**Quota is the width of a doorway: a crowd can jam it even if the hourly headcount is fine.**

![Decision chain for a 429: budget block, then steady limit too low, then bursts, otherwise back off and retry.](/content/skillup/ai103/images/ai103-1-8-handle-429.svg)

### Real use

A ticketing app gets 429s when sales open. The team adds backoff, moves quota from a test deployment and sets a daily budget on the test project.

### How it works

- Limits are in tokens per minute (TPM), with a request limit in proportion. Requests are checked over short windows, so bursts fail early.
- Headers show remaining requests and tokens, and `retry-after-ms`.
- The OpenAI SDK retries with backoff, twice by default.
- **Provisioned** deployments return 429 at full use; **spillover** can send overflow to a standard deployment in the same resource.
- **Cost controls** (preview) can block with a budget. Azure Cost Management budgets only alert.
- Token limits count the tokens actually sent and generated. Failed requests still count towards the limit.
- Viewing quota needs Cognitive Services Usages Reader on the subscription.
- Cost controls (preview) do not count provisioned throughput, tool charges or hosted agent compute.

### Choose when

| Lever | Choose it when | Trade-off |
|---|---|---|
| Rebalance or raise TPM | Steady traffic hits the limit | Regional quota is shared |
| Retry with backoff | Short bursts | Adds latency |
| Provisioned + spillover | Steady load with peaks | Reserved cost plus overflow charges |
| AI gateway token limits | Share capacity fairly by project | Another component to run |
| Router, caching, batch | Lower token spend | Each changes behaviour or timing |

### How to do it

```python
client = openai_client.with_options(max_retries=5)
response = client.responses.create(
    model="tickets-chat",
    input="Can I change my seat?",
)
```

If you add your own retry library, set `max_retries=0` so retries do not stack.

### Exam Trap ⚠️

<div class="note-trap">A 429 is not always quota. A cost control block also returns 429, with the header <code>x-ms-budget-cause: budget_exceeded</code>. Retrying will not help.</div>

### Go deeper

- [Manage quota](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota)
- [Cost controls](https://learn.microsoft.com/en-us/azure/foundry/concepts/cost-controls)
- [Spillover](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/spillover-traffic-management)

---

## 1.9 Monitor model performance, drift, safety, and grounding

### Key Concept

**Watch two things: is it running well, and is it answering well.**

Metrics show latency, tokens and errors. Evaluation on live or saved traffic shows quality, grounding and safety. Drift means those scores move over time.

**Metrics are the dashboard dials; evaluation is the driving examiner.**

### Real use

A translation agency sees stable latency but falling groundedness after a content update. Scheduled evaluation caught what the metrics could not.

### How it works

- Connect **Application Insights** to the project. The agent's Monitor tab then shows tokens, latency, run success and evaluation scores.
- **Continuous evaluation** scores sampled live responses. **Scheduled evaluation** runs on a timer over recent traces or a fixed query set. **Scheduled red teaming** (preview) probes safety.
- Alerts on evaluations are preview.
- Deployment metrics are in Azure Monitor. Logs need diagnostic settings.
- **Groundedness** asks whether the answer is supported by the context. **Relevance** asks whether it addresses the question.
- Microsoft's docs show no separate drift feature. You compare scheduled results over time.
- For latency, use time to last byte for ordinary calls, and time to response plus time between tokens for streaming.
- Request logs record prompt and completion tokens, the deployment and, with Entra ID, the caller.
- On the dashboard, treat run success below 95 percent or latency above 10 seconds as a reason to investigate.

### Choose when

| Signal | Use it for | Trade-off |
|---|---|---|
| Azure Monitor metrics | 429s, latency, token use | No view of answer quality |
| Continuous evaluation | Quality of real traffic | Sampled; judge model cost |
| Scheduled, fixed queries | Spotting drift | Only your test cases |
| Red teaming | Safety under attack | Not normal user traffic |

### How to do it

```python
rule = project_client.evaluation_rules.create_or_update(
    id="grounding-watch",
    evaluation_rule=EvaluationRule(
        display_name="Sample live answers",
        action=ContinuousEvaluationRuleAction(
            eval_id=ev.id, max_hourly_runs=100),
        event_type=EvaluationRuleEventType.RESPONSE_COMPLETED,
        filter=EvaluationRuleFilter(agent_name=agent.name),
        enabled=True))
```

`ev` is an evaluation created with `openai_client.evals.create`.

### Exam Trap ⚠️

<div class="note-trap">A 100 percent success rate does not mean good answers. Also, a continuous rule skips further responses for that hour once it reaches <code>max_hourly_runs</code>.</div>

### Go deeper

- [Agent monitoring dashboard](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)
- [Continuous and scheduled evaluation](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [RAG evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators)

---

## 1.10 Monitor ingestion, index health, and relevance

### Key Concept

**A bad answer can start long before the model: check ingestion, then the index, then ranking.**

Indexer history shows what failed to arrive. Index statistics show what is there. Relevance evaluators show whether search returns the right things.

**It is a supply chain: delivery, shelves, then picking.**

![Three checks in order: indexer runs, index statistics and service metrics, then retrieval evaluation.](/content/skillup/ai103/images/ai103-1-10-three-checks.svg)

### Real use

A housing association's agent cannot find a new repairs policy. The indexer said success, but its warnings showed the scanned file had no text.

### How it works

- Indexer status includes **Success** even when some documents failed, up to `maxFailedItems`. Read errors and warnings.
- Run results include `success`, `transientFailure` and `reset`. A run request returns 202: accepted, not finished.
- Index statistics give document count, storage and vector size. Each chunk counts, and numbers lag by a few minutes.
- Service metrics: search latency, queries per second and throttled query percentage.
- **Document Retrieval** evaluator compares results with labelled truth (NDCG, Fidelity, Holes). **Retrieval** evaluator judges context with a model.
- Errors that repeat across runs are not passing glitches: fix the data or the skill. A schedule retries the temporary ones.
- To tune retrieval, sweep the algorithm, `top_k` and chunk size, and compare the scores.

### Choose when

| Symptom | Check | Trade-off |
|---|---|---|
| Content missing | Indexer history and warnings | Only covers indexer pipelines |
| Count not as expected | Index statistics | Delayed a few minutes |
| Slow or failing queries | Service metrics and logs | Logs need setting up |
| Wrong results ranked first | Document Retrieval evaluator | Needs labelled data |
| No labels yet | Retrieval evaluator | A model's judgement |

### How to do it

```http
GET https://<service>.search.windows.net/indexers('repairs')/search.status?api-version=2026-10-01

GET https://<service>.search.windows.net/indexes/repairs/stats?api-version=2026-10-01
```

Send a bearer token or admin key with each request.

### Exam Trap ⚠️

<div class="note-trap">A green indexer is not proof of a complete index. With private endpoints, an indexer not set to the private execution environment can fail quietly and leave the index empty.</div>

### Go deeper

- [Monitor indexers](https://learn.microsoft.com/en-us/azure/search/search-monitor-indexers)
- [Monitor queries](https://learn.microsoft.com/en-us/azure/search/search-monitor-queries)
- [Index size and statistics](https://learn.microsoft.com/en-us/azure/search/vector-search-index-size)

---

## 1.11 Secure access with identity, networking, and roles

### Key Concept

**Prefer Entra ID with managed identities, give the smallest role, and close the network paths you do not need.**

Keys give full access. Roles let you give only what a person or app needs. Private networking controls the routes in and out.

**A key opens every door; a role is a badge that opens only yours.**

![Role table: Agent Consumer uses agents, Foundry User builds, Project Manager manages projects, Account Owner manages resources.](/content/skillup/ai103/images/ai103-1-11-roles.svg)

### Real use

A hospital trust's app calls an agent with its managed identity and the Foundry Agent Consumer role. Developers get Foundry User. Key access is turned off.

### How it works

- Token scope is `https://ai.azure.com/.default`. A 401 points to the token or key; a 403 to a missing role.
- Azure **Owner** and **Contributor** have no Foundry data actions.
- Agent scope only limits endpoint calls. To separate data, use separate projects.
- `disableLocalAuth` turns keys off. Regenerate keys people already hold.
- **Inbound**: disable public access and add a private endpoint. **Outbound**: your own virtual network or a managed one. Private endpoints to Search and Storage are yours to create.
- Web search and SharePoint tools use public endpoints even in an isolated setup.
- API keys skip role checks completely, and agent endpoints do not accept them.
- Give the project managed identity its own roles on connected resources.
- Tool calls through your network need a project capability host, or you may see name resolution errors.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Managed identity | An Azure-hosted app calls Foundry | Needs role assignments |
| API key | Quick test only | Full access, must be stored |
| Private endpoint | No public inbound traffic | DNS and network work |
| Own VNet outbound | You control routing and inspection | Subnet of /27 or larger, set at creation |

### How to do it

```bash
az role assignment create \
  --assignee-object-id "$APP_ID" \
  --assignee-principal-type ServicePrincipal \
  --role "eed3b665-ab3a-47b6-8f48-c9382fb1dad6" \
  --scope "$PROJECT_SCOPE"
```

The ID is Foundry Agent Consumer. IDs stay stable through role renames (older names began "Azure AI").

### Exam Trap ⚠️

<div class="note-trap">Disabling public network access protects only traffic coming in. It does nothing about where agents and tools send data out.</div>

### Go deeper

- [Foundry role-based access](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
- [Configure private link](https://learn.microsoft.com/en-us/azure/foundry/how-to/configure-private-link)
- [Keyless authentication](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/configure-entra-id)

---

## 1.12 Configure guardrails and content safety

### Key Concept

**A guardrail says which risk to check, where to check it, and what to do.**

It is a set of controls applied to a model deployment or agent. The older term is content filter.

**Guardrails are airport checks at several points, not one check at the door.**

![Four intervention points along a request: user input, tool call, tool response and output.](/content/skillup/ai103/images/ai103-1-12-intervention-points.svg)

### Real use

A recipe service reads web pages into its agent. The team turns on indirect attack checks for tool responses, because hidden instructions arrive that way.

### How it works

- Points are user input, tool call, tool response and output. Tool points and agent guardrails are preview.
- Actions are **annotate** (models) and **annotate and block** (models and agents).
- Harm categories are hate, sexual, violence and self-harm. **Low** blocks only high severity; **High** blocks the most.
- **Prompt Shields** covers user attacks (on by default) and document attacks (off by default).
- A prompt agent's own guardrail replaces the model's; without one it inherits the model's.
- For your own checks, the Content Safety API returns category severities. You decide what to do.
- Annotations report what was detected or filtered, so log them and tune from evidence.
- For document attacks in Chat Completions, mark document text with the documented delimiters.
- Each checking point adds roughly 50 to 100 milliseconds.

### Choose when

| Control | Choose it when | Trade-off |
|---|---|---|
| Stricter level | Vulnerable users | More false blocks |
| Annotate only | Measure before blocking (models) | Content still passes |
| Blocklist | Specific terms must never appear | You maintain it |
| Content Safety API | Moderate content outside a model call | Your code enforces it |

### How to do it

```python
result = client.analyze_text(AnalyzeTextOptions(text=review_text))
for item in result.categories_analysis:
    if item.severity >= 4:
        hold_for_review(review_text, item.category)
```

`client` is a `ContentSafetyClient`; the threshold and `hold_for_review` are your own policy.

### Exam Trap ⚠️

<div class="note-trap">The standalone Prompt Shields and Content Safety APIs report what they detect. They do not block anything for you.</div>

### Go deeper

- [Guardrails overview](https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview)
- [Create guardrails](https://learn.microsoft.com/en-us/azure/foundry/guardrails/how-to-create-guardrails)
- [Prompt Shields](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/content-filter-prompt-shields)

---

## 1.13 Apply evaluators and safety evaluations

### Key Concept

**Evaluators turn "seems fine" into scores with reasons you can compare.**

Use quality, agent and safety evaluators on a dataset before release, and red teaming to attack your own system.

**An evaluator is a marking scheme; red teaming is a fire drill with real smoke.**

### Real use

A driving school's agent books lessons. The team checks tool call accuracy and task adherence, then runs safety evaluators before offering it to teenagers.

### How it works

- Cloud evaluation: define data and evaluators, create the evaluation, run it, read results.
- Quality judges need a chat model deployment. **Risk and safety evaluators** use a hosted service and need none.
- Content harm severity runs 0 to 7, with pass at 3 or below by default.
- Agent evaluators include intent resolution, task adherence, task completion and tool call accuracy.
- Each result gives a score or label with a **reason**. This is the main explanation aid in these tools.
- The **AI Red Teaming Agent** reports attack success rate.
- Custom evaluators can be code-based or prompt-based.
- Build the test set from real questions, edge cases and hostile ones. Compare versions on the same set.
- Groundedness measures support from context, while response completeness compares with a known right answer.
- Red teaming can target model deployments and prompt or container agents.

### Choose when

| Question | Choose | Trade-off |
|---|---|---|
| Is it supported by sources? | Groundedness | Needs context |
| Did it use tools correctly? | Agent evaluators | Needs the full tool trace |
| Could it produce harm? | Safety evaluators | Region limits |
| Can it be broken? | Red teaming | Lower success rate is better |
| A house rule | Custom evaluator | You maintain it |

### How to do it

```json
{
  "type": "azure_ai_evaluator",
  "name": "adherence",
  "evaluator_name": "builtin.task_adherence",
  "initialization_parameters": { "deployment_name": "judge" },
  "data_mapping": {
    "query": "{{item.query}}",
    "response": "{{sample.output_items}}"
  }
}
```

### Exam Trap ⚠️

<div class="note-trap">For agent tool checks, map <code>sample.output_items</code>, which includes tool calls. <code>sample.output_text</code> holds only the final text.</div>

### Go deeper

- [Cloud evaluation](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation)
- [Safety evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/risk-safety-evaluators)
- [AI Red Teaming Agent](https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent)

---

## 1.14 Audit with traces, provenance, and approvals

### Key Concept

**Record what happened, show where output came from, and get a person's yes before risky actions.**

Traces record steps. Provenance marks or cites output. Approvals pause actions.

**Think of a flight: the recorder, the baggage tag and the captain's sign-off.**

![Approval flow: agent asks to call a tool, the app shows it, a person decides, the call runs or is refused, and the trace records it.](/content/skillup/ai103/images/ai103-1-14-approval-flow.svg)

### Real use

A council's grants agent can issue payments. Every payment call waits for an officer, and traces show what the agent saw first.

### How it works

- Tracing follows OpenTelemetry and stores data in Application Insights. Server-side traces cover prompt agents, hosted agents and workflows.
- Client-side tracing (preview) leaves message content off unless you turn it on. Traces can hold personal data.
- **Content Credentials** (C2PA) and watermarks mark supported image and audio output. Cited answers point to sources.
- MCP tools default to `require_approval="always"`. Agent Framework can require approval per tool.
- Toolboxes do not enforce that MCP approval setting.
- Turn on message content capture only where you may store it, such as development.
- Give auditors Log Analytics Reader. The portal shows traces for up to 90 days.
- Hosted agents can pause a long task for a person and resume it later.

### Choose when

| Need | Choose | Trade-off |
|---|---|---|
| Debug or audit a run | Traces | Storage and privacy care |
| Who called which model | Diagnostic logs | Less detail on agent steps |
| Show media was AI made | Content Credentials | Metadata can be stripped |
| Stop risky actions | Tool approval | A person must be available |
| Fixed sign-off step | Workflow human-in-the-loop | Gate sits at set points only |

### How to do it

```python
for item in response.output:
    if item.type == "mcp_approval_request":
        reply = McpApprovalResponse(
            type="mcp_approval_response",
            approve=officer_says_yes(item),
            approval_request_id=item.id)
```

Send `reply` back in the next request with `previous_response_id`. `officer_says_yes` is your own screen.

### Exam Trap ⚠️

<div class="note-trap">A missing watermark or credential does not prove a person made the content. Credentials also do not prove that content is true.</div>

### Go deeper

- [Set up tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup)
- [Provenance and disclosure](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/content-safety/provenance-disclosure)
- [MCP tool and approvals](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol)

---

## 1.15 Govern agent behavior and tool access

### Key Concept

**Instructions guide an agent; only enforced controls limit it.**

Limit which tools exist, which actions need approval and who may call the agent. Then enforce this across projects.

**Instructions are a polite notice; an allow list is a locked gate.**

![Two tool controls compared: Azure Policy checks saved definitions, the project allow list blocks calls at run time.](/content/skillup/ai103/images/ai103-1-15-tool-controls.svg)

### Real use

An energy supplier allows only file search and one approved MCP server in its customer project, whatever a developer adds.

### How it works

- `allowed_tools` on an MCP tool limits its server's tools. An empty list allows all.
- **Oversight**: approval for each call, or for chosen tools only, or none.
- **Task adherence** (preview) flags tool calls that do not fit the user's request.
- **Azure Policy** (preview) audits or denies saved agent and toolbox definitions with unapproved tools.
- A project **tool allow list** (preview) blocks calls at run time, including old versions.
- An AI gateway can apply central policy to MCP traffic. The wider area is **Microsoft Foundry governance**, formerly Foundry Control Plane.
- Approval lists can name tools: `{"always": [...]}` or `{"never": [...]}`.
- Toolbox endpoints do not block a call that needs approval, so your agent runtime must.
- Assigning the policy needs Owner or Resource Policy Contributor. Delete agent versions you no longer want used.

### Choose when

| Control | Choose it when | Trade-off |
|---|---|---|
| Instructions | Shaping tone and conduct | Not enforcement |
| `allowed_tools` | One agent, one server | Set per definition |
| Azure Policy | Stop bad configurations across scope | Does not inspect hosted code |
| Runtime allow list | Block use now | No audit mode |
| Approval | A person must own the action | Slower |

### How to do it

```json
{
  "properties": {
    "toolControls": {
      "defaultAction": "Deny",
      "allowedTools": [ { "type": "file_search" } ]
    }
  }
}
```

PATCH this to the project with a preview API version. It takes a few minutes to apply.

### Exam Trap ⚠️

<div class="note-trap">The policy checks what is saved; it does not stop an existing agent from calling a tool at run time. The allow list does that. Neither grants any permission.</div>

### Go deeper

- [Govern tools](https://learn.microsoft.com/en-us/azure/foundry/control-plane/govern-tools)
- [Foundry governance overview](https://learn.microsoft.com/en-us/azure/foundry/control-plane/overview)
- [Task adherence](https://learn.microsoft.com/en-us/azure/foundry/guardrails/task-adherence)

---

## Deep Dive

### 1. The connective narrative

Follow one solution from idea to audit. You choose a model (1.1) and the services around it (1.2). You decide how knowledge is indexed and what the agent remembers or does (1.3, 1.4). You place it all in a resource and projects (1.5), choose deployments (1.6) and automate releases (1.7). Then you run it: capacity and cost (1.8), quality (1.9) and the data behind it (1.10). Finally you protect and govern it: identity (1.11), guardrails (1.12), evaluation (1.13), records (1.14) and tool limits (1.15). Each later lesson checks a choice made earlier.

### 2. Worked scenario

A regional library builds an assistant for members. Two people disagree. Noor, the developer, wants one large model and web search. Sam, the data officer, wants member data kept in the EU.

They settle it step by step. Model router handles mixed questions, but Sam checks the model subset, because it controls which models may answer. Loan policies go into Foundry IQ, filled by an indexer. Web search stays off. The deployment is data zone standard, with the standard agent setup so conversations sit in the library's own accounts.

The agent can renew loans. Noor gives it a function tool, and Sam asks for approval before any fine is waived. The pipeline runs task adherence and safety evaluators before release. After launch, answers about opening hours drift. The indexer shows success, but warnings reveal a failed file. They fix the file, and scheduled evaluation confirms the scores recover.

### 3. Memory aid

**"Pick, Place, Pipe, Pace, Probe, Protect."**

Pick the model and services. Place them in projects and deployments. Pipe releases through CI/CD. Pace quota and cost. Probe quality, ingestion and safety. Protect with identity, guardrails, records and tool limits.

### 4. Exam strategy for this domain

- Read for the constraint first: region, latency, cost, privacy or freshness. It usually removes most options.
- Ask which layer is failing: role, network, quota, index or model.
- Prefer the least privilege and the simplest service that meets the need.
- Notice preview features. Do not assume they suit a strict production requirement.
- Separate detecting from blocking, and saving a setting from enforcing it at run time.

---

## Cheat Sheet 📋

| Lesson | Remember |
|---|---|
| 1.1 | Task first; SLM for narrow jobs; evaluate on your data |
| 1.2 | Prompt agent for config, hosted agent for code, Foundry IQ for knowledge |
| 1.3 | Push for freshness, pull for schedules; hybrid for classic RAG |
| 1.4 | Memory = user, knowledge = organisation, tools = action |
| 1.5 | Resource shares, project isolates; standard setup means your storage |
| 1.6 | Type sets location and billing; pin agent versions |
| 1.7 | OIDC sign-in, Foundry User, evaluation gate |
| 1.8 | 429: quota, burst or budget; budgets in Cost Management only alert |
| 1.9 | Metrics for health, evaluation for quality and drift |
| 1.10 | Success can hide failures; check warnings and counts |
| 1.11 | Managed identity; Owner has no data actions; inbound is not outbound |
| 1.12 | Risk, point, action; document attack check is off by default |
| 1.13 | Quality judges need a deployment; safety evaluators do not |
| 1.14 | Traces, credentials, approvals; toolboxes do not enforce approval |
| 1.15 | Policy checks saved settings; allow list blocks at run time |
