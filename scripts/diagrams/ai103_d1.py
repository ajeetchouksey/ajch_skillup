"""AI-103 domain 1: plan and manage an Azure AI solution."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
from layouts import layouts


def register(api):
    L = layouts(api)

    def t1_1(f):
        D, y = L.new(f, "Which model for the task?", "Ask in this order",
                     "Decision chain. If a ready-made Foundry Tool does the job, use it. Else if the task is narrow and high volume, use a small model. Else if prompts vary widely in difficulty, use model router. Otherwise deploy one capable model that fits the inputs.")
        y = L.decide(D, y, [
            ("A known service job?", ("Foundry Tool", "Speech, translation, document reading.", "good")),
            ("Narrow and high volume?", ("Small language model", "Sorting, extraction, short answers.", "good")),
            ("Prompts vary widely?", ("Model router", "One deployment picks a model per prompt.", "good")),
        ], ("One capable model", "Multimodal if input has images.", "focus"), yes_right=True)
        return L.finish(D, y, [("good", "pick"), ("solid", "yes"), ("dashed", "no")])

    def t1_3(f):
        D, y = L.new(f, "Into the index and out again", "Two separate decisions",
                     "Content enters one search index by push from your code or by an indexer pulling from a source. It leaves by a classic hybrid query or by agentic retrieval.")
        y = L.converge(D, y, [
            ("Push", "Your code uploads documents.", "data"),
            ("Pull", "An indexer reads a source on a schedule.", "data"),
        ], ("Search index", "Text fields, vector fields and source links.", "focus"))
        y += 36
        L.caption(D, 24, y, "Then choose how to read it")
        y = L.lanes(D, y + 14, [(None, [
            ("Classic hybrid query", "One request: keyword plus vector. Your code orchestrates.", "neutral"),
            ("Agentic retrieval", "A model plans subqueries and returns citations.", "neutral"),
        ], "apart")])
        return L.finish(D, y, [("data", "way in"), ("focus", "the index")])

    def t1_5(f):
        D, y = L.new(f, "What sits where", "Standard agent setup",
                     "A Foundry resource holds shared models, networking and security, and contains isolated projects with agents, files and evaluations. Your own storage, database, search and key vault are separate resources connected to it.")
        y = L.nest(D, y, [
            ("Foundry resource", "Model deployments, networking, security", "data"),
            ("Project", "Agents, files, evaluations: isolated from other projects", "focus"),
        ])
        y += 44
        L.caption(D, 24, y, "Separate resources, each with its own access rules")
        y = L.lanes(D, y + 14, [(None, [
            ("Storage", "Files.", "neutral"),
            ("Cosmos DB", "Conversations.", "neutral"),
            ("AI Search", "Vector stores.", "neutral"),
            ("Key Vault", "Secrets and keys.", "neutral"),
        ], "apart")], gap=14)
        return L.finish(D, y, [("data", "shared"), ("focus", "isolated")])

    def t1_6(f):
        D, y = L.new(f, "Which deployment type?", "A first pass; check model and region support",
                     "Decision chain. Work that can wait goes to batch. Steady latency-sensitive load goes to provisioned throughput. Processing that must stay in a zone or geography goes to data zone or regional standard. Otherwise use global standard.")
        y = L.decide(D, y, [
            ("Can it wait up to a day?", ("Batch", "Half price, 24 hour target.", "good")),
            ("Steady, low latency load?", ("Provisioned", "Reserved capacity. Global, zone or regional.", "good")),
            ("Processing location limit?", ("Data Zone or Standard", "A zone, or the Azure geography.", "good")),
        ], ("Global Standard", "The usual starting point.", "focus"), yes_right=True)
        return L.finish(D, y, [("good", "pick"), ("solid", "yes"), ("dashed", "no")])

    def t1_7(f):
        D, y = L.new(f, "An agent release pipeline", "Run on merge to the main branch",
                     "The pipeline signs in with a federated identity, deploys the agent, runs a smoke call, runs evaluation, and passes or fails at a quality gate.")
        y = L.stack(D, y, [
            ("1. Sign in", "Federated identity (OIDC). No client secret.", "neutral"),
            ("2. Deploy", "A new agent version in the test project.", "neutral"),
            ("3. Smoke call", "Does it answer at all?", "neutral"),
            ("4. Evaluate", "Quality, agent and safety evaluators.", "data"),
            ("5. Quality gate", "A score below the threshold stops the release.", "focus"),
        ], arrows="down")
        return L.finish(D, y, [("data", "measure"), ("focus", "decide")])

    def t1_8(f):
        D, y = L.new(f, "You got a 429", "Find the cause before retrying",
                     "Decision chain. If the header says the budget is exceeded, change the budget. Else if steady traffic exceeds the limit, raise or rebalance quota or add capacity. Otherwise back off and retry after the stated wait.")
        y = L.decide(D, y, [
            ("Budget exceeded header?", ("Cost control block", "Change the budget. Retrying will not help.", "risk")),
            ("Steady load over limit?", ("Add headroom", "Rebalance or raise quota, or provisioned capacity.", "warn")),
        ], ("Back off and retry", "Wait as long as retry-after-ms says.", "focus"), yes_right=True)
        return L.finish(D, y, [("risk", "blocked"), ("warn", "capacity"), ("solid", "yes"), ("dashed", "no")])

    def t1_10(f):
        D, y = L.new(f, "Wrong or missing answer?", "Check the data path in order",
                     "First check indexer runs for errors and warnings, then index statistics and query metrics, then whether retrieval ranks the right results.")
        y = L.stack(D, y, [
            ("1. Did it arrive?", "Indexer history: errors and warnings, even on success.", "data"),
            ("2. Is it there and reachable?", "Document count, storage, latency, throttled queries.", "data"),
            ("3. Is the right thing ranked first?", "Retrieval or Document Retrieval evaluator.", "focus"),
        ], arrows="down")
        return L.finish(D, y, [("data", "pipeline check"), ("focus", "relevance check")])

    def t1_11(f):
        D, y = L.new(f, "Four roles to tell apart", "Give the smallest one that works",
                     "Table of Foundry roles. Agent Consumer can only use agents. Foundry User can build but not manage models or assign roles. Project Manager can build, manage projects and assign Foundry User. Account Owner manages resources and models but cannot build or use agents.")
        y = L.table(D, y, [("Role", None, "data"), ("Can", None, "data"), ("Cannot", None, "data")], [
            ["Agent Consumer", ("Call agents", None, "good"), "Build or list agents"],
            ["Foundry User", ("Build and use", None, "good"), "Manage models or assign roles"],
            ["Project Manager", ("Build, manage projects, assign Foundry User", None, "good"), "Assign other roles"],
            ["Account Owner", ("Manage resources and models", None, "good"), "Build or use agents"],
        ], first_w=180)
        return L.finish(D, y, [("good", "allowed"), ("neutral", "limit")])

    def t1_12(f):
        D, y = L.new(f, "Where a guardrail can check", "One request through an agent",
                     "Four intervention points in order: user input, tool call, tool response and output. The two tool points apply to agents and are in preview.")
        y = L.stack(D, y, [
            ("User input", "The prompt, before the model acts.", "neutral"),
            ("Tool call (preview)", "What the agent is about to send to a tool.", "warn"),
            ("Tool response (preview)", "What came back, which may hide instructions.", "warn"),
            ("Output", "The reply, before the user sees it.", "neutral"),
        ], arrows="down")
        return L.finish(D, y, [("neutral", "models and agents"), ("warn", "agents only, preview")])

    def t1_14(f):
        D, y = L.new(f, "Approval before action", "An MCP tool call with approval required",
                     "The agent asks to call a tool, the app shows the tool and arguments, a person decides, and the call either runs or is refused. Traces record the run.")
        y = L.stack(D, y, [
            ("Agent asks", "Response holds an approval request.", "neutral"),
            ("App shows it", "Tool name and arguments.", "neutral"),
            ("Person decides", "Approve or refuse.", "focus"),
            ("App replies", "Approval response; the tool runs only if approved.", "neutral"),
        ], arrows="down")
        y += 20
        y = L.lanes(D, y, [(None, [("Trace in Application Insights", "Keeps the steps for later audit.", "data")], "apart")])
        return L.finish(D, y, [("focus", "human gate"), ("data", "record")])

    def t1_15(f):
        D, y = L.new(f, "Two tool controls", "Both in preview, used for different things",
                     "Azure Policy checks saved agent and toolbox definitions when they are created or updated. The project tool allow list blocks tool calls at run time, including existing versions.")
        y = L.table(D, y, [("Question", None, "data"), ("Azure Policy", None, "data"), ("Project allow list", None, "data")], [
            ["When does it act?", "On create or update", ("On every run", None, "good")],
            ["Older agent versions?", "Not stopped at run time", ("Blocked too", None, "good")],
            ["Can it only report?", ("Yes, audit mode", None, "good"), "No, it blocks"],
        ], first_w=190)
        return L.finish(D, y, [("good", "strength"), ("neutral", "behaviour")])

    return {
        "ai103-1-1-model-choice": ("ai103", t1_1),
        "ai103-1-3-retrieval-paths": ("ai103", t1_3),
        "ai103-1-5-infrastructure": ("ai103", t1_5),
        "ai103-1-6-deployment-type": ("ai103", t1_6),
        "ai103-1-7-pipeline": ("ai103", t1_7),
        "ai103-1-8-handle-429": ("ai103", t1_8),
        "ai103-1-10-three-checks": ("ai103", t1_10),
        "ai103-1-11-roles": ("ai103", t1_11),
        "ai103-1-12-intervention-points": ("ai103", t1_12),
        "ai103-1-14-approval-flow": ("ai103", t1_14),
        "ai103-1-15-tool-controls": ("ai103", t1_15),
    }
