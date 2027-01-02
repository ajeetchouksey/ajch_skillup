# D2: Implement generative AI and agentic solutions

> **Exam weight**: 30–35% · **Questions**: 62 in the bank

## Overview

This is the largest domain: call models from code, ground them, build agents with tools, then keep them safe and measurable.
Ask of every problem: is it about the model, the data it sees, the tools it can use, or how you watch it?

> 💡 **Human Angle**: A demo answers one friendly question. Production means knowing what happens on the thousandth odd one.

---

## 2.1 Deploy and call models from code

### Key Concept

**Your code calls a deployment name, and the Responses API is the usual way to call it.**

A deployment fixes the model, version, capacity type, content filter and rate limit. You pass its name as `model`. It need not match the catalogue name.

**A deployment is a named parking bay: you ask for the bay, not the make of car.**

### Real use

A logistics firm uses a large reasoning model for contract disputes, a small model for tagging emails and a code model for a developer helper. Three deployments, one client library.

### How it works

- The OpenAI v1 route ends `/openai/v1/` and needs no `api-version`.
- The Responses API keeps output as items and returns `output_text`, `status` and `usage`.
- Chain turns with `previous_response_id`. Responses are stored for 30 days by default.
- `stream=True` sends text as it is written. `background=True` suits long jobs that you poll.
- Image input goes in as an `input_image` part: a URL, a base64 data URI or a file id.

Without the right choice here you pay large-model prices for sorting tasks, or ask a small text model to read a photo.

### Choose when

| Model type | Choose it when | Trade-off |
|---|---|---|
| Large or reasoning model | Hard, many-step problems | Slower and costs more per call |
| Small model (for example Phi-4-mini) | Narrow, high-volume text tasks | Weaker reasoning; check tool support |
| Code model (for example gpt-5.3-codex) | Writing and changing code | Tuned for one job |
| Multimodal model | Input includes images or audio | Check limits per model |

Read the model card. Phi-4-mini-instruct and Phi-4-multimodal-instruct, for instance, do not support tool calling.

### How to do it

```python
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from openai import OpenAI

token = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")
client = OpenAI(base_url=project_endpoint + "/openai/v1", api_key=token)
response = client.responses.create(model="my-deployment", input="Summarise this delay notice.",
                                   max_output_tokens=500)
print(response.status, response.output_text)
```

### Exam Trap ⚠️

<div class="note-trap">A 404 often means a wrong endpoint or deployment name. If Responses says "Model not supported", call that model with Chat Completions instead.</div>

### Go deeper

- [Use the Responses API](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses)
- [Generate text responses with Foundry Models](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/generate-responses)
- [Endpoints for Foundry Models](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/endpoints)

---

## 2.2 Connect an application to a Foundry project

### Key Concept

**Point the project client at the project endpoint and sign in with Microsoft Entra ID.**

The Foundry SDK (`azure-ai-projects`) handles project things: agents, connections, deployments, datasets and tracing. It also hands you an OpenAI client for responses and evaluations.

**The project client is the front desk; the OpenAI client it gives you is the phone it hands over.**

![Which endpoint to use: agents and evaluations go to the project endpoint, embeddings to the resource OpenAI endpoint, Claude to the Anthropic endpoint.](/content/skillup/ai103/images/ai103-2-2-endpoints.svg)

### Real use

A housing association's repairs app runs on App Service. Its managed identity has the Foundry User role on the project, so no key sits in any setting file.

### How it works

- The project endpoint looks like `https://<resource>.services.ai.azure.com/api/projects/<project>`.
- `AIProjectClient` accepts Entra ID only. API keys work on the `/openai/v1` routes.
- The project endpoint does not currently route embedding requests. Use the resource endpoint for those.
- A **connection** stores how to reach another service, such as Azure AI Search, Storage or Application Insights. This is the "connectors" part of the skill.
- Foundry User can use connections. Adding one needs a role such as Foundry Project Manager.

Get this wrong and you see 404s from the wrong endpoint, or credential errors that work on a laptop and fail in the cloud.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Foundry SDK with project endpoint | Agents, evaluations, tracing, connections | Entra ID only |
| OpenAI SDK with resource endpoint | Plain model or embedding calls | No agents or evaluations |
| Foundry Tool SDK | Speech, language and similar services | A different endpoint and client per tool |

### How to do it

```python
# pip install "azure-ai-projects>=2.3.0" "openai>=3.0.0"
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project = AIProjectClient(endpoint=project_endpoint, credential=DefaultAzureCredential())
openai = project.get_openai_client()
response = openai.responses.create(model="gpt-5-mini", input="Hello")
search = project.connections.get("my-search-connection")
print(response.output_text, search.id)
```

### Exam Trap ⚠️

<div class="note-trap">An API key cannot be passed to <code>AIProjectClient</code>. For a deployed app, give a managed identity the right role instead of storing secrets.</div>

### Go deeper

- [Microsoft Foundry SDKs and endpoints](https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview)
- [Add a connection to your project](https://learn.microsoft.com/en-us/azure/foundry/how-to/connections-add)

---

## 2.3 Implement RAG in an application

### Key Concept

**RAG finds the relevant text first, then asks the model to answer from that text.**

Retrieval-augmented generation grounds answers in your own content without retraining anything. In the docs, Azure AI Search also appears as Foundry IQ (Azure AI Search).

**It is an open-book exam: the quality of the answer depends on finding the right page.**

![Classic RAG sends one hybrid query and then calls the model; agentic retrieval plans subqueries, searches in parallel and returns grounding with citations.](/content/skillup/ai103/images/ai103-2-3-rag.svg)

### Real use

A ferry operator's staff assistant answers from 3,000 pages of safety procedures and cites the section it used.

### How it works

- **Index**: split documents into chunks, embed them and store text plus vectors.
- **Retrieve**: a **hybrid** query runs keyword and vector search together and merges them with Reciprocal Rank Fusion.
- **Rerank**: the semantic ranker can reorder up to 50 results, so set `k` to 50 when you use it.
- **Generate**: send the chunks with the question and ask for citations and an "I don't know".
- Embed queries with the same model as the documents.

Skip hybrid search and exact codes such as a part number can be missed. Skip access filters and the assistant can quote files the user should never see.

### Choose when

| Approach | Choose it when | Trade-off |
|---|---|---|
| Classic RAG | You want speed and full control of one query | You write the orchestration |
| Agentic retrieval (knowledge base) | Complex or conversational questions, new agent builds | A model plans the search, which adds latency and cost |

### How to do it

```python
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

search = SearchClient(endpoint=endpoint, index_name="procedures", credential=credential)
vector = VectorizedQuery(vector=query_embedding, k_nearest_neighbors=50, fields="contentVector")
results = search.search(search_text=question, vector_queries=[vector],
                        select=["title", "content"], top=5)
context = "\n\n".join(r["content"] for r in results)
answer = openai.responses.create(model="gpt-5-mini",
    input=f"Answer only from this text:\n{context}\n\nQuestion: {question}")
```

### Exam Trap ⚠️

<div class="note-trap">Low hybrid scores such as 0.03 are normal with rank fusion and do not mean a poor match. Fix missing facts in retrieval, not by raising temperature.</div>

### Go deeper

- [RAG in Azure AI Search](https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview)
- [Create a hybrid query](https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query)

---

## 2.4 Design workflows and multistep pipelines

### Key Concept

**Use a workflow when you know the steps; use a model's judgement only inside them.**

A pipeline breaks a job into steps with clear inputs and outputs. Foundry's visual workflow builder was due to retire on 1 December 2026, so build with **Microsoft Agent Framework** workflows, or Azure Logic Apps for a visual, low-code flow.

**A workflow is a railway line with signals; an agent on its own is a taxi choosing the route.**

![A pipeline that reads a form with a model, checks it in code, looks up data and drafts a reply, with a person handling failed checks.](/content/skillup/ai103/images/ai103-2-4-pipeline.svg)

### Real use

An insurer reads a claim with a model, checks the policy dates in code, looks up past claims with a tool, then drafts a reply.

### How it works

- Agent Framework models a workflow as **executors** joined by **edges**.
- Edges can be direct, conditional, switch-case, fan-out or fan-in. In a switch-case group the first true case wins, so put the narrowest case first.
- `build()` checks that the types and connections fit.
- Execution runs in steps, with checkpoints between them, so a long job can resume.
- In a **tool-augmented flow**, the model asks for a tool, code runs it and the model continues. With reasoning models, send back the earlier reasoning and call items; `previous_response_id` is the easy way.

Put everything in one giant prompt and you cannot test a step, retry it or see which one failed.

### Choose when

| Design | Choose it when | Trade-off |
|---|---|---|
| Single model call | One transformation | No checks in between |
| Fixed pipeline | Steps are known and must be audited | Less flexible |
| Agent with tools | The route depends on what it finds | Harder to predict and test |
| Logic Apps | Mostly connectors and low code | Less control from Python |

### How to do it

```python
from agent_framework import WorkflowBuilder

builder = WorkflowBuilder(start_executor=reader)
builder.add_edge(reader, checker)
builder.add_edge(checker, drafter)
workflow = builder.build()

events = await workflow.run(claim_text)
print(events.get_outputs())
```

### Exam Trap ⚠️

<div class="note-trap">Do not choose Foundry visual workflows for a new design. Do not ask a model to do a check that a line of code can do exactly.</div>

### Go deeper

- [Workflows in Foundry and their replacements](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow)
- [Build and run Agent Framework workflows](https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/builder-and-execution)

---

## 2.5 Evaluate models and applications

### Key Concept

**Evaluators turn "it seems fine" into scores you can compare between versions.**

You give a dataset, choose evaluators and start a run. The official skill says "fabrications"; the evaluator for that is **Groundedness**.

**An evaluation is a marked mock exam with the same paper every time.**

![RAG evaluators compare different pairs: retrieval checks query and context, groundedness checks response and context, relevance checks response and query.](/content/skillup/ai103/images/ai103-2-5-evaluators.svg)

### Real use

A museum runs 200 visitor questions before each prompt change and blocks the release if groundedness falls.

### How it works

- Define the data shape and **testing criteria**, create the evaluation, then start a run and poll it.
- Data is JSONL or CSV. `{{item.field}}` maps a column to an evaluator input.
- To test a live model or agent, use `{{sample.output_text}}` for its answer.
- Model-judged quality evaluators need a judge deployment and score 1 to 5; 3 passes by default.
- Quality: coherence, fluency, relevance. Safety: violence, hate and unfairness, sexual, self-harm, protected material, indirect attack. Red teaming probes with attacks.

### Choose when

| You need to check | Use | Trade-off |
|---|---|---|
| Invented facts | Groundedness | Needs the retrieved context |
| Right search results | Retrieval, or Document Retrieval with labels | Labels take effort |
| Answers the question | Relevance | Not proof of correctness |
| Missing facts | Response Completeness (preview) | Needs ground truth |
| Harmful content | Risk and safety evaluators | Region limits apply |

### How to do it

```python
grounded = {"type": "azure_ai_evaluator", "name": "groundedness",
    "evaluator_name": "builtin.groundedness",
    "initialization_parameters": {"deployment_name": judge},
    "data_mapping": {"context": "{{item.context}}", "response": "{{item.response}}"}}

evaluation = openai.evals.create(name="release-check",
    data_source_config=data_source_config, testing_criteria=[grounded])
run = openai.evals.runs.create(eval_id=evaluation.id, name="v2",
    data_source={"type": "jsonl", "source": {"type": "file_id", "id": data_id}})
```

### Exam Trap ⚠️

<div class="note-trap">A fluent, relevant answer can still be invented. Only groundedness compares the answer with the source text.</div>

### Go deeper

- [RAG evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators)
- [Built-in evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/built-in-evaluators)
- [Evaluate datasets with the SDK](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-datasets)

---

## 2.6 Define agent roles, conversations, and tool schemas

### Key Concept

**An agent is a named, versioned bundle of model, instructions and tools.**

The instructions set the role, the goal and the limits. A **conversation** holds the history. A **tool schema** tells the model what it may ask for.

**Instructions are the job description, the conversation is the case file and tool schemas are the request forms.**

### Real use

A clinic's booking agent has one job: find and move appointments. Its instructions say it never gives medical advice and hands those questions to staff.

### How it works

- `create_version` saves the agent. You identify it by name and version, and the name cannot change.
- A **prompt agent** is configuration only. A **hosted agent** runs your own code in a container.
- Conversations persist messages, tool calls and tool outputs. `previous_response_id` is the lighter option. With `store=False`, your app carries the context.
- Basic setup keeps conversations in Microsoft-managed storage for 60 days. Standard setup uses your Cosmos DB, with a 60 day default you can change.
- A function schema has a name, a description and JSON Schema parameters. With `strict=True`, list every field in `required` and give an optional one the type `["string", "null"]`.

A vague description means the model never calls the tool. Missing required fields mean it calls with half the facts.

### Choose when

| Conversation tracking | Choose it when | Trade-off |
|---|---|---|
| Conversation object | Multi-turn work you return to | Stored by the service |
| `previous_response_id` | Simple chaining | You track the last id |
| Your own history with `store=False` | Nothing may be stored | You manage size and order |

### How to do it

```python
from azure.ai.projects.models import FunctionTool, PromptAgentDefinition

find = FunctionTool(name="find_slot", description="Find open clinic slots for a date.",
    parameters={"type": "object", "properties": {"date": {"type": "string"}},
                "required": ["date"], "additionalProperties": False}, strict=True)
agent = project.agents.create_version(agent_name="booking-agent",
    definition=PromptAgentDefinition(model="gpt-5-mini",
        instructions="Book appointments only. Send medical questions to staff.", tools=[find]))
openai = project.get_openai_client(agent_name=agent.name)
conversation = openai.conversations.create()
reply = openai.responses.create(conversation=conversation.id, input="Anything on Friday?")
```

### Exam Trap ⚠️

<div class="note-trap">The portal cannot add or change function definitions, so define them in code. Agents use the conversations and responses model; threads and runs belong to classic agents, which retire on 31 March 2027.</div>

### Go deeper

- [Agent runtime components](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/runtime-components)
- [Function calling for agents](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling)

---

## 2.7 Build agents with retrieval, functions, and memory

### Key Concept

**Retrieval gives an agent facts, functions let it act and memory lets it remember people.**

File search covers uploaded documents. Function calling runs your code. **Memory** (preview) keeps useful facts across sessions, while a conversation holds only one exchange.

**A conversation is your desk today; memory is the notebook you keep for next time.**

![The function calling loop: the model returns a call, your code runs it, you send the output with the same call id and the model answers.](/content/skillup/ai103/images/ai103-2-7-function-loop.svg)

### Real use

A gym chain's assistant searches class rules, books a place with a function and remembers that a member prefers mornings.

### How it works

- The model returns `function_call` items. **Your code** runs them; the service does not.
- Reply with `function_call_output` using the same `call_id`, all outputs in one request.
- Submit within 10 minutes of the run starting, or it expires.
- File search chunks and embeds files into a vector store: 800 tokens with 400 overlap by default. An agent can have one vector store.
- Memory extracts, consolidates and retrieves: user profile, chat summary and procedural memories. `scope` keeps users apart: `{{$userId}}` comes from the `x-memory-user-id` header, or else from the caller's own Entra identity. A back end that calls for many users must send the header.

Treat arguments as untrusted input. Never return secrets in a tool output, and confirm before changing data.

### Choose when

| Need | Use | Trade-off |
|---|---|---|
| Answers from a few uploaded files | File search | One vector store per agent |
| Act on a live system | Function calling | You host and secure the code |
| Remember preferences | Memory (preview) | Risk of poisoned memories; no VNet support |
| Curated company knowledge | A knowledge base (Foundry IQ) | A separate service to run |

### How to do it

```python
from azure.ai.projects.models import MemorySearchPreviewTool
from openai.types.responses.response_input_param import FunctionCallOutput

memory = MemorySearchPreviewTool(memory_store_name="members", scope="{{$userId}}", update_delay=300)

outputs = [FunctionCallOutput(type="function_call_output", call_id=item.call_id,
                              output=json.dumps(book_class(**json.loads(item.arguments))))
           for item in response.output if item.type == "function_call"]
response = openai.responses.create(input=outputs, conversation=conversation.id)
```

### Exam Trap ⚠️

<div class="note-trap">Declaring a function does not run it. For recall across separate sessions, reusing one conversation is not the same as memory.</div>

### Go deeper

- [File search tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search)
- [What is memory?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory)
- [Create and use memory](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/memory-usage)

---

## 2.8 Integrate agent tools

### Key Concept

**Choose the tool by where the capability already lives, then give it the least access.**

Agents can search indexes, call APIs, reach MCP servers, read complex files and run your functions.

**Tools are keys on a ring: hand over only the ones this job needs.**

![A decision path for tools: uploaded files use file search, an index uses the AI Search tool, an API uses OpenAPI, an MCP server uses the MCP tool, else a function.](/content/skillup/ai103/images/ai103-2-8-tool-choice.svg)

### Real use

A wholesaler's agent searches the product index, checks stock through an OpenAPI description of the warehouse API and reads supplier PDFs with Content Understanding.

### How it works

- **Azure AI Search tool**: a project connection plus one index. The default query type is `vector_semantic_hybrid` and `top_k` is 5.
- **Knowledge stores**: a Foundry IQ knowledge base connects as an MCP tool, `knowledge_base_retrieve`.
- **OpenAPI tool**: OpenAPI 3.0 or 3.1; each operation needs an `operationId`. For managed identity, use a project connection. The older inline `managed_identity` setting stops being supported on 8 January 2027.
- **MCP tool**: leave `allowed_tools` empty and every tool is available. A non-streaming call times out after 100 seconds.
- **Content understanding**: analyzers turn documents, images, audio and video into markdown or fields with confidence scores.
- A **toolbox** offers several tools through one MCP endpoint. Function tools cannot go in it.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Direct tool on one agent | One agent, few tools | Repeated setup elsewhere |
| Toolbox | Many agents share tools and credentials | Your runtime must enforce approvals |
| Knowledge base | Several sources, complex questions | More moving parts than one index |

### How to do it

```python
from azure.ai.projects.models import (AISearchIndexResource, AzureAISearchTool,
    AzureAISearchToolResource, MCPTool)

search = AzureAISearchTool(azure_ai_search=AzureAISearchToolResource(indexes=[
    AISearchIndexResource(project_connection_id=connection.id, index_name="products")]))
orders = MCPTool(server_label="orders", server_url="https://example.com/mcp",
                 allowed_tools=["get_order"], require_approval="always",
                 project_connection_id="orders-connection")
```

### Exam Trap ⚠️

<div class="note-trap">The Azure AI Search tool targets one index only. A private setup needs keyless authentication with the project managed identity, not an API key.</div>

### Go deeper

- [Azure AI Search tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/ai-search)
- [OpenAPI tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/openapi)
- [Toolbox overview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)

---

## 2.9 Orchestrate multi-agent solutions

### Key Concept

**Add a second agent only when one agent cannot do the job well, then pick who decides next.**

Agent Framework has five ready patterns. **A2A** lets one agent call another across services.

**Patterns are meeting styles: a relay, a panel, a referral, a round table or a chair.**

![Five orchestration patterns compared by who decides the next step: a fixed order, all at once, the current agent, a shared chat or a manager.](/content/skillup/ai103/images/ai103-2-9-patterns.svg)

### Real use

A travel company triages messages to a refunds agent or a rebooking agent with **handoff**, because only the specialist should finish the case.

### How it works

- **Sequential** passes work along. **Concurrent** runs agents in parallel and combines results.
- **Handoff** transfers control with no central orchestrator. Using an agent as a tool differs: the main agent keeps control and gets the answer back.
- In handoff, agents share messages but not tool calls or tool results.
- **Group chat** shares one conversation. **Magentic** has a manager that plans and assigns, with round and stall limits.
- The **A2A** tool (GA for protocol 1.0) connects to a remote agent. The classic Connected Agents tool is not in the new Agent Service.

More agents mean more tokens, more latency and more places to fail. Without limits a manager can circle for a long time.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| One agent with tools | One domain, few tools | Instructions can grow muddled |
| Agent Framework pattern | Agents live in your app | You host and monitor it |
| A2A tool | Another team owns a remote agent | Network hop; treat its card as untrusted |

### How to do it

```python
from agent_framework.orchestrations import HandoffBuilder

workflow = (
    HandoffBuilder(name="travel", participants=[triage, refunds, rebooking])
    .with_start_agent(triage)
    .add_handoff(triage, [refunds, rebooking])
    .build()
)
events = await workflow.run("My train was cancelled.")
```

### Exam Trap ⚠️

<div class="note-trap">Handoff moves ownership of the task; agent-as-tool does not. Handoff is interactive by default, so expect it to ask the user for more input.</div>

### Go deeper

- [Orchestrations](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/)
- [Handoff orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [A2A tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)

---

## 2.10 Build autonomous workflows with approvals and safeguards

### Key Concept

**Let the agent act alone on reversible work and make a person approve the rest.**

Safeguards come in layers: tool approval, loop limits, guardrails and plain permissions.

**Autonomy is a learner's licence: the wider the road, the more you need someone in the passenger seat.**

![Four points where a guardrail can check an agent turn: user input, tool call, tool response and output.](/content/skillup/ai103/images/ai103-2-10-intervention.svg)

### Real use

An agent drafts supplier payments all night. Each payment waits for a finance officer to approve it in the morning.

### How it works

- MCP tools default to `require_approval="always"`. You get an `mcp_approval_request` and answer with `mcp_approval_response`.
- In Agent Framework, mark a tool `approval_mode="always_require"`, or pause a step with `ctx.request_info`. Checkpoints keep pending requests.
- A **guardrail** is a set of controls: a risk, where to check and what to do. For agents the action is annotate and block. Agent guardrails are in preview.
- Tool call and tool response checks work only for supported tools, such as Azure AI Search, OpenAPI and Azure Functions.
- **Prompt Shields** catch user attacks (on by default) and hidden instructions in documents (off by default).
- **Task adherence** (preview) flags tool actions that do not match what the user asked for.

A guardrail does not decide who is allowed to do something. Use roles, managed identity and approvals for that.

### Choose when

| Control | Choose it when | Trade-off |
|---|---|---|
| Approval | Money, deletion, messages sent outside | Slower; needs a person |
| Guardrail | Harmful or injected content | Adds latency; can flag wrongly |
| Least privilege | Always | Setup effort |
| Iteration and token limits | Any autonomous loop | May stop before finishing |

### How to do it

```python
from openai.types.responses.response_input_param import McpApprovalResponse

answers = [McpApprovalResponse(type="mcp_approval_response",
                               approve=officer_agrees(item.name, item.arguments),
                               approval_request_id=item.id)
           for item in response.output if item.type == "mcp_approval_request"]
response = openai.responses.create(input=answers, conversation=conversation.id)
```

### Exam Trap ⚠️

<div class="note-trap">"Tell the agent in its instructions to ask first" is not an approval control. The prompt agent's own guardrail overrides the one on its model.</div>

### Go deeper

- [Guardrails overview](https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview)
- [Intervention points](https://learn.microsoft.com/en-us/azure/foundry/guardrails/intervention-points)
- [Human in the loop in workflows](https://learn.microsoft.com/en-us/agent-framework/workflows/human-in-the-loop)

---

## 2.11 Monitor and evaluate deployed agents

### Key Concept

**Watch health and quality separately: a run can succeed and still give a bad answer.**

The agent's **Monitor** tab shows tokens, latency, run success rate and evaluation scores from Application Insights.

**Success rate is the delivery receipt; evaluation tells you whether the right parcel arrived.**

![Agents are evaluated before release on a dataset, on a schedule over traces or fixed queries, and continuously on live responses.](/content/skillup/ai103/images/ai103-2-11-evaluation-times.svg)

### Real use

A library's enquiry agent shows steady success, but tool call accuracy drops after a catalogue API change.

### How it works

- Connect Application Insights first. Log queries need Log Analytics Reader.
- **Continuous evaluation** scores responses as they complete, capped at 100 runs an hour by default.
- **Scheduled evaluation** scores recent traces or a fixed query set on a timer.
- **Agent evaluators** include intent resolution, task completion and task adherence (all three preview), plus tool selection, tool input accuracy and tool call success.
- For **error analysis**, open the failing trace, find the step, then group failures. **Cluster analysis** (preview) does the grouping.

### Choose when

| Method | Choose it when | Trade-off |
|---|---|---|
| Continuous | You need early warning on live traffic | Judge model cost |
| Scheduled, fixed queries | You want to spot drift | Only covers your queries |
| Cluster analysis (preview) | Many failures to sort | The result is not saved |
| Alerts (preview) | Someone must act quickly | Thresholds need tuning |

### How to do it

```python
from azure.ai.projects.models import (ContinuousEvaluationRuleAction, EvaluationRule,
    EvaluationRuleEventType, EvaluationRuleFilter)

project.evaluation_rules.create_or_update(id="enquiry-live",
    evaluation_rule=EvaluationRule(
        action=ContinuousEvaluationRuleAction(eval_id=evaluation.id, max_hourly_runs=50),
        event_type=EvaluationRuleEventType.RESPONSE_COMPLETED,
        filter=EvaluationRuleFilter(agent_name="enquiry-agent"),
        enabled=True))
```

### Exam Trap ⚠️

<div class="note-trap">Continuous evaluation needs the project managed identity to hold Foundry User. A high run success rate says nothing about whether answers were correct.</div>

### Go deeper

- [Agent monitoring dashboard](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)
- [Continuous and scheduled evaluation](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Cluster analysis](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cluster-analysis)

---

## 2.12 Tune prompts and model parameters

### Key Concept

**Fix the instructions and the context before you touch the parameters.**

Good prompts state the task, limits and output shape. Which settings you can change depends on the model.

**Parameters are the volume knob; they cannot change which song is playing.**

### Real use

A recruiter's tool extracts skills from CVs. A JSON schema and a low temperature on a non-reasoning model make the output steady enough to load into a database.

### How it works

- For non-reasoning models: put clear instructions first, separate content with clear markers, add examples, break the task down and give an "out" such as "not found".
- **Temperature** runs from 0 to 2. Higher is more varied. `top_p` also controls randomness; change one, not both.
- **Reasoning models** generally reject `temperature`, `top_p` and the penalty settings. Use `reasoning_effort` instead; allowed values differ by model.
- Give reasoning models a goal, constraints and an output format, not a script of steps.
- **Structured outputs** force a JSON Schema: `text.format` in Responses, `response_format` in Chat Completions.

Without a schema, code that parses replies breaks on the day the model adds a friendly sentence.

### Choose when

| Change | Choose it when | Trade-off |
|---|---|---|
| Clearer instructions and examples | Wrong style or scope | More input tokens |
| Lower temperature | Varied wording hurts (non-reasoning) | Less variety |
| Higher reasoning effort | Hard problems fail (reasoning) | Slower, more tokens |
| Structured outputs | Code reads the reply | Only part of JSON Schema works |
| Grounding | Facts are wrong | Needs retrieval |

### How to do it

```python
from pydantic import BaseModel

class Candidate(BaseModel):
    name: str
    skills: list[str]

response = openai.responses.parse(
    model="gpt-5-mini",
    input=f"Extract the candidate details:\n{cv_text}",
    text_format=Candidate,
)
print(response.output_parsed)
```

### Exam Trap ⚠️

<div class="note-trap">Lowering temperature on a reasoning model is not an option; it is not supported. In strict schemas every field is required and <code>additionalProperties</code> is false.</div>

### Go deeper

- [Prompt engineering techniques](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/prompt-engineering)
- [Reasoning models](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning)
- [Structured outputs](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs)

---

## 2.13 Add reflection and self-critique

### Key Concept

**Self-critique checks a draft against written criteria, inside a loop with a firm limit.**

A second pass, by the same model or a judge, finds gaps and feeds them back.

**It is proofreading with a checklist, not reading it again and hoping.**

![A bounded critique loop: return a passing draft, hand over to a person at the limit, otherwise revise with feedback.](/content/skillup/ai103/images/ai103-2-13-critique-loop.svg)

### Real use

A charity drafts grant reports. A judge checks that every funder question is answered and each figure has a source.

### How it works

- Agent Framework **agent looping** (experimental) reruns an agent until a condition is met. A judge client can decide, and its reasoning goes back as feedback.
- A writer and reviewer in a sequence or group chat do a similar job.
- Reasoning models think using hidden **reasoning tokens**, billed as output. Ask for a **reasoning summary** if you need insight.
- Do not try to pull out the raw chain of thought. It is unsupported and may breach the use policy.
- So evaluate **chain of thought** by its results: groundedness, task adherence (preview) and tool call accuracy. "Think step by step" prompting is for non-reasoning models.

Each loop adds cost and delay. A judge can also be wrong, so measure whether the loop helps.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Code check | The rule is exact (length, format, totals) | Cannot judge meaning |
| Judge loop | Quality needs judgement | Extra model calls |
| More reasoning effort | The first answer reasons poorly | Slower single call |
| Human review | High stakes | Slowest |

### How to do it

```python
from agent_framework import Agent, AgentLoopMiddleware

loop = AgentLoopMiddleware.with_judge(
    judge_client,
    criteria=["Answer every funder question.", "Give a source for each figure."],
    max_iterations=3,
)
writer = Agent(client=client, middleware=[loop])
```

### Exam Trap ⚠️

<div class="note-trap">An unbounded loop is a bug: set a maximum. A response with status <code>incomplete</code> may have spent its whole token cap on reasoning and shown nothing.</div>

### Go deeper

- [Agent looping](https://learn.microsoft.com/en-us/agent-framework/agents/looping)
- [Reasoning models](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning)

---

## 2.14 Trace tokens, latency, and safety signals

### Key Concept

**A trace breaks one request into timed steps, so you fix the slow or risky one.**

Foundry uses OpenTelemetry and stores traces in Application Insights.

**Metrics say the journey was late; the trace shows which junction held you up.**

![An invented trace of one 6.1 second request where a tool call takes 3.8 seconds and is the bottleneck.](/content/skillup/ai103/images/ai103-2-14-trace.svg)

### Real use

A parcel firm's agent feels slow. The trace shows the stock lookup takes most of the time, not the model.

### How it works

- Connect Application Insights and **server-side tracing** starts for prompt and hosted agents, with no code change.
- **Client-side tracing** (preview) adds your own code's spans.
- **Tokens**: `usage` gives input, cached, output and reasoning token counts.
- **Latency**: compare span durations for retrieval, model and tool calls.
- **Safety signals**: `content_filters` on responses and guardrail results showing `detected` and `filtered`.
- Message content is **not** recorded by default in client-side traces. It can hold personal data.

### Choose when

| View | Choose it when | Trade-off |
|---|---|---|
| Traces | Debugging one request | Too detailed for trends |
| Monitor tab | Trends for one agent | Not a step-by-step view |
| Client-side spans | Your own logic matters | Preview; setup in code |
| Content recording | Debugging in development | Privacy risk |

### How to do it

```python
import os
os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"
from azure.ai.projects.telemetry import AIProjectInstrumentor
from azure.monitor.opentelemetry import configure_azure_monitor

conn = project.telemetry.get_application_insights_connection_string()
configure_azure_monitor(connection_string=conn)
AIProjectInstrumentor().instrument()
openai = project.get_openai_client()   # get the client after instrumenting
```

### Exam Trap ⚠️

<div class="note-trap">Set the experimental variable before <code>instrument()</code> or no spans appear. <code>@trace_function</code> records parameters and return values even when content recording is off.</div>

### Go deeper

- [Set up tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-client-side)

---

## 2.15 Orchestrate models, flows, and rules

### Key Concept

**Let rules settle what is certain and give models only what needs judgement.**

A hybrid design puts code or a rules engine beside one or more models. **Model router** picks a model for each request.

**Rules are the ticket barrier; the model is the member of staff for unusual cases.**

![Requests go to code when a rule settles them, to an agent or workflow when steps are needed, and otherwise to a model router.](/content/skillup/ai103/images/ai103-2-15-routing.svg)

### Real use

A council checks parking permit eligibility with fixed rules. Only written appeals go to a model.

### How it works

- Agent Framework **conditional** and **switch-case** edges route on predicates in your code. The first true case wins; the default catches the rest. A predicate that raises an error fails the workflow.
- **Model router**: call your own deployment, or `model="auto"` (preview) with no deployment. `response.model` names who answered.
- Deploy your own router for production rate limits, a routing mode, a model subset or your own content filter.
- A model can classify, then code decides what happens next.

Send a legal threshold to a model and two identical cases can get different answers.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Rules in code | Policy must be exact and auditable | Brittle for open text |
| Fixed model per step | Behaviour must stay comparable | You choose and update it |
| Model router | Mixed difficulty, cost matters | The answering model varies |
| Classifier then switch-case | Text must be sorted into known paths | Classification can be wrong |

### How to do it

```python
from agent_framework import Case, Default, WorkflowBuilder

builder = WorkflowBuilder(start_executor=check_rules)
builder.add_switch_case_edge_group(check_rules, [
    Case(condition=lambda r: r.outcome == "eligible", target=issue_permit),
    Case(condition=lambda r: r.outcome == "refused", target=send_refusal),
    Default(target=model_review),
])
workflow = builder.build()
```

### Exam Trap ⚠️

<div class="note-trap">Model router chooses a model; it does not enforce business rules or run your steps. Log <code>response.model</code> so you can explain results.</div>

### Go deeper

- [Model router quickstart](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/model-router)
- [Workflow edges](https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/edges)

---

## Deep Dive

### 1. The connective narrative

Think of one request travelling through a system. Your app signs in to a project and calls a deployment. The model knows nothing about your business, so retrieval hands it the right text. Answering is not always enough, so you give it tools, and it becomes an agent with a role, a conversation and perhaps memory. One agent may not be enough, so a workflow or an orchestration pattern divides the job.

Then trust has to be earned. Rules handle what must be exact. Approvals stop costly actions. Guardrails look for harmful or injected content. Evaluators say whether answers are good, traces say where time and tokens went, and what you learn feeds back into prompts, tools and model choice.

### 2. Worked scenario

A water utility wants an assistant that answers billing questions and can arrange a payment plan. Policy answers come from a search index through hybrid retrieval. The account lookup is a function, so the app can check who is asking before returning data. Arranging a plan changes an account, so it waits for the customer to confirm and for staff approval above a set amount. That amount is checked in code, not by the model. Before launch the team scores a test set for groundedness, relevance and tool call accuracy. After launch, continuous evaluation samples live replies. When complaints rise, the traces show the right tool being called with the wrong account period, so they fix the schema description and rerun the same dataset.

### 3. Memory aid

**C-G-A-S-W**: **Call** (deployment and endpoint), **Ground** (RAG), **Act** (tools), **Safeguard** (rules, approval, guardrails), **Watch** (evaluate and trace).

### 4. Exam strategy for this domain

- Find the failing part first: wrong facts point to retrieval or grounding, wrong action to tools or instructions, slowness to traces.
- Prefer the built-in feature that matches over custom code, and plain code over a model for exact rules.
- Watch for preview features when the scenario demands production support.
- Be wary of answers using threads and runs, prompt flow or `azure-ai-inference`: these are retired or retiring.
- For access questions, think Entra ID, managed identity and the least role.

## Cheat Sheet 📋

| Lesson | Remember |
|---|---|
| 2.1 | `model` is the deployment name; Responses API first |
| 2.2 | Project endpoint and Entra ID; embeddings use the resource endpoint |
| 2.3 | Hybrid plus reranking; agentic retrieval plans subqueries |
| 2.4 | Agent Framework or Logic Apps, not visual workflows |
| 2.5 | Groundedness catches invented facts |
| 2.6 | Name, version, instructions, conversation, strict schema |
| 2.7 | Your code runs functions; memory is preview |
| 2.8 | One index per search tool; limit MCP `allowed_tools` |
| 2.9 | Handoff moves control; agent-as-tool keeps it |
| 2.10 | Approval for risky actions; guardrails are not permissions |
| 2.11 | Success rate is health, evaluators are quality |
| 2.12 | No temperature on reasoning models |
| 2.13 | Bound every loop; no raw chain of thought |
| 2.14 | Server-side tracing first; content off by default |
| 2.15 | Rules for certainty, router for mixed difficulty |
