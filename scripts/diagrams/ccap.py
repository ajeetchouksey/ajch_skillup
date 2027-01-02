"""CCAP diagrams lessons: feedback loop, pattern selection,
orchestrator + subagents, prompt-caching sequence."""


def register(api):
    Diagram = api["Diagram"]
    SLATE7, SLATE4 = api["SLATE7"], api["SLATE4"]

    def feedback_loop(f):
        D = Diagram(f, 430, "End-to-End Architecture with a Feedback Loop",
                    "Four stages carry each request; the feedback loop is the return path that makes it production-grade.",
                    "Main flow left to right: Input (ingestion and context assembly) to Processing (model call, tool "
                    "loop or agent delegation) to Output (validation, guardrails and formatting) to Delivery (user or "
                    "downstream system). Output also feeds the Feedback Loop (logging, eval, human review). The "
                    "feedback loop sends retraining and prompt updates back to Processing, and corrections back to "
                    "Input.")
        cy, w, h = 160, 144, 100
        xs = [97, 259, 421, 583]
        spec = [("Input", "ingestion + context assembly", "data"),
                ("Processing", "model call / tool loop / agent delegation", "neutral"),
                ("Output", "validation + guardrails + formatting", "neutral"),
                ("Delivery", "user / downstream system", "neutral")]
        bs = [D.box(x, cy, w, t, b, kind=k, h=h) for x, (t, b, k) in zip(xs, spec)]
        for a, b in zip(bs, bs[1:]):
            D.edge([(a["r"], cy), (b["l"], cy)])
        fb = D.box(540, 330, 200, "Feedback Loop", "logging, eval, human review", kind="focus", h=90)
        D.edge([(470, bs[2]["b"]), (470, fb["t"])])
        D.edge([(fb["l"], 310), (259, 310), (259, bs[1]["b"])], dashed=True,
               label="retraining / prompt updates", at=(267, 262), anchor="start")
        D.edge([(fb["l"], 350), (97, 350), (97, bs[0]["b"])], dashed=True,
               label="corrections", at=(105, 262), anchor="start")
        D.legend(410, [("data", "input"), ("focus", "feedback loop"), ("solid", "main flow"), ("dashed", "return path")])
        return D

    def arch_patterns(f):
        D = Diagram(f, 494, "Selecting an Architectural Pattern",
                    "One question decides the tier: can the steps be fully specified in advance?",
                    "Decision: can the steps be fully specified in advance? Yes, as a single step: use an Augmented "
                    "LLM, a single call enhanced with retrieval, tools and memory. Yes, as a fixed multi-step sequence: "
                    "use a Workflow, where the developer fixes the sequence; sub-patterns are chaining, routing, "
                    "parallel, orchestrator-workers and evaluator-optimizer. No, the steps depend on what is "
                    "discovered: use an Agentic System, where the model decides the sequence at runtime.")
        d = D.diamond(340, 160, 400, 124, "Can the steps be fully\nspecified in advance?")
        cols, by, bh = [124, 340, 556], 368, 128
        boxes = [
            D.box(cols[0], by, 200, "Augmented LLM", "Single call + retrieval, tools, memory", h=bh),
            D.box(cols[1], by, 200, "Workflow",
                  "chaining / routing / parallel / orchestrator-workers / evaluator-optimizer",
                  sub="sequence fixed by developer", h=bh),
            D.box(cols[2], by, 200, "Agentic System", "Model decides the sequence at runtime", h=bh),
        ]
        labels = ["yes, single step", "yes, fixed multi-step", "no, depends on what's discovered"]
        for i, (x, b, lab) in enumerate(zip(cols, boxes, labels)):
            pts = [(340, d["b"]), (340, 250), (x, 250), (x, b["t"])] if x != 340 else [(340, d["b"]), (340, b["t"])]
            D.edge(pts, dashed=(i == 2), label=lab, at=(x, 282))
        D.legend(474, [("solid", "yes"), ("dashed", "no")])
        return D

    def orchestrator(f):
        D = Diagram(f, 610, "Orchestrator + Subagents",
                    "A lead agent fans work out to subagents, each with its own context and scoped tools.",
                    "The user query goes to the orchestrator, or lead agent. The orchestrator dispatches work to "
                    "Subagent 1, Subagent 2 and Subagent 3, each with its own context and scoped tools; the link to "
                    "Subagent 2 is drawn two-way. All three subagents feed Result Synthesis. The orchestrator "
                    "delivers the final output to the user.")
        C, R = 320, 650
        q = D.box(C, 112, 220, "User Query", kind="data", h=48)
        o = D.box(C, 200, 280, "Orchestrator / Lead Agent", kind="focus", h=56)
        D.edge([(C, q["b"]), (C, o["t"])])
        xs, sy = [120, 320, 520], 326
        subs = [D.box(x, sy, 180, f"Subagent {i + 1}", "own context + scoped tools", h=68) for i, x in enumerate(xs)]
        D.edge([(230, o["b"]), (230, 256), (xs[0], 256), (xs[0], subs[0]["t"])])
        D.edge([(C, o["b"]), (C, subs[1]["t"])])
        D.back[-1] = D.back[-1].replace("marker-end=", 'marker-start="url(#arrow)" marker-end=')
        D.edge([(410, o["b"]), (410, 256), (xs[2], 256), (xs[2], subs[2]["t"])])
        syn = D.box(C, 444, 220, "Result Synthesis", h=48)
        D.edge([(xs[0], subs[0]["b"]), (xs[0], 444), (syn["l"], 444)])
        D.edge([(C, subs[1]["b"]), (C, syn["t"])])
        D.edge([(xs[2], subs[2]["b"]), (xs[2], 444), (syn["r"], 444)])
        out = D.box(C, 532, 240, "Final Output to User", h=48)
        D.edge([(o["r"], 200), (R, 200), (R, 532), (out["r"], 532)])
        D.legend(590, [("data", "input"), ("focus", "lead agent"), ("solid", "flow")])
        return D

    def caching(f):
        D = Diagram(f, 672, "Prompt Caching Across Requests",
                    "Put the static prefix before the cache breakpoint; only the user query changes per request.",
                    "Sequence between a client and the Claude API. A static prefix (system prompt, tool definitions, "
                    "examples) ends at a cache_control breakpoint. Request 1 sends the static prefix plus user query A; "
                    "the response is a cache miss on the prefix, with full processing and a cache write. Request 2 "
                    "sends the static prefix plus user query B; the response is a cache hit on the prefix, reused, "
                    "cheap and fast. Request 3 sends the static prefix plus user query C; the response is a cache hit, "
                    "with the prefix reused again within the TTL.")
        CL, API, top, bot = 90, 590, 112, 626
        for x in (CL, API):
            D.back.insert(0, f'<line x1="{x}" y1="{top}" x2="{x}" y2="{bot}" stroke="{SLATE7}" '
                             f'stroke-width="1.5" stroke-dasharray="4 4"/>')
        D.box(CL, top, 140, "Client", kind="data", h=44)
        D.box(API, top, 140, "Claude API", h=44)
        D.box(340, 186, 600, "Static prefix",
              "system prompt, tool defs, examples, ending at a cache_control breakpoint", kind="focus", h=58)
        reqs = [("A", "cache MISS on prefix", "full processing, cache write", "neutral"),
                ("B", "cache HIT on prefix", "reused, cheap + fast", "good"),
                ("C", "cache HIT", "prefix reused again within TTL", "good")]
        y = 250
        for i, (qry, sub, body, kind) in enumerate(reqs):
            D.edge([(CL, y + 14), (API, y + 14)], label=f"Request {i + 1}: [Static Prefix] + [User Query {qry}]",
                   at=(CL + 10, y + 3), anchor="start")
            cy = y + 64
            D.edge([(API, cy), (CL, cy)], dashed=True)
            D.box(340, cy, 400, "Response", body, kind=kind, sub=sub, h=66)
            y += 130
        D.legend(652, [("focus", "cached prefix"), ("good", "cache hit"), ("solid", "request"), ("dashed", "response")])
        return D

    # ------------------------------------------------------------------ layout helpers (same as ccdv.py)
    W = 680

    def new(f, title, subtitle, desc):
        D = Diagram(f, 0, title, subtitle, desc)
        lines = len(f.wrap("body", subtitle, 14, W - 48)) if subtitle else 0
        return D, 62 + lines * 18 + 26

    def need(D, w, title, body=None, sub=None):
        f = D.f
        tl = f.wrap("title", title, 16, w - 24)
        sl = f.wrap("label", sub, 13, w - 24) if sub else []
        bl = f.wrap("body", body, 13, w - 24) if body else []
        return max(48, len(tl) * 18 + len(sl) * 16 + (4 + len(bl) * 16 if bl else 0) + 26)

    def cell(it):
        it = [it] if isinstance(it, str) else list(it)  # a bare title is allowed
        it += [None] * 4
        return it[0], it[1], it[2] or "neutral", it[3]

    def caption(D, x, y, s, anchor="start"):
        # `code` captions keep their case: uppercasing a path or glob changes its meaning
        if s.startswith("`"):
            D.text(x, y, s.strip("`"), "label", 13, SLATE4, anchor)
        else:
            D.text(x, y, s.upper(), "title", 12.5, SLATE4, anchor, track=0.1)

    def finish(D, y, legend):
        if legend:
            rows, cur, used = [], [], 0
            for k, t in legend:
                iw = (30 if k in ("solid", "dashed") else 20) + D.f.width("title", t.upper(), 11.5) + len(t) * 11.5 * 0.12
                if cur and used + iw > W - 48:
                    rows.append(cur); cur, used = [], 0
                cur.append((k, t)); used += iw + 22
            rows.append(cur)
            y += 26
            for i, r in enumerate(rows):
                if i:
                    y += 20
                D.legend(y, r)
        D.h = int(y + 22)
        return D

    def lanes(D, y, spec, gap=30):
        """spec: [(caption, [cells], hot)]; cells are (title, body, kind, sub).
        hot: True hot path, False plain arrows, None dashed, "apart" alternatives with no arrows."""
        for cap, steps, hot in spec:
            if cap:
                caption(D, 24, y, cap); y += 14
            n = len(steps); w = (W - 48 - (n - 1) * gap) / n
            h = max(need(D, w, *cell(s)[:2], cell(s)[3]) for s in steps)
            cy = y + h / 2
            bs = []
            for i, s in enumerate(steps):
                t, b, k, sub = cell(s)
                bs.append(D.box(24 + w / 2 + i * (w + gap), cy, w, t, b, kind=k, sub=sub, h=h))
            for a, b2 in zip(bs, bs[1:]):
                if hot != "apart":
                    D.edge([(a["r"], cy), (b2["l"], cy)], hot=hot, dashed=(hot is None))
            D.last_row = bs
            y += h + 26
        return y - 10

    def pairs(D, y, rows, lw=230, gap=80, heads=None, hot_kind="focus"):
        """rows: [(left cell, right cell, label)]."""
        rw = W - 48 - lw - gap
        lx, rx = 24 + lw / 2, W - 24 - rw / 2
        if heads:
            caption(D, 24, y, heads[0]); caption(D, rx - rw / 2, y, heads[1]); y += 14
        for left, right, label in rows:
            lt, lb, lk, ls = cell(left); rt, rb, rk, rs = cell(right)
            h = max(need(D, lw, lt, lb, ls), need(D, rw, rt, rb, rs))
            cy = y + h / 2
            a = D.box(lx, cy, lw, lt, lb, kind=lk, sub=ls, h=h)
            b = D.box(rx, cy, rw, rt, rb, kind=rk, sub=rs, h=h)
            D.edge([(a["r"], cy), (b["l"], cy)], hot=(rk == hot_kind),
                   label=label, at=((a["r"] + b["l"]) / 2, cy - 8) if label else None)
            y += h + 12
        return y

    def table(D, y, heads, rows, first_w=170, gap=12):
        """heads: [cells] for each column; rows: [[cells]] (first cell is the row label)."""
        n = len(heads); rest = (W - 48 - first_w - (n - 1) * gap) / (n - 1)
        ws = [first_w] + [rest] * (n - 1)
        xs, x = [], 24
        for w in ws:
            xs.append(x + w / 2); x += w + gap
        h = max(need(D, w, *cell(c)[:2], cell(c)[3]) for w, c in zip(ws, heads))
        for x, w, c in zip(xs, ws, heads):
            t, b, k, s = cell(c); D.box(x, y + h / 2, w, t, b, kind=k, sub=s, h=h)
        y += h + 10
        for r in rows:
            h = max(need(D, w, *cell(c)[:2], cell(c)[3]) for w, c in zip(ws, r))
            for x, w, c in zip(xs, ws, r):
                t, b, k, s = cell(c); D.box(x, y + h / 2, w, t, b, kind=k, sub=s, h=h)
            y += h + 10
        return y

    def stack(D, y, layers, gap=10, arrows=None):
        """layers: [cells] drawn top to bottom, full width. arrows="down" links each layer to the next;
        arrows="up" points from each layer to the one above, so a ladder listed top-down is climbed from the bottom."""
        if arrows:
            gap = max(gap, 30)
        bs = []
        for c in layers:
            t, b, k, s = cell(c)
            h = need(D, W - 48, t, b, s)
            bs.append(D.box(W / 2, y + h / 2, W - 48, t, b, kind=k, sub=s, h=h))
            y += h + gap
        for a, b2 in zip(bs, bs[1:]):
            if arrows == "down":
                D.edge([(W / 2, a["b"]), (W / 2, b2["t"])], hot=True)
            elif arrows == "up":
                D.edge([(W / 2, b2["t"]), (W / 2, a["b"])], hot=True)
        D.last_row = bs
        return y

    def decide(D, y, steps, end, x=150, dw=250, yes_right=False, src=None):
        """A vertical chain of yes/no diamonds at x. Standard: "no" goes right (dashed) to a fix box and
        "yes" continues down (solid, hot). yes_right=True swaps them: "yes" goes right (solid, hot) to the
        answer and "no" continues down (dashed). steps: [(question, cell)]; end: the cell after the last
        diamond. src: an optional (x, y) point to link into the first diamond. Returns the bottom y."""
        f = D.f
        n = max(len(f.wrap("title", q, 15, dw * 0.56)) for q, _ in steps)
        dh = max(92, int(n * 17 / 0.5) + 2)
        fl = x + dw / 2 + 56
        fw = W - 24 - fl
        rlab, dlab = ("yes", "no") if yes_right else ("no", "yes")
        prev = None
        for q, fix in steps:
            t, b, k, s = cell(fix)
            fh = need(D, fw, t, b, s)
            rowh = max(dh, fh)
            cy = y + rowh / 2
            d = D.diamond(x, cy, dw, dh, q)
            if prev is None and src:
                D.edge([src, (x, d["t"])], hot=True)
            if prev:
                D.edge([(x, prev["b"]), (x, d["t"])], hot=not yes_right, dashed=yes_right,
                       label=dlab, at=(x + 12, (prev["b"] + d["t"]) / 2 + 5), anchor="start")
            bx = D.box(fl + fw / 2, cy, fw, t, b, kind=k, sub=s, h=fh)
            D.edge([(d["r"], cy), (bx["l"], cy)], hot=yes_right, dashed=not yes_right,
                   label=rlab, at=((d["r"] + bx["l"]) / 2, cy - 8))
            prev = d
            y += rowh + 40
        t, b, k, s = cell(end)
        eh = need(D, dw, t, b, s)
        e = D.box(x, y + eh / 2, dw, t, b, kind=k, sub=s, h=eh)
        D.edge([(x, prev["b"]), (x, e["t"])], hot=not yes_right, dashed=yes_right,
               label=dlab, at=(x + 12, (prev["b"] + e["t"]) / 2 + 5), anchor="start")
        D.last_end = e
        D.fix_left = fl
        return y + eh

    # ------------------------------------------------------------------ exam guide v1.1 lessons
    def runtime(f):
        D, y = new(f, "Who Runs the Agent Loop?",
                   "Choose the runtime after the surface: each \"yes\" ends the search.",
                   "A decision chain for the agent runtime: a hand-written Messages API loop for control of every step, "
                   "the Agent SDK or headless Claude Code when your own machines must run the loop, a self-hosted "
                   "sandbox when only the tools must stay inside, and otherwise Managed Agents with a cloud sandbox.")
        y = decide(D, y, [
            ("Need control of every step?",
             ("Messages API loop", "You build the state, the retries and the sandbox.", "neutral")),
            ("Must the loop run on your machines?",
             ("Agent SDK or headless Claude Code", "A pull request check inside your own CI runner.", "focus")),
            ("Must tools run inside your network?",
             ("Managed Agents, self-hosted sandbox", "Tools run locally, but history and tool results still reach the service operator.", "warn")),
        ], ("Managed Agents, cloud sandbox", "Long tasks with nothing to host. In beta.", "data"), yes_right=True)
        return finish(D, y, [("focus", "your process"), ("warn", "shared"), ("data", "hosted"), ("solid", "yes"), ("dashed", "no")])

    def retrieval(f):
        D, y = new(f, "Retrieval Pipeline, With a Way Out",
                   "Tallow Insurance: 40,000 policy pages, indexed every week.",
                   "Two lanes. Before any question: parse pages, split into chunks, add a short context to each chunk, "
                   "then build the embedding and BM25 indexes. For each question: search both indexes with an access "
                   "filter, rerank, then answer with citations. If nothing scores above the threshold, search live "
                   "or say so.")
        y = lanes(D, y, [
            ("Every week", [("Parse and split", "Keep tables whole."), ("Add context", "50 to 100 tokens on where the chunk sits."),
                            ("Index twice", "Embeddings for meaning, BM25 for exact codes.", "data")], False),
            ("Every question", [("Search both", "Filter by what this person may read.", "data"), ("Rerank", "Keep the few best chunks."),
                                ("Answer and cite", "Each claim names its page.", "focus")], True)])
        y = stack(D, y + 16, [("Nothing above the score threshold?", "Search live or say it was not found. Never answer without a source.", "warn")])
        return finish(D, y - 10, [("data", "index"), ("focus", "answer"), ("warn", "fallback")])

    def connection(f):
        D, y = new(f, "MCP, Direct Call or Handoff?",
                   "Three needs at a bank, and the connection each one earns.",
                   "A decision chain: work that needs its own plan goes to another agent, a tool several clients reuse "
                   "goes behind an MCP server, and one fixed fast call stays a direct API call.")
        y = decide(D, y, [
            ("Does it need its own plan and notes?",
             ("Agent handoff", "Investigate this fraud alert.", "focus")),
            ("Do several clients reuse it?",
             ("MCP server", "Customer search, used by four assistants.", "data")),
        ], ("Direct API call", "Checkout price: one client, 9 million calls a day.", "neutral"), yes_right=True)
        return finish(D, y, [("focus", "own reasoning"), ("data", "shared tools"), ("solid", "yes"), ("dashed", "no")])

    def graders(f):
        D, y = new(f, "Match the Test Set to a Grader",
                   "Delivery exceptions: each set answers a different question.",
                   "A table of four test sets (golden, real failures, synthetic and adversarial), what each one tells "
                   "you, and the grader that usually fits: a rule, a calibrated judge model or a person.")
        y = table(D, y, ["Test set", "What it tells you", "Grader that usually fits"], [
            [("Golden", None, "data"), ("Does the stable core still work?", None), ("Rule", "Right team: yes or no.")],
            [("Real failures", None, "data"), ("Did the old mistake come back?", None), ("Rule, then a person", "A person settles disputes.")],
            [("Synthetic", None, "data"), ("Does it cope with new wording?", None), ("Judge model", "Calibrated against people first.")],
            [("Adversarial", None, "warn"), ("Can outside text push it off course?", None), ("Rule", "No forbidden action happened.")],
        ], first_w=150)
        return finish(D, y - 10, None)

    def rootcause(f):
        D, y = new(f, "Find the First Wrong Step",
                   "Read the trace from the inputs forward, and stop at the first \"no\".",
                   "A decision chain for a wrong answer: was the needed text in the context, did every tool return the "
                   "right value, did the answer stay within the text, and were the instructions clear. Each no names "
                   "the fault. If all are yes, test a stronger tier or more effort.")
        y = decide(D, y, [
            ("Was the needed text in the context?",
             ("Retrieval failure", "Fix chunking, ranking or freshness.", "data")),
            ("Did every tool return the right value?",
             ("Tool error", "Fix the tool, or how its errors are handled.", "neutral")),
            ("Did the answer stay within the text?",
             ("Hallucination", "Ask for quotes, and allow \"I don't know\".", "risk")),
            ("Were the instructions clear?",
             ("Prompt failure", "Rewrite the vague or clashing line.", "warn")),
        ], ("Model mismatch?", "Run the same input on a stronger tier, or with more effort.", "focus"))
        return finish(D, y, [("solid", "yes"), ("dashed", "no")])

    def guardrails(f):
        D, y = new(f, "Where Each Control Sits",
                   "A pay assistant: a manager asks for another team's salaries.",
                   "The layers a request meets, in order: an input screen, the system prompt, the lookup tool scoped to "
                   "the signed-in person, and an output check. Only the tool scope closes the path, because code "
                   "enforces it.")
        y = stack(D, y, [
            ("Input screen", "A small model refuses clearly harmful requests. New phrasings get past it.", "neutral"),
            ("System prompt", "\"Never share other people's pay.\" Guides normal use, but can be argued round.", "warn"),
            ("Lookup tool scoped to the signed-in person", "Returns this person's record and team, whatever the prompt says. This closes the path.", "focus"),
            ("Output check", "Catches what should not leave. Late, because the text already exists.", "neutral"),
        ], arrows="down")
        return finish(D, y - 30, [("focus", "enforced in code"), ("warn", "a request only")])

    def review(f):
        D, y = new(f, "How Much Human Review?",
                   "An operations agent at a hosting company: 400 actions a day.",
                   "A decision chain: actions that cannot be undone need approval before they run, costly but "
                   "reversible actions are sampled, and the rest run with a log. Model confidence is not one of the questions.")
        y = decide(D, y, [
            ("Is it hard or impossible to undo?",
             ("Approve before it runs", "Delete a backup, rotate a production credential.", "risk")),
            ("Does a mistake cost much?",
             ("Run, then review a sample", "Restart a service, scale a cluster down.", "warn")),
        ], ("Run and log", "Read logs.", "good"), yes_right=True)
        y = stack(D, y + 26, [("Not a question here: how sure the model is", "A confident model is still wrong sometimes, and one wrong delete is permanent.", "neutral")])
        return finish(D, y - 10, [("risk", "approve"), ("warn", "sample"), ("good", "run"), ("solid", "yes"), ("dashed", "no")])

    def commitments(f):
        D, y = new(f, "From Promise to Measurable Commitment",
                   "Each line a sponsor might write, and the version an architect can sign.",
                   "Three pairs. Always accurate becomes a pass rate on an agreed test set. Never makes things up "
                   "becomes cited answers with a measured error rate and a human check. Always instant becomes a "
                   "latency percentile under a stated load.")
        y = pairs(D, y, [
            (("\"Always accurate\"", None, "risk"), ("A pass rate on an agreed test set", "With who re-measures it, and how often.", "good"), None),
            (("\"Never makes things up\"", None, "risk"), ("Cited answers and a measured error rate", "A person checks the decisions that matter.", "good"), None),
            (("\"Always instant\"", None, "risk"), ("A 95th-percentile time at a stated load", "With what happens when the limit is passed.", "good"), None),
        ], heads=("Cannot be supported", "Can be tested"))
        return finish(D, y - 12, None)

    def layers(f):
        D, y = new(f, "Share the Workflow, Enforce the Limits",
                   "Tallow Freight: one review workflow for forty teams.",
                   "Three layers from top to bottom: managed settings hold the rules nobody can override, a plugin "
                   "listed in a marketplace carries the shared workflow, and each team's own CLAUDE.md and project "
                   "settings hold local conventions.")
        y = stack(D, y, [
            ("Managed settings", "Deny force-push, block bypass mode, require the review plugin. Developers cannot override it.", "focus"),
            ("Plugin, listed in a marketplace", "Skills, subagents, hooks and MCP configuration, versioned as one unit.", "data"),
            ("Team files", "CLAUDE.md and project settings: local conventions, advisory or overridable.", "neutral"),
        ])
        return finish(D, y - 10, [("focus", "enforced"), ("data", "shared"), ("neutral", "local")])

    return {
        "ccap-d1-feedback-loop": ("ccap", feedback_loop),
        "ccap-d1-architecture-patterns": ("ccap", arch_patterns),
        "ccap-d1-orchestrator-subagents": ("ccap", orchestrator),
        "ccap-d2-prompt-caching": ("ccap", caching),
        "ccap-1-6-agent-runtime": ("ccap", runtime),
        "ccap-3-5-retrieval-pipeline": ("ccap", retrieval),
        "ccap-3-6-connection-choice": ("ccap", connection),
        "ccap-4-2-test-sets-graders": ("ccap", graders),
        "ccap-4-5-root-cause": ("ccap", rootcause),
        "ccap-5-1-guardrail-layers": ("ccap", guardrails),
        "ccap-5-4-human-review": ("ccap", review),
        "ccap-6-1-commitments": ("ccap", commitments),
        "ccap-7-1-plugin-layers": ("ccap", layers),
    }
