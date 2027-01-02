"""AI-103 domain 5 lesson diagrams: search, ingestion and document extraction."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
from layouts import layouts


def register(api):
    L = layouts(api)

    def d1(f):
        D, y = L.new(f, "Getting content into an index", "Push and pull, and where audio and video fit",
                     "Three routes. Documents and images in a supported source: an indexer pulls and enriches them. "
                     "Audio and video: Content Understanding turns them into text first, then your code pushes it. "
                     "Data from anywhere as JSON: your code pushes it.")
        y = L.lanes(D, y, [
            ("Pull: documents and images", [("Data source", "Blob and others.", "data"), ("Indexer + skillset", "Crack, enrich, chunk.", "focus"),
                                            ("Search index", "Ready to query.", "good")], True),
            ("Push: audio and video", [("Media files", "Calls, clips.", "data"), ("Content Understanding", "Transcript and summary.", "neutral"),
                                       ("Your code", "Uploads JSON to the index.", "good")], True),
        ])
        return L.finish(D, y, [("solid", "content flows on")])

    def d2(f):
        D, y = L.new(f, "A semantic hybrid query", "Two searches, one merged list, then a second ranking pass",
                     "A keyword query and a vector query run in parallel. Reciprocal Rank Fusion merges them. "
                     "The semantic ranker then re-orders up to 50 of the merged results.")
        y = L.converge(D, y, [("Keyword query", "BM25 on text fields.", "data"), ("Vector query", "Nearest neighbours, k = 50.", "data")],
                       ("Reciprocal Rank Fusion", "One merged list.", "neutral"))
        D.edge([(340, y), (340, y + 30)], hot=True)
        y = L.stack(D, y + 30, [("Semantic ranker", "Re-orders up to 50 results. Adds captions.", "focus"),
                                ("Top results", "Sent to the model as grounding.", "good")], arrows="down")
        return L.finish(D, y, [("solid", "ranked results flow on")])

    def d4(f):
        D, y = L.new(f, "OCR ingestion for RAG", "A scanned PDF becomes searchable chunks",
                     "Five stages from top to bottom. The indexer extracts images. The OCR skill reads them. "
                     "Text Merge puts the words back in place. Text Split and an embedding skill make vector chunks. "
                     "Index projections write one search document per chunk.")
        y = L.stack(D, y, [
            ("Indexer: imageAction", "Pulls page images into normalized_images.", "data"),
            ("OCR skill", "Reads printed and handwritten text.", "neutral"),
            ("Text Merge skill", "Puts image text back into the page text.", "neutral"),
            ("Text Split + embedding", "Chunks, each with a vector.", "neutral"),
            ("Index projections", "One search document per chunk.", "focus"),
        ], arrows="down")
        return L.finish(D, y, [])

    def d5(f):
        D, y = L.new(f, "Three ways to connect retrieval", "Who decides what to search for, and how much is managed",
                     "A table. Your code querying the index gives full control. The agent search tool is quick but uses one index. "
                     "A knowledge base plans queries across several sources and serves agents over MCP.")
        y = L.table(D, y, [("Route", None, "data"), ("Good for", None, "data"), ("Limit", None, "data")], [
            [("Your code", "SearchClient."), ("Fixed workflows", "You choose when to search.", "good"), ("You build the prompt.",)],
            [("AI Search tool", "Agent tool."), ("One index", "Quick to add.", "good"), ("One index only.",)],
            [("Knowledge base", "MCP or retrieve."), ("Many sources", "Plans sub-queries.", "focus"), ("MCP connection is preview.",)],
        ], first_w=150)
        return L.finish(D, y, [])

    def d6(f):
        D, y = L.new(f, "Pick the extraction tool", "Start with what the document is and what you need from it",
                     "A chain of questions. Only text and layout: Content Understanding read or layout. "
                     "Standard form such as an invoice: a Document Intelligence prebuilt model. "
                     "Fixed layout with labelled samples: a Document Intelligence custom model. "
                     "Otherwise: a Content Understanding custom analyzer.")
        y = L.decide(D, y, [
            ("Only text and layout?", ("CU read or layout", "OCR, tables, selection marks.", "good")),
            ("Standard form, e.g. invoice?", ("DI prebuilt model", "Purpose-trained.", "good")),
            ("Fixed layout, labelled samples?", ("DI custom model", "As few as 5 samples.", "good")),
        ], ("CU custom analyzer", "Describe fields. No labels to start.", "focus"), yes_right=True)
        return L.finish(D, y, [("solid", "yes"), ("dashed", "no")])

    return {
        "ai103-5-1-push-and-pull": ("ai103", d1),
        "ai103-5-2-semantic-hybrid": ("ai103", d2),
        "ai103-5-4-ocr-pipeline": ("ai103", d4),
        "ai103-5-5-connect-retrieval": ("ai103", d5),
        "ai103-5-6-pick-tool": ("ai103", d6),
    }
