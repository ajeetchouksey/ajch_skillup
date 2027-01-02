# D4: Implement text analysis solutions

> **Exam weight**: 10–15% · **Questions**: 25 in the bank

## Overview

This domain is about getting meaning out of words, typed or spoken. You pick between a language model and a purpose-built Foundry Tool, then check safety, translate, and add a voice.
Lessons 4.1 to 4.4 cover text. Lessons 4.5 to 4.8 cover speech.

---

## 4.1 Extract entities, topics, summaries, and JSON

### Key Concept

**Use a purpose-built tool for standard extraction, and a model with a schema when the shape is yours.**

Azure Language (Foundry Tools) finds named entities and personal data with confidence scores. A language model can also pull topics, write summaries and fill any JSON shape you describe.

**A specialist tool is a label printer; a model with a schema is a clerk filling in your own form.**

![Choose Azure Language for standard entities, custom NER for your own types with labelled data, otherwise a model with a JSON schema.](/content/skillup/ai103/images/ai103-4-1-pick-extractor.svg)

### Real use

A ferry operator reads incident emails. Prebuilt entity recognition finds dates, places and people. A model then returns `{ "vessel", "topic", "summary" }` for the duty log.

### How it works

- Azure Language's recommended capabilities for new work are PII detection, language detection, named entity recognition (prebuilt and custom) and Text Analytics for health.
- Key phrase extraction, summarisation, entity linking and others are now **legacy**. They retire on 31 March 2029, and Microsoft points to Foundry models instead. The skills list still says "topics"; today that usually means a model.
- **Custom NER** learns your entity types from labelled documents: define, label, train, measure, deploy.
- **Structured outputs** make the model follow a JSON schema. The older JSON mode only promises valid JSON, not your fields.
- Agents can also call Language through its MCP server, which is in preview.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Prebuilt NER | Common entity types, scores needed | Fixed categories |
| Custom NER | Domain entities, labelled examples | Labelling and training work |
| Model with schema | Topics, summaries, your own fields | Output needs checking; paid per token |

### How to do it

```python
from pydantic import BaseModel

class Incident(BaseModel):
    vessel: str
    topics: list[str]
    summary: str

# client = OpenAI(base_url="https://RESOURCE.openai.azure.com/openai/v1/", ...)
response = client.responses.parse(
    model=deployment, input=email_text, text_format=Incident)
print(response.output_parsed)
```

Every field is required. For an optional value, allow `null` as a type. Check for a refusal or an incomplete response before you trust the result.

### Exam Trap ⚠️

<div class="note-trap">A schema guarantees the shape, not the truth. Keywords such as <code>minLength</code>, <code>format</code> or <code>maximum</code> are not supported, so check values in your code.</div>

### Go deeper

- [Structured outputs](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs)
- [What is Azure Language?](https://learn.microsoft.com/en-us/azure/ai-services/language-service/overview)
- [Custom named entity recognition](https://learn.microsoft.com/en-us/azure/ai-services/language-service/custom-named-entity-recognition/overview)

---

## 4.2 Detect sentiment, tone, and sensitive content

### Key Concept

**Feeling, harm and personal data are three different checks, with three different tools.**

Sentiment tells you how someone feels. Content safety tells you whether text is harmful. PII detection finds data that should not be stored or shown.

**Think of a receptionist who notices the mood, stops the abuse and covers the address on the form.**

![Guardrail intervention points: user input, tool call, tool response and output, with the two tool points for agents only and in preview.](/content/skillup/ai103/images/ai103-4-2-guardrail-points.svg)

### Real use

A housing association sorts tenant messages. Sentiment flags upset tenants for a quick reply. A guardrail blocks abusive text. PII redaction masks names before messages reach the analytics store.

### How it works

- Azure Language sentiment returns positive, neutral or negative with scores from 0 to 1. Opinion mining links an opinion to its target, such as "the lift". Both are legacy and retire in 2029, so for tone in new work consider a model with a schema.
- Content Safety scores **hate, sexual, violence and self-harm** by severity.
- In Foundry, a **guardrail** is a set of controls. Each has a risk, intervention points and an action (annotate, or annotate and block).
- Blocking level **Low** blocks high severity only. **High** blocks low, medium and high.
- The default `Microsoft.DefaultV2` guardrail filters core harms at Medium. Indirect (document) attack detection is off by default.
- A prompt agent's own guardrail fully overrides the model's guardrail. Agent guardrails are in preview.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Foundry guardrail | Filtering a model or agent in Foundry | Only covers Foundry calls |
| Content Safety API | Other models, or moderating all text | You write the calling code |
| PII redaction | Data must be masked before storage | Redaction can miss or over-match |

### How to do it

```python
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions
from azure.core.credentials import AzureKeyCredential

client = ContentSafetyClient(endpoint, AzureKeyCredential(key))
result = client.analyze_text(AnalyzeTextOptions(text=message))
for item in result.categories_analysis:
    if item.severity and item.severity >= 4:
        print("hold for review:", item.category)
```

The threshold 4 is your own policy, not a service default. For personal data, call `recognize_pii_entities` and store `redacted_text`.

### Exam Trap ⚠️

<div class="note-trap">A blocking level named "Low" is the least strict, not the most. Also, groundedness detection is due to retire on 30 April 2027, so do not design new work around it.</div>

### Go deeper

- [Guardrails overview](https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview)
- [Analyse text with Content Safety](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-text)
- [Redact PII in text](https://learn.microsoft.com/en-us/azure/ai-services/language-service/personally-identifiable-information/how-to/redact-text-pii)

---

## 4.3 Translate text with Azure Translator or an LLM

### Key Concept

**One Translator API can use neural machine translation or your own model deployment.**

Neural translation is the default. Name a deployment in the request and a language model translates instead, with options such as tone.

**Neural translation is the regular post; LLM translation is a courier who takes instructions.**

![Neural translation for fast steady text, an LLM deployment for tone or gender, and document translation for whole files.](/content/skillup/ai103/images/ai103-4-3-translation-options.svg)

### Real use

A museum translates 20,000 object labels with neural translation. Its donor letters go through an LLM deployment with `tone` set to `formal`.

### How it works

- The current text API version is **2026-06-06**. It is not backward compatible with v3.0.
- One request can name several target languages. Leave out the source `language` to have it detected.
- `deploymentName` picks the engine: `general` is neural; a model deployment name gives LLM translation; a custom translator category ID uses your trained model.
- LLM options include `tone`, `gender`, adaptive datasets and reference text pairs. `allowFallback` is true by default.
- LLM translation needs a Foundry resource. It is not available if the Translator resource has a private endpoint.
- A request holds at most 50,000 characters, counted across all target languages.
- For whole files, **document translation** keeps layout. Synchronous takes one file; batch works from Blob Storage.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Neural MT | High volume, predictable output | No tone control |
| LLM translation | Tone, gender or context matter | Token billing; needs a deployment |
| Document translation | Files whose layout must survive | Batch needs storage set up |

### How to do it

```json
POST https://api.cognitive.microsofttranslator.com/translate?api-version=2026-06-06

{
  "inputs": [{
    "text": "Your visit is confirmed.",
    "language": "en",
    "targets": [{ "language": "de" }]
  }]
}
```

Send the resource key and region as headers. For LLM translation, add `"deploymentName": "<your deployment>"` and `"tone": "formal"` inside the target.

### Exam Trap ⚠️

<div class="note-trap">The character limit multiplies by targets: 20,000 characters into three languages is over 50,000. Split the request.</div>

### Go deeper

- [Translate API 2026-06-06](https://learn.microsoft.com/en-us/azure/ai-services/translator/text-translation/2026-06-06/translate-api)
- [Translator service limits](https://learn.microsoft.com/en-us/azure/ai-services/translator/service-limits)

---

## 4.4 Customize language model output for a domain

### Key Concept

**Try instructions, examples and grounding first; train a model only when you can show the gap.**

A domain task, such as a compliance summary or a lab report extraction, needs the right words, the right format and the right facts. Each need has a different fix.

**Prompting is a briefing note, grounding is the reference folder, and training is a long apprenticeship.**

### Real use

A pension provider summarises complaint files for compliance. A system prompt sets headings and says to quote dates exactly. The policy rules are retrieved at run time. A schema keeps every summary comparable.

### How it works

- **Prompt and schema:** rules, format and examples. Quick to change.
- **Retrieval (grounding):** current facts from your documents.
- **Domain tools:** custom NER for entities, a custom translator category or adaptive dataset for translation, phrase lists or custom speech for spoken terms.
- **Training (fine-tuning)** in Microsoft Foundry changes model weights. It helps with style, format, tool use, shorter prompts or using a smaller model. It does not supply current facts or replace safety controls.
- Training methods are supervised (SFT, prompt and ideal answer), preference (DPO, better and worse answers) and reinforcement (RFT, a grader).
- A Developer deployment is for evaluation only and lasts 24 hours.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Prompt plus schema | Format and rules are the gap | Longer prompts cost tokens |
| Retrieval | Facts change or are private | Needs an index to maintain |
| Fine-tuning | Many examples, steady behaviour | Training, hosting and evaluation work |

### How to do it

1. Write 30 or so real cases with the answers a reviewer accepts.
2. Run your prompt and schema against them and record failures.
3. If facts are missing, add retrieval. If style still drifts, consider training.
4. Evaluate on held-out cases that the training data never saw.

For summaries, decide between extractive (keeps the original sentences) and abstractive (new wording). Use extractive style where an auditor must trace each line.

### Exam Trap ⚠️

<div class="note-trap">Fine-tuning is not how you teach a model this week's regulation. Retrieve the text and ground the answer in it.</div>

### Go deeper

- [When to train a model in Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/fine-tuning-considerations)
- [Custom named entity recognition](https://learn.microsoft.com/en-us/azure/ai-services/language-service/custom-named-entity-recognition/overview)

---

## 4.5 Convert speech to text and text to speech

### Key Concept

**Choose speech to text by how the audio arrives: live, one file now, or many files later.**

Text to speech runs the other way. It turns text, or SSML markup, into a chosen neural voice.

**Real-time is a stenographer, fast transcription is a same-day typist, batch is the overnight pile.**

![Live speech uses real-time, one urgent file uses fast transcription and many stored files use batch.](/content/skillup/ai103/images/ai103-4-5-speech-to-text-modes.svg)

### Real use

A vet clinic dictates notes live during an exam. Yesterday's phone calls go through fast transcription with diarisation, which labels who spoke. The archive of old recordings goes to batch.

### How it works

- **Real-time:** Speech SDK, CLI or the short audio REST API.
- **Fast transcription:** synchronous, for files under 5 hours and under 500 MB. Options include phrase list, diarisation and language identification.
- **Batch:** asynchronous, for large sets in storage.
- `recognize_once` handles one utterance: it ends on silence or after at most 15 seconds. Use continuous recognition for longer audio.
- For TTS, use `speak_text_async`, or `speak_ssml_async` when you need pauses, pronunciation or speaking style.
- Custom voice and personal voice are **limited access**. You must apply.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Plain text TTS | Simple prompts | Little control |
| SSML | Pauses, numbers, names, style | More markup; some voices skip tags |
| Custom voice | A brand needs its own voice | Approval and training needed |

### How to do it

```python
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=key, region=region)
recognizer = speechsdk.SpeechRecognizer(speech_config=config)
heard = recognizer.recognize_once_async().get()

config.speech_synthesis_voice_name = "en-US-AvaNeural"
synthesiser = speechsdk.SpeechSynthesizer(speech_config=config)
synthesiser.speak_text_async("Noted: " + heard.text).get()
```

In SSML, `<break time="500ms"/>` adds a pause, and `&` must be written as `&amp;`.

### Exam Trap ⚠️

<div class="note-trap">A meeting transcribed with single-shot recognition stops after the first utterance. Pick continuous recognition or fast transcription.</div>

### Go deeper

- [Speech to text overview](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-to-text)
- [Fast transcription](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/fast-transcription-create)
- [SSML structure](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-structure)

---

## 4.6 Add speech to an agent

### Key Concept

**A Foundry voice agent keeps the model, instructions, voice and tools in one versioned definition.**

It runs on the Voice Live runtime, which handles the audio stream, turn taking and interruptions.

**A voice agent is a person on a phone line: ears, judgement and a mouth that stops when you cut in.**

![A cascaded pipeline converts speech to text, reasons with a text model and speaks; a speech to speech pipeline uses one realtime model.](/content/skillup/ai103/images/ai103-4-6-voice-pipelines.svg)

### Real use

A garage books repairs by phone. A voice agent checks the diary through a function tool. Car model names go in a phrase list so they are heard correctly.

### How it works

- Voice agents are generally available, with some features in preview.
- **Speech to speech** uses a realtime model. **Cascaded** uses speech to text, a text model, then text to speech.
- You cannot turn a text agent into a voice agent. Create a new one. The older pattern connects Voice Live to a text agent, which never hears the audio.
- Your client runs function tools and returns the output, then asks for a response. MCP tools are also supported.
- When the person starts talking, clear playback and cancel the response.
- `store` is off by default. Turn it on only if you may keep transcripts and audio.
- For plain audio files, the Azure Speech MCP Server gives any tool-calling agent speech to text and text to speech.

**Custom speech** trains your own recognition model. Add plain text for special words, and audio with human transcripts for noise or accents. Measure word error rate, then deploy an endpoint. A phrase list is the lighter first step.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Speech to speech | Natural, quick conversation | Less control over each step |
| Cascaded | Any text model, visible transcript | More steps in the chain |
| Custom speech | Phrase lists are not enough | Data, training and hosting costs |

### How to do it

```python
from azure.ai.projects.models import VoiceAgentDefinition, VoiceModelType

definition = VoiceAgentDefinition(
    model_type=VoiceModelType.MANAGED,
    model="gpt-realtime",
    instructions="Book repairs. Keep replies short.",
    store=False,
)
project_client.agents.create_version(
    agent_name="garage-voice", definition=definition)
```

Set the output voice in the definition's `audio` settings. Connect with Entra ID; voice agents do not take resource API keys.

### Exam Trap ⚠️

<div class="note-trap">Adding words to the instructions will not fix misheard part numbers. The fix is on the recognition side: phrase list first, then custom speech.</div>

### Go deeper

- [From Voice Live to voice agents](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/migrate-from-voice-live)
- [Custom speech overview](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/custom-speech-overview)
- [Speech tool for agents](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/azure-ai-speech)

---

## 4.7 Reason over audio input

### Key Concept

**An audio-capable model can listen to a clip and reason about it in one request.**

You send audio as part of a chat message, with your question. The model answers in text, speech or both.

**It is the difference between reading the minutes and sitting in the room.**

### Real use

A driving school uploads short lesson clips and asks, "Which instruction did the learner seem unsure about?" The answer depends on what was said and how.

### How it works

- `gpt-audio` and `gpt-audio-mini` add audio to the chat completions API.
- Ask for `modalities=["text", "audio"]` and set a voice and format if you want spoken replies.
- Input audio goes in an `input_audio` content part as base64. The maximum file size is 20 MB.
- These two models do not support structured outputs.
- For live, low-delay conversation use the Realtime API instead. Use WebRTC from a browser or app, WebSocket between servers, SIP for phone calls.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Audio model in chat | A recorded clip, a considered answer | Not for live talk |
| Transcribe, then a text model | Only the words matter, long files | Tone of voice is lost |
| Realtime model | Live two-way voice | Session handling in your app |

### How to do it

```python
audio = base64.b64encode(open("lesson.wav", "rb").read()).decode()

completion = client.chat.completions.create(
    model="gpt-audio-mini",
    modalities=["text"],
    messages=[{"role": "user", "content": [
        {"type": "text", "text": "Where did the learner hesitate?"},
        {"type": "input_audio",
         "input_audio": {"data": audio, "format": "wav"}},
    ]}],
)
print(completion.choices[0].message.content)
```

The Learn quickstart builds this client with `AzureOpenAI` and API version `2025-01-01-preview`. To get JSON afterwards, send the text answer to a model that supports structured outputs.

### Exam Trap ⚠️

<div class="note-trap">A transcript cannot tell you that someone sounded unsure. If the question depends on how it was said, send the audio to an audio model.</div>

### Go deeper

- [Audio generation quickstart](https://learn.microsoft.com/en-us/azure/foundry/openai/audio-completions-quickstart)

---

## 4.8 Translate speech

### Key Concept

**Speech translation takes audio in one language and returns text or speech in another.**

The right tool depends on whether you know the source language, and whether the audio is live.

**An interpreter in a booth knows the language in advance; one at a party has to spot it.**

![Standard speech translation for a known language, Live Interpreter when unknown, gpt-realtime-translate for continuous model audio, LLM Speech for files.](/content/skillup/ai103/images/ai103-4-8-speech-translation.svg)

### Real use

A science centre shows live German and French captions under an English talk. At the help desk, Live Interpreter handles visitors whose language nobody knows in advance.

### How it works

- The **Speech SDK** translates live audio to text or speech. You give the source as a full locale (`en-US`) and targets as language codes (`fr`).
- **Live Interpreter** detects the language, copes with switching and can keep the speaker's style. Personal voice needs approval.
- The overview describes two target languages in one call. Beyond that, plan a Foundry resource or a separate translation step.
- **gpt-realtime-translate** translates a continuous stream into speech and a transcript. Keep sending audio, even silence.
- **LLM Speech** translates recorded files with `"task": "translate"` and a `targetLanguage`.

### Choose when

| Option | Choose it when | Trade-off |
|---|---|---|
| Standard translation | Source language is known | Wrong setting gives poor text |
| Live Interpreter | Unknown or changing language | Check language coverage |
| Realtime translate model | Streaming model output | Priced by duration |

### How to do it

```python
config = speechsdk.translation.SpeechTranslationConfig(
    subscription=key, region=region)
config.speech_recognition_language = "en-US"
config.add_target_language("de")
config.add_target_language("fr")

recognizer = speechsdk.translation.TranslationRecognizer(
    translation_config=config)
result = recognizer.recognize_once()
if result.reason == speechsdk.ResultReason.TranslatedSpeech:
    print(result.text, result.translations["de"])
```

For a whole talk, use `start_continuous_recognition` and handle the `recognizing` and `recognized` events.

### Exam Trap ⚠️

<div class="note-trap">A result of <code>RecognizedSpeech</code> means the words were heard but not translated. Check that you added a target language.</div>

### Go deeper

- [Speech translation overview](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-translation)
- [Translate speech with the SDK](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/how-to-translate-speech)
- [LLM Speech](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/llm-speech)

---

## Deep Dive

### 1. The connective narrative

Start with the input. If it is typed text, ask what you need back. A known label with a score points to Azure Language. Your own fields point to a model with a schema. Then ask what could go wrong: harmful content goes to a guardrail, personal data goes to redaction, and another language goes to Translator.

If the input is sound, the first question is timing. Live audio needs streaming. A single file can wait seconds. A library of files can wait hours. Once the words exist, everything from 4.1 to 4.4 applies again. Some questions depend on tone, and those keep the audio and go to an audio model.

Each choice trades control for effort. Prompts are cheap to change. Custom models, whether for entities, speech or a fine-tuned model, need data and measurement before they earn their place.

### 2. Worked scenario

A regional water company takes calls about leaks in two languages.

1. A voice agent answers, with street names in a phrase list (4.6).
2. It calls a function tool to open a case, and returns the result to the model (4.6).
3. After the call, fast transcription with diarisation produces the transcript (4.5).
4. A model fills a schema: address, leak type, urgency, summary (4.1, 4.4).
5. PII redaction masks names before the summary goes to reporting (4.2).
6. Translator turns the summary into English for the field crew (4.3).
7. If street names are still wrong, they build custom speech and compare word error rates.

### 3. Memory aid

**"Shape, Safety, Speech, Second language."** Shape: tool or schema. Safety: guardrail and PII. Speech: live, fast or batch. Second language: Translator for text, Speech for audio.

### 4. Exam strategy for this domain

- Read for the constraint: "live", "recorded", "thousands of files" usually decides the answer.
- Read for "our own terms". It points to custom NER, phrase lists, custom speech or a custom translator category.
- Distrust answers that fix a recognition problem with a prompt, or a facts problem with fine-tuning.
- Older names may appear. "Topics" and "summaries" are now mostly model tasks, as the matching Language features are legacy.

---

## Cheat Sheet 📋

| Lesson | Reach for | Remember |
|---|---|---|
| 4.1 | Azure Language, custom NER, structured outputs | All fields required; schema is not truth |
| 4.2 | Guardrails, Content Safety, PII redaction | Low blocks least; DefaultV2 is Medium |
| 4.3 | Translator 2026-06-06 | `deploymentName` picks the engine; 50,000 characters across targets |
| 4.4 | Prompt, retrieval, then training | Held-out evaluation decides |
| 4.5 | Real-time, fast, batch; SSML | Single shot is 15 seconds at most |
| 4.6 | Voice agent, Voice Live, custom speech | Phrase list before custom speech |
| 4.7 | `gpt-audio`, Realtime API | 20 MB; no structured outputs |
| 4.8 | TranslationRecognizer, Live Interpreter | Locale in, language code out |
