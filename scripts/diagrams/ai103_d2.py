"""AI-103 domain 2: generative apps, agents and optimisation."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
from layouts import layouts


def register(api):
    L = layouts(api)

    def endpoints(f):
        D, y = L.new(f, "Which endpoint does the call go to?", "One Foundry resource, several doors",
                     "Agents, responses and evaluations use the project endpoint. Embeddings use the resource OpenAI endpoint. "
                     "Claude through the Anthropic SDK uses the anthropic endpoint. Speech, language and other tools use their own endpoints.")
        y = L.pairs(D, y, [
            (("Agents, evals, tracing",), ("Project endpoint", ".services.ai.azure.com/api/projects/<name>", "focus"), ""),
            (("Embeddings",), ("Resource OpenAI endpoint", ".openai.azure.com/openai/v1", "data"), ""),
            (("Claude, Anthropic SDK",), ("Anthropic endpoint", ".services.ai.azure.com/anthropic", "data"), ""),
            (("Speech, language and more",), ("Tool endpoint", "Each Foundry Tool has its own.", "data"), ""),
        ], lw=230, gap=60, heads=["You want", "Point the client at"])
        return L.finish(D, y, [("focus", "project features"), ("data", "resource level")])

    def rag(f):
        D, y = L.new(f, "Two ways to ground an answer", "RAG over your own content in Azure AI Search",
                     "Classic RAG: the app sends one hybrid query, gets ranked chunks and calls the model. Agentic retrieval: "
                     "a knowledge base uses a model to split the question into subqueries, runs them in parallel, reranks and returns grounding with citations.")
        y = L.lanes(D, y, [
            ("Classic RAG", [("Question", "From the user.", "neutral"), ("One query", "Keyword and vector.", "data"), ("Ranked chunks", "Your code picks.", "data"), ("Model", "Answers from them.", "good")], True),
            ("Agentic retrieval", [("Question", "With chat history.", "neutral"), ("Query plan", "A model splits it.", "focus"), ("Parallel search", "Then reranking.", "data"), ("Grounding", "With citations.", "good")], True),
        ])
        return L.finish(D, y, [("data", "search"), ("focus", "model-planned"), ("good", "output")])

    def pipeline(f):
        D, y = L.new(f, "A multistep pipeline", "Each step has one job and a typed output",
                     "A claim form is read by a model, checked by plain code, enriched by a tool call and then drafted as a reply. "
                     "If the check fails, the item goes to a person.")
        y = L.lanes(D, y, [
            ("Main path", [("Read", "Model fills a schema.", "data"), ("Check", "Plain code, no model.", "focus"), ("Look up", "Tool call.", "data"), ("Draft", "Model writes.", "good")], True),
            ("If the check fails", [("Person", "Reviews the item.", "warn"), ("Resume", "From a checkpoint.", "neutral")], None),
        ])
        return L.finish(D, y, [("focus", "deterministic gate"), ("warn", "human step")])

    def evaluators(f):
        D, y = L.new(f, "What each RAG evaluator compares", "Pick the one that matches the failure",
                     "Retrieval compares query with context. Groundedness compares response with context. Relevance compares response with query. "
                     "Response completeness compares response with ground truth.")
        y = L.table(D, y, [("Evaluator",), ("Compares",), ("A low score means",)], [
            [("Retrieval",), ("Query and context",), ("Search found the wrong text", None, "warn")],
            [("Groundedness",), ("Response and context",), ("The model made things up", None, "risk")],
            [("Relevance",), ("Response and query",), ("It missed the question", None, "warn")],
            [("Completeness",), ("Response and ground truth",), ("Facts were left out", None, "warn")],
        ], first_w=160)
        return L.finish(D, y, [("risk", "fabrication"), ("warn", "quality gap")])

    def loop(f):
        D, y = L.new(f, "The function calling loop", "The model asks, your code does the work",
                     "The model returns a function call with a name, arguments and call id. The application validates and runs it, "
                     "returns a function call output with the same call id, and the model writes the answer.")
        y = L.stack(D, y, [
            ("Model returns function_call", "Name, JSON arguments and a call_id.", "data"),
            ("Your code checks and runs it", "Validate arguments. Use least privilege.", "focus"),
            ("You send function_call_output", "Same call_id. Submit before the 10 minute limit.", "data"),
            ("Model writes the answer", "Or asks for another call.", "good"),
        ], arrows="down")
        return L.finish(D, y, [("focus", "runs in your app")])

    def tools(f):
        D, y = L.new(f, "Which tool fits?", "Start from where the capability lives",
                     "Files you upload use file search. An existing Azure AI Search index uses the Azure AI Search tool. A REST API with an OpenAPI "
                     "description uses the OpenAPI tool. A server that speaks MCP uses the MCP tool. Code in your own app uses function calling.")
        y = L.decide(D, y, [
            ("Just some uploaded files?", ("File search", "Vector store, managed for you.", "good")),
            ("An AI Search index?", ("Azure AI Search tool", "One index per tool.", "good")),
            ("A REST API with a spec?", ("OpenAPI tool", "Needs operationId.", "good")),
            ("An MCP server?", ("MCP tool", "Limit it with allowed_tools.", "good")),
        ], ("Function calling", "Your app runs it.", "focus"), yes_right=True)
        return L.finish(D, y, [("solid", "yes"), ("dashed", "no")])

    def patterns(f):
        D, y = L.new(f, "Five orchestration patterns", "Who decides what happens next?",
                     "Sequential follows a fixed order. Concurrent runs agents in parallel and combines results. Handoff lets an agent pass control. "
                     "Group chat shares one conversation. Magentic has a manager agent plan and assign.")
        y = L.table(D, y, [("Pattern",), ("Who decides next",), ("Fits",)], [
            [("Sequential",), ("The order you set",), ("Draft, then review",)],
            [("Concurrent",), ("All run at once",), ("Independent opinions",)],
            [("Handoff",), ("The current agent",), ("Triage to a specialist",)],
            [("Group chat",), ("A shared chat, in turns",), ("Refining together",)],
            [("Magentic",), ("A manager agent", None, "focus"), ("Open-ended tasks",)],
        ], first_w=150)
        return L.finish(D, y, [("focus", "plans as it goes")])

    def guard(f):
        D, y = L.new(f, "Four intervention points", "Where a guardrail can look during one agent turn",
                     "User input is checked before the model. A tool call is checked before it runs. A tool response is checked before the agent reads it. "
                     "Output is checked before the user sees it. The two tool points are in preview.")
        y = L.stack(D, y, [
            ("1. User input", "Jailbreak attempts stop here.", "data"),
            ("2. Tool call (preview)", "Blocked calls never run.", "warn"),
            ("3. Tool response (preview)", "Hidden instructions in returned text.", "warn"),
            ("4. Output", "Last check before the user.", "data"),
        ], arrows="down")
        return L.finish(D, y, [("warn", "agents only, supported tools")])

    def monitor(f):
        D, y = L.new(f, "Three times to evaluate an agent", "The same evaluators, different data",
                     "Before release you score a test dataset. On a timer you score recent traces or fixed queries. "
                     "Continuously you score a sample of live responses as they complete.")
        y = L.lanes(D, y, [
            ("Before release", [("Test dataset", "Known questions.", "data"), ("Evaluators", "Pass or fail gate.", "focus"), ("Ship or fix", "Your decision.", "good")], True),
            ("On a schedule", [("Timer", "Hourly or daily.", "data"), ("Traces or queries", "Catch drift.", "neutral"), ("Monitor tab", "Trend over time.", "good")], True),
            ("Continuous", [("Response ends", "Live traffic.", "data"), ("Rule runs", "Capped per hour.", "neutral"), ("Monitor tab", "Early warning.", "good")], True),
        ])
        return L.finish(D, y, [("data", "what is scored"), ("good", "where you look")])

    def reflect(f):
        D, y = L.new(f, "A bounded self-critique loop", "Draft, judge, revise, and know when to stop",
                     "A judge checks the draft against written criteria. If it passes, return it. If the round limit is reached, send it to a person. "
                     "Otherwise revise with the feedback and judge again.")
        y = L.decide(D, y, [
            ("Draft passes the criteria?", ("Return it", "Log the rounds used.", "good")),
            ("Round or token limit hit?", ("Hand to a person", "With the last feedback.", "warn")),
        ], ("Revise and judge again", "Feed the feedback in.", "focus"), yes_right=True)
        return L.finish(D, y, [("solid", "yes"), ("dashed", "no")])

    def trace(f):
        D, y = L.new(f, "Reading one slow request", "An invented example trace: 6.1 seconds in total",
                     "Spans show a retrieval call of 0.4 seconds, a first model call of 1.2 seconds, a tool call of 3.8 seconds and a second model "
                     "call of 0.7 seconds. The tool is the bottleneck, not the model.")
        y = L.stack(D, y, [
            ("Search knowledge: 0.4 s", "Retrieval span.", "data"),
            ("Model call 1: 1.2 s", "1,900 input tokens, 90 output.", "data"),
            ("Tool: get_stock: 3.8 s", "The slow step. Fix this first.", "focus"),
            ("Model call 2: 0.7 s", "2,300 input tokens, 210 output.", "data"),
        ], arrows="down")
        return L.finish(D, y, [("focus", "bottleneck"), ("data", "other spans")])

    def route(f):
        D, y = L.new(f, "Rules first, models second", "Send each request to the cheapest thing that can do it",
                     "If a fixed rule settles the request, code answers it. If it needs several steps or actions, an agent or workflow handles it. "
                     "Otherwise a model router picks a model.")
        y = L.decide(D, y, [
            ("Does a fixed rule settle it?", ("Rules engine or code", "Same input, same result.", "good")),
            ("Needs steps or actions?", ("Agent or workflow", "With approvals.", "warn")),
        ], ("Model router", "Picks the model.", "focus"), yes_right=True)
        return L.finish(D, y, [("solid", "yes"), ("dashed", "no")])

    return {
        "ai103-2-2-endpoints": ("ai103", endpoints),
        "ai103-2-3-rag": ("ai103", rag),
        "ai103-2-4-pipeline": ("ai103", pipeline),
        "ai103-2-5-evaluators": ("ai103", evaluators),
        "ai103-2-7-function-loop": ("ai103", loop),
        "ai103-2-8-tool-choice": ("ai103", tools),
        "ai103-2-9-patterns": ("ai103", patterns),
        "ai103-2-10-intervention": ("ai103", guard),
        "ai103-2-11-evaluation-times": ("ai103", monitor),
        "ai103-2-13-critique-loop": ("ai103", reflect),
        "ai103-2-14-trace": ("ai103", trace),
        "ai103-2-15-routing": ("ai103", route),
    }
