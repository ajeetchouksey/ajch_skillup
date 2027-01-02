"""AI-103 domain 4 lesson diagrams: text and speech."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
from layouts import layouts


def register(api):
    L = layouts(api)

    def d1(f):
        D, y = L.new(f, "Pick the extractor", "A developer has text and needs structured fields from it",
                     "A chain of three questions. Need only standard entities or PII: use Azure Language. "
                     "Need your own entity types from labelled documents: use custom NER. "
                     "Need topics, summaries or your own JSON shape: prompt a model with a structured output schema.")
        y = L.decide(D, y, [
            ("Only standard entities or PII?", ("Azure Language", "Prebuilt NER or PII, with confidence scores.", "good")),
            ("Own entity types, labelled data?", ("Custom NER", "Train, measure and deploy your model.", "good")),
        ], ("Model + JSON schema", "Topics, summaries, your own shape.", "focus"), yes_right=True)
        return L.finish(D, y, [("solid", "yes"), ("dashed", "no")])

    def d2(f):
        D, y = L.new(f, "Where a guardrail looks", "An agent that reads a web page and answers a person",
                     "Four intervention points from top to bottom: user input, tool call, tool response and output. "
                     "Tool call and tool response apply to agents only and are in preview.")
        y = L.stack(D, y, [
            ("User input", "Harmful content and prompt attacks in what the person typed.", "data"),
            ("Tool call (preview)", "What the agent is about to send to a tool.", "warn"),
            ("Tool response (preview)", "Text coming back from the tool, including hidden instructions.", "warn"),
            ("Output", "The final answer, before the person sees it.", "good"),
        ], arrows="down")
        return L.finish(D, y, [("warn", "agents only, preview")])

    def d3(f):
        D, y = L.new(f, "Three ways to translate text", "Choose by what you are translating and how much control you need",
                     "A table. Neural machine translation is the default and is billed by character. "
                     "LLM translation adds tone and gender and is billed by tokens. "
                     "Document translation keeps the layout of whole files.")
        y = L.table(D, y, [("Need", None, "data"), ("Use", None, "data"), ("Good to know", None, "data")], [
            [("Fast, steady text"), ("Neural MT", "The default.", "good"), ("Billed per character.",)],
            [("Tone or gender"), ("LLM deployment", "Set deploymentName.", "focus"), ("Billed per token.",)],
            [("Whole files"), ("Document translation", "Sync or batch.", "good"), ("Keeps the layout.",)],
        ], first_w=140)
        return L.finish(D, y, [])

    def d5(f):
        D, y = L.new(f, "Which speech to text?", "Start from how the audio arrives",
                     "A table. Live microphone audio uses real-time transcription. A single recording that must "
                     "come back quickly uses fast transcription. Large sets of stored recordings use batch transcription.")
        y = L.table(D, y, [("Audio", None, "data"), ("Use", None, "data"), ("You get", None, "data")], [
            [("Live speech"), ("Real-time", "Speech SDK.", "focus"), ("Text while people talk.",)],
            [("One file, now"), ("Fast transcription", "One synchronous call.", "good"), ("Under 5 hours, under 500 MB.",)],
            [("Many stored files"), ("Batch", "Asynchronous job.", "good"), ("Results when the job ends.",)],
        ], first_w=140)
        return L.finish(D, y, [])

    def d6(f):
        D, y = L.new(f, "Two voice agent pipelines", "Both run on the Voice Live runtime",
                     "Two alternative pipelines. Cascaded: speech to text, then a text model, then text to speech. "
                     "Speech to speech: one realtime model takes audio in and gives audio out.")
        y = L.lanes(D, y, [
            ("Cascaded", [("Speech to text", "Audio becomes words.", "data"), ("Text model", "Reasons and calls tools.", "focus"),
                          ("Text to speech", "Words become audio.", "data")], True),
            ("Speech to speech", [("Audio in", "The person speaks.", "data"), ("Realtime model", "One model, audio to audio.", "good"),
                                  ("Audio out", "The agent replies.", "data")], True),
        ])
        return L.finish(D, y, [("solid", "audio or text flows on")])

    def d8(f):
        D, y = L.new(f, "Translating speech", "Pick the tool by the job",
                     "Four jobs and their tools. Known source language and captions: standard speech translation. "
                     "Unknown or changing language: Live Interpreter. Audio stream straight to a model: gpt-realtime-translate. "
                     "A recorded file: LLM Speech.")
        y = L.pairs(D, y, [
            (("Known source language", "Captions or spoken output."), ("Standard speech translation", "TranslationRecognizer.", "good"), ""),
            (("Language unknown or switching", "Conversation between people."), ("Live Interpreter", "Detects the language.", "good"), ""),
            (("Continuous audio to a model", "Events, calls, broadcasts."), ("gpt-realtime-translate", "Realtime API session.", "focus"), ""),
            (("A recorded file", "Text back in another language."), ("LLM Speech", "task: translate.", "good"), ""),
        ], lw=250, gap=60)
        return L.finish(D, y, [])

    return {
        "ai103-4-1-pick-extractor": ("ai103", d1),
        "ai103-4-2-guardrail-points": ("ai103", d2),
        "ai103-4-3-translation-options": ("ai103", d3),
        "ai103-4-5-speech-to-text-modes": ("ai103", d5),
        "ai103-4-6-voice-pipelines": ("ai103", d6),
        "ai103-4-8-speech-translation": ("ai103", d8),
    }
