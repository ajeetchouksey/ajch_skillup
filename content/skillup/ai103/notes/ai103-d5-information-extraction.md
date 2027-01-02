# D5: Implement information extraction solutions

> **Exam weight**: 10–15% · **Questions**: 26 in the bank

## Overview

This domain is about turning files into things a model can use: searchable chunks, clean markdown and named fields.
Lessons 5.1 to 5.5 build retrieval and grounding. Lessons 5.6 and 5.7 extract content from documents and media.
Current docs call Azure AI Search **Foundry IQ (Azure AI Search)**. It is the same search service.

---

## 5.1 Ingest and index documents, images, audio, and video

### Key Concept

**Pull with an indexer when Azure can crawl the source; push with code when you prepare the content yourself.**

A search index only answers from what you load into it. Documents and images can be cracked open during indexing. Audio and video need to become text first.

**An indexer is a postal round that calls at your door; pushing is dropping the parcel at the counter yourself.**

![Documents are pulled by an indexer with a skillset, while audio and video are analysed by Content Understanding and pushed by your code.](/content/skillup/ai103/images/ai103-5-1-push-and-pull.svg)

### Real use

A housing association indexes tenancy PDFs from Blob Storage with an indexer. Its recorded repair calls go through an audio analyzer, and a small job pushes each transcript and summary into the index.

### How it works

- One indexer has one data source and one target index. It can run on a schedule, at most every five minutes.
- The stages are document cracking, field mappings, skillset, then output field mappings. Image extraction is off until you set it.
- Deleted files stay in the index unless you set up deletion detection, with soft delete or a metadata marker.
- Blob Storage has built-in change detection. Databases such as Azure SQL and Cosmos DB need it configured.
- The blob indexer fills only the metadata fields your index defines. Others are dropped without an error.
- Push batches hold up to 1,000 documents or 16 MB. `mergeOrUpload` is the usual choice for updates.
- Multimodal search can **verbalise** images (a model describes them, so answers can cite the text) or embed them directly (good for "looks like this").
- `prebuilt-audioSearch` and `prebuilt-videoSearch` give transcripts and summaries you can index. Video is sampled at about one frame per second, and only speech is transcribed.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Indexer (pull) | Supported source, you need skills | Runs on a schedule, not instantly |
| Push API | Any source, or near-instant updates | You own connections, retries and batching |
| Analyzer, then push | Audio or video | Extra step and model cost |

### How to do it

```json
{
  "name": "tenancy-indexer",
  "dataSourceName": "tenancy-blobs",
  "targetIndexName": "tenancy",
  "parameters": { "configuration": {
    "indexedFileNameExtensions": ".pdf,.docx",
    "dataToExtract": "contentAndMetadata",
    "parsingMode": "default"
  } }
}
```

Create the index first. For keyless access, give the search service's managed identity **Storage Blob Data Reader**.

### Exam Trap ⚠️

<div class="note-trap">By default a blob indexer stops on a file type it cannot read, such as audio. Exclude those extensions, or set <code>failOnUnsupportedContentType</code> to false.</div>

### Go deeper

- [Data import: push and pull](https://learn.microsoft.com/en-us/azure/search/search-what-is-data-import)
- [Index data from Blob Storage](https://learn.microsoft.com/en-us/azure/search/search-how-to-index-azure-blob-storage)
- [Multimodal search](https://learn.microsoft.com/en-us/azure/search/multimodal-search-overview)

---

## 5.2 Configure semantic, hybrid, and vector search

### Key Concept

**Keyword search finds exact words, vector search finds meaning, and hybrid search does both at once.**

Hybrid results are merged with Reciprocal Rank Fusion (RRF). Semantic ranking is a second pass that re-orders the best matches by reading them.

**Hybrid search is two librarians comparing lists; the semantic ranker is an editor who reads the shortlist.**

![A keyword query and a vector query merge with Reciprocal Rank Fusion, then the semantic ranker re-orders the top results.](/content/skillup/ai103/images/ai103-5-2-semantic-hybrid.svg)

### Real use

A bike parts shop gets queries like "BB30" and "creaking when I pedal". The part code needs keywords. The symptom needs vectors. Hybrid handles both.

### How it works

- A vector field is a `Collection(Edm.Single)` with a dimension count and a vector profile. The profile names the algorithm, usually HNSW.
- The query vector must come from the same embedding model as the stored vectors. A **vectorizer** on the index can embed query text for you.
- `k` is the number of vector neighbours. `top` is the number of results returned.
- A **semantic configuration** names one title field, content fields and keyword fields. They must be searchable and retrievable strings. You can add it without rebuilding the index.
- The semantic ranker takes up to 50 results and scores them 0 to 4. Captions and answers are copied from your text, not written.
- Filters run before the vector search by default (`preFilter`). `postFilter` can leave you with fewer than `k`.
- RRF scores look tiny. That is normal.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Keyword | Exact codes and names | Misses different wording |
| Vector | Questions phrased any way | Weak on rare exact terms |
| Hybrid | General grounding | Two fields to maintain |
| Hybrid + semantic | Best order matters | Billed premium feature, more latency |

### How to do it

```python
from azure.search.documents.models import VectorizedQuery

vq = VectorizedQuery(vector=query_vector,
    k_nearest_neighbors=50, fields="chunk_vector")
results = client.search(
    search_text=question,          # keyword half
    vector_queries=[vq],           # vector half
    query_type="semantic",
    semantic_configuration_name="cfg",
    top=5)
```

Querying needs **Search Index Data Reader**. Loading documents needs **Search Index Data Contributor**.

### Exam Trap ⚠️

<div class="note-trap">With semantic ranking, keep <code>k</code> at 50 even if you only want five results. A small <code>k</code> starves the ranker.</div>

### Go deeper

- [Hybrid queries](https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query)
- [Semantic ranker](https://learn.microsoft.com/en-us/azure/search/semantic-search-overview)
- [Configure semantic ranker](https://learn.microsoft.com/en-us/azure/search/semantic-how-to-configure)

---

## 5.3 Enrich content with built-in and custom skills

### Key Concept

**A skillset is a chain of steps the indexer runs to turn raw content into searchable fields.**

Built-in skills cover common jobs such as OCR, entities and translation. A custom skill calls your own endpoint for anything else.

**A skillset is an assembly line: each station adds something to the same item.**

### Real use

A seed merchant adds language detection and PII detection to supplier emails. A custom skill then looks up each product name in the merchant's own catalogue and adds the stock code.

### How it works

- Skills read and write paths in an enriched document tree, such as `/document/content`. The `context` sets how often a skill runs.
- Built-in skills backed by Foundry Tools are pretrained. You cannot train them. Beyond a small daily allowance, attach a billable Foundry resource.
- For layout, the **Content Understanding skill** extracts and chunks in one step, returning markdown sections and optional image descriptions. It is the recommended choice for new skillsets over the Document Layout skill.
- A **custom Web API skill** needs an HTTPS endpoint. The request and response are a `values` array, matched by `recordId`, and each reply record carries `data`, `errors` and `warnings`.
- Its timeout is 30 seconds by default and 230 at most. It retries twice on 429, 502 and 503.
- Outputs reach the index only through **output field mappings** (or index projections, for chunks).

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Built-in skill | Standard language or image task | Fixed behaviour |
| Content Understanding skill | Tables and layout for RAG | Uses your model deployments when describing images |
| GenAI Prompt skill | Your own prompt per item | A model call every time |
| Custom Web API skill | Your logic or data | You host and secure it |

### How to do it

```json
{
  "@odata.type": "#Microsoft.Skills.Custom.WebApiSkill",
  "uri": "https://contoso.example/api/stock-code",
  "authResourceId": "api://<app-id>",
  "context": "/document",
  "timeout": "PT60S",
  "inputs": [ { "name": "text", "source": "/document/content" } ],
  "outputs": [ { "name": "stockCodes" } ]
}
```

`authResourceId` lets the search service call your endpoint with its managed identity. Treat the incoming text as untrusted.

### Exam Trap ⚠️

<div class="note-trap">A skill can succeed and the field can still be empty. Check that an output field mapping points the enriched value at an index field.</div>

### Go deeper

- [Built-in skills](https://learn.microsoft.com/en-us/azure/search/cognitive-search-predefined-skills)
- [Custom Web API skill](https://learn.microsoft.com/en-us/azure/search/cognitive-search-custom-skill-web-api)
- [Content Understanding skill](https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-content-understanding)

---

## 5.4 Configure a RAG ingestion flow with OCR

### Key Concept

**Scanned pages hold no text until OCR reads them, so extract the images first.**

A retrieval-augmented generation (RAG) flow cracks the file, reads the images, chunks the text, embeds each chunk and stores chunks as their own search documents.

**OCR is reading a photo of a letter aloud so that someone can take notes.**

![The indexer extracts images, OCR reads them, Text Merge rejoins the text, chunks are embedded and index projections write them.](/content/skillup/ai103/images/ai103-5-4-ocr-pipeline.svg)

### Real use

A parish archive scans decades of minutes. The PDFs are pictures of pages. With OCR in the skillset, volunteers can ask when the village hall roof was last repaired.

### How it works

- The **OCR skill** reads only from `/document/normalized_images`. Set `imageAction` (for example `generateNormalizedImages`) and keep `dataToExtract` as `contentAndMetadata`.
- It reads print and handwriting. A null language means English; `unk` auto-detects.
- The **Text Merge skill** inserts the image text back at its original position.
- **Text Split** makes chunks; the Azure OpenAI Embedding skill adds vectors. Doing this in the pipeline is **integrated vectorisation**.
- **Index projections** write one search document per chunk. Keep parent fields such as the title in each one. Permission fields must be copied to every chunk too.
- The chunk index needs a string key with the `keyword` analyzer and a separate filterable parent ID.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| OCR + Text Merge + Text Split | Mainly text in scans | No real table structure |
| Content Understanding skill | Tables and layout matter | Richer processing to pay for |
| No OCR | Files already hold text | Text in pictures is lost |

### How to do it

```json
"indexProjections": {
  "selectors": [ {
    "targetIndexName": "minutes-chunks",
    "parentKeyFieldName": "parent_id",
    "sourceContext": "/document/pages/*",
    "mappings": [
      { "name": "chunk", "source": "/document/pages/*" },
      { "name": "chunk_vector", "source": "/document/pages/*/chunk_vector" }
    ]
  } ],
  "parameters": { "projectionMode": "skipIndexingParentDocuments" }
}
```

Do not add a field mapping for the parent key. It breaks change tracking. Then check indexer status, because a successful run can still carry warnings.

### Exam Trap ⚠️

<div class="note-trap">If you leave out <code>projectionMode</code>, parent documents are indexed too, with empty chunk fields. Choose <code>skipIndexingParentDocuments</code> when chunks are what you search.</div>

### Go deeper

- [OCR skill](https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-ocr)
- [Index projections](https://learn.microsoft.com/en-us/azure/search/search-how-to-define-index-projections)
- [Integrated vectorisation](https://learn.microsoft.com/en-us/azure/search/vector-search-integrated-vectorization)

---

## 5.5 Connect retrieval to workflows and agent tools

### Key Concept

**Call search from your own code for fixed steps; hand it to an agent as a tool when the model should decide.**

There is a simple search tool for one index, and a **knowledge base** (Foundry IQ) that plans queries across several sources.

**Your code is a set menu, the search tool is one shelf, and a knowledge base is a research assistant.**

![Your code, the AI Search agent tool and a knowledge base compared by what they suit and their limit.](/content/skillup/ai103/images/ai103-5-5-connect-retrieval.svg)

### Real use

A theatre's nightly workflow queries the index directly to build a rota briefing. Its staff helper agent uses a knowledge base over safety policies in Blob Storage and SharePoint.

### How it works

- The **AI Search tool** takes a project connection ID and index name. `query_type` defaults to vector semantic hybrid, and `top_k` to 5. It targets one index only.
- The index needs retrievable content and a source URL, so answers can cite.
- A knowledge base connects to an agent through **MCP**. Its one tool is `knowledge_base_retrieve`. The project connection type involved is in preview.
- The project's managed identity needs **Search Index Data Reader** on the search service. A role scoped to one knowledge base does not cover MCP.
- From your own code, the **retrieve action** returns grounding content, references and an activity log. It can plan queries with a model at low or medium effort; minimal effort uses no chat model.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| `SearchClient` | Predictable workflow | You plan queries and prompts |
| AI Search tool | Agent, one index | No multi-source planning |
| Knowledge base | Agent, many sources, complex questions | More latency and moving parts |

### How to do it

```python
kb = MCPTool(server_label="knowledge-base",
    server_url=mcp_endpoint,   # {search}/knowledgebases/{kb}/mcp?api-version=...
    require_approval="never",
    allowed_tools=["knowledge_base_retrieve"],
    project_connection_id=connection_name)

agent = project_client.agents.create_version(
    agent_name="staff-helper",
    definition=PromptAgentDefinition(
        model=deployment, instructions=instructions, tools=[kb]))
```

Tell the agent to use the knowledge base, cite sources and say when it does not know. For per-user results, pass the user's token in the `x-ms-query-source-authorization` header.

### Exam Trap ⚠️

<div class="note-trap">The agent's identity is not the user's identity. Document-level permissions need the user's token passed through at query time.</div>

### Go deeper

- [AI Search tool for agents](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/ai-search)
- [Connect a knowledge base to an agent](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect)
- [Retrieve from a knowledge base](https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-how-to-retrieve)

---

## 5.6 Extract fields with OCR, layout, and field extraction

### Key Concept

**OCR gives you words, layout gives you structure, and field extraction gives you named values.**

Pick the lightest tool that answers the need. Two families exist on one platform: Document Intelligence and Content Understanding.

**OCR reads the letters, layout sees the form, and extraction fills in your spreadsheet.**

![Choose read or layout for text only, a Document Intelligence prebuilt or custom model for fixed forms, otherwise a Content Understanding analyzer.](/content/skillup/ai103/images/ai103-5-6-pick-tool.svg)

### Real use

A vet group processes supplier invoices with a prebuilt model. Referral letters vary wildly, so a custom analyzer pulls species, urgency and history. Low-confidence values go to a receptionist.

### How it works

- The **layout model** returns text, tables, selection marks, figures and roles such as title and section heading. It can output markdown.
- **Document Intelligence** models are purpose-trained: consistent and quick for structured documents. Custom models need labelled samples, as few as five.
- **Content Understanding** is generative. You describe fields in plain language, with no labels to start.
- A **multimodal pipeline** chains the stages: content extraction first (OCR, layout, transcripts), then a model fills your fields.
- Values can carry **confidence** (0 to 1) and **grounding**, which points to where the value came from. Set a threshold and send the rest to a person.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Read or layout | Text, tables, checkboxes only | No business fields |
| DI prebuilt or custom | Stable, structured forms | Less flexible with open-ended prose |
| CU analyzer | Varied or unstructured, inferred values | Model tokens and latency |
| DI containers | On-premises or air-gapped | You run the infrastructure |

### How to do it

```python
poller = document_intelligence_client.begin_analyze_document(
    "prebuilt-layout",
    AnalyzeDocumentRequest(url_source=url),
    output_content_format=DocumentContentFormat.MARKDOWN,
)
markdown = poller.result().content
```

Use the `pages` query parameter for selected pages. Paid tier files can be up to 500 MB and 2,000 pages.

### Exam Trap ⚠️

<div class="note-trap">Layout is not field extraction. It tells you there is a table, not which number is the invoice total.</div>

### Go deeper

- [Choose the right document tool](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/choosing-right-ai-tool)
- [Layout model](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/layout)
- [Content Understanding for documents](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/overview)

---

## 5.7 Build Content Understanding analyzers for agents and RAG

### Key Concept

**An analyzer is a saved recipe: what to read, which fields to return and which models to use.**

It returns clean **markdown** for retrieval and structured **JSON fields** for code and agents. One service covers documents, images, audio and video.

**An analyzer is a well-briefed assistant: same checklist, every file.**

### Real use

A walking-tour company builds an analyzer for its incident forms. Each call returns the form as markdown, plus `route`, `hazard` and a category. The agent reads the markdown; the ticket system reads the fields.

### How it works

- RAG analyzers such as `prebuilt-documentSearch` return markdown and a summary. Domain ones such as `prebuilt-invoice` return fields.
- A custom analyzer builds on `prebuilt-document`, `-image`, `-audio` or `-video`.
- Each field has a type, a description and a **method**: `extract` (literal text, documents), `classify` (pick from a list) or `generate` (write or infer).
- The description acts like a small prompt. Keep nesting shallow.
- `contentCategories` classifies content and can route each category to another analyzer. Add an `other` category.
- Analyzers use your Foundry model deployments. Set resource defaults, or pass `modelDeployments` in the analyze request.
- Analysis is asynchronous. GA API version is `2025-11-01`.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Prebuilt RAG analyzer | Markdown for an index | Only general fields |
| Prebuilt domain analyzer | Known document type | Definition can change between API versions |
| Custom analyzer | Your own fields | You design, test and maintain it |

### How to do it

```python
analyzer = ContentAnalyzer(
    base_analyzer_id="prebuilt-document",
    description="Tour incident forms",
    config=ContentAnalyzerConfig(
        enable_layout=True, estimate_field_source_and_confidence=True),
    field_schema=field_schema,
    models={"completion": "gpt-5.2",
            "embedding": "text-embedding-3-large"})
client.begin_create_analyzer(
    analyzer_id="tour_incidents", resource=analyzer).result()

result = client.begin_analyze(analyzer_id="tour_incidents",
    inputs=[AnalysisInput(url=file_url)]).result()
```

Read `result.contents[0].markdown` for grounding and `.fields` for values, confidence and source.

### Exam Trap ⚠️

<div class="note-trap"><code>extract</code> returns what is written on the page. A summary, a category or a calculated value needs <code>generate</code> or <code>classify</code>.</div>

### Go deeper

- [Analyzer reference](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/analyzer-reference)
- [Prebuilt analyzers](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/prebuilt-analyzers)
- [Create a custom analyzer](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/tutorial/create-custom-analyzer)

---

## Deep Dive

### 1. The connective narrative

Everything here answers one question: what will the model be able to see? First you get content in (5.1). Skills make it readable and useful (5.3), and OCR rescues text trapped in pictures (5.4). Search types decide which chunks come back (5.2), and tools decide who asks (5.5). Extraction and analyzers (5.6, 5.7) cover the other shape of the problem: not "find me a passage" but "give me this value".

### 2. Worked scenario

A regional museum wants a staff assistant over loan agreements, scanned condition reports and curator voice notes. Dana, the collections lead, wants exact accession numbers found. Reese, the developer, sends scans through an indexer with image extraction, OCR and Text Merge, then writes chunks with index projections. Voice notes go through an audio analyzer and are pushed in. Queries are semantic hybrid, so accession numbers match by keyword and descriptions by meaning. Dana then asks for loan end dates in a spreadsheet. That is not a search job, so Reese adds a custom analyzer with confidence scores and a review step.

### 3. Memory aid

**Get, Read, Cut, Find, Hand over.** Get the file (indexer or push), read it (OCR, layout), cut it (chunks and vectors), find it (hybrid, semantic), hand it over (code, tool or knowledge base).

### 4. Exam strategy for this domain

Look for the words that fix the answer. "Scanned" points to OCR and `imageAction`. "Exact codes and natural questions" points to hybrid. "Several sources" points to a knowledge base. "No labelled data" points to Content Understanding. "Empty field after indexing" points to mappings. Separate retrieval (passages) from extraction (values).

## Cheat Sheet 📋

| Lesson | Remember |
|---|---|
| 5.1 | Indexer pulls, API pushes; skills need indexers; audio and video become text first |
| 5.2 | Hybrid merges with RRF; semantic re-ranks up to 50; `k` = 50 |
| 5.3 | Built-in or Web API skill; map outputs to fields |
| 5.4 | `imageAction`, OCR, merge, chunk, embed, project |
| 5.5 | Code, one-index tool, or knowledge base over MCP; pass user token for permissions |
| 5.6 | Layout gives structure; DI for stable forms, CU for varied ones; use confidence |
| 5.7 | Analyzer = base, fields, method, models; markdown plus JSON |
