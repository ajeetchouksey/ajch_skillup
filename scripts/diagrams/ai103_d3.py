"""AI-103 domain 3 diagrams: computer vision solutions."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
from layouts import layouts


def register(api):
    L = layouts(api)

    def d1(f):
        D, y = L.new(f, "Which way to call an image model",
                     "A developer picking the path for a new feature",
                     "Decision chain. If you need masks, edits or partial images, call the image API. "
                     "Else if an agent should decide when to draw, use the agent image generation tool, in preview. "
                     "Otherwise call images generate from your own code.")
        y = L.decide(D, y, [
            ("Masks or partials?", ("Image API", "Edit endpoint, masks, streaming.", "good")),
            ("Agent decides when?", ("Agent image tool", "Preview. Needs two deployments.", "warn")),
        ], ("images.generate", "One call from your code.", "focus"), yes_right=True)
        return L.finish(D, y, [("good", "full control"), ("warn", "preview"), ("solid", "yes"), ("dashed", "no")])

    def d2(f):
        D, y = L.new(f, "What a mask edit sends",
                     "Changing one part of a product photo",
                     "Three inputs feed the edit call: the source image, a PNG mask of the same size whose transparent "
                     "pixels mark the area to change, and a prompt. The result is a new base64 image.")
        y = L.converge(D, y, [
            ("Source image", "PNG or JPG, under 50 MB.", "data"),
            ("Mask PNG", "Same size. Transparent pixels get edited.", "warn"),
            ("Prompt", "What should appear there.", "neutral"),
        ], ("images/edits", "Multipart form data. Returns a base64 image.", "focus"))
        return L.finish(D, y, [("warn", "check carefully")])

    def d3(f):
        D, y = L.new(f, "A video is a job, not a reply",
                     "The submit, poll and fetch flow for a fal video model in preview",
                     "Submit a prompt and receive a request id. Poll the status until it says completed. "
                     "Read the result to get the video URL. Download the file and check it before use.")
        y = L.stack(D, y, [
            ("1. Submit the job", "POST text-to-video. You get a request_id.", "neutral"),
            ("2. Poll the status", "Repeat until the status is COMPLETED.", "warn"),
            ("3. Fetch the result", "GET the request. Read video.url.", "neutral"),
            ("4. Download and review", "Save the file. Check it before you publish.", "good"),
        ], arrows="down")
        return L.finish(D, y, [("warn", "waiting loop")])

    def d7(f):
        D, y = L.new(f, "Standard and agentic analysers",
                     "Content Understanding in early 2027",
                     "Standard mode is the default and covers documents, images, audio and video. "
                     "Agentic mode is a preview for documents only, one file per request. "
                     "Pro mode belonged to a retired preview API.")
        y = L.lanes(D, y, [
            ("Use today", [("Standard (default)", "Documents, images, audio, video. One input.", "good"),
                           ("Agentic (preview)", "Documents only. Reasoning and checks.", "warn")], "apart"),
            ("Gone", [("Pro mode", "API 2025-05-01-preview is retired.", "risk")], "apart"),
        ])
        return L.finish(D, y, [("good", "generally available"), ("warn", "preview"), ("risk", "retired")])

    def d8(f):
        D, y = L.new(f, "Two stages of video analysis",
                     "What happens between the video file and your JSON",
                     "Stage one extracts transcript, key frames and shot times. Stage two uses a generative model to "
                     "split the video into segments and fill your fields for each segment.")
        y = L.stack(D, y, [
            ("Video file", "Sampled at about one frame a second, resized to 512 x 512.", "data"),
            ("1. Content extraction", "Speech transcript, key frames, shot times.", "neutral"),
            ("2. Segments and fields", "A generative model splits the video and fills your schema.", "focus"),
            ("Result", "Markdown and JSON, one entry per segment.", "good"),
        ], arrows="down")
        return L.finish(D, y, [("data", "input"), ("good", "output")])

    def d9(f):
        D, y = L.new(f, "Choosing how to locate things",
                     "Matching the need to the tool",
                     "If the input is video with people or objects over time, use Video Indexer. If you need your own "
                     "object classes with boxes, train object detection with AutoML. If you only need a description of "
                     "where things are, ask a vision model and treat positions as rough.")
        y = L.decide(D, y, [
            ("Video over time?", ("Video Indexer", "Objects and people with timestamps.", "good")),
            ("Your own classes, with boxes?", ("AutoML detection", "Train on your labelled images.", "good")),
        ], ("Vision model", "Rough positions in words only.", "warn"), yes_right=True)
        return L.finish(D, y, [("warn", "not precise"), ("solid", "yes"), ("dashed", "no")])

    def d10(f):
        D, y = L.new(f, "A gate for uploaded pictures",
                     "A community app screening photos before anyone sees them",
                     "Each upload goes to Content Safety image analysis, which returns a severity for four harm "
                     "categories. Your code then allows, holds for a person, or blocks it.")
        y = L.stack(D, y, [
            ("Analyze Image", "Returns severity 0, 2, 4 or 6 for each of four categories.", "neutral"),
            ("Your code compares the scores with your thresholds", "The API scores. It never blocks.", "focus"),
        ], arrows="down")
        src = D.last_row[-1]
        y = L.lanes(D, y + 14, [(None, [
            ("Low", "Publish it.", "good"),
            ("Middle", "Hold for a moderator.", "warn"),
            ("High", "Block and log.", "risk"),
        ], "apart")])
        L.fan(D, src, [(b["cx"], b["t"]) for b in D.last_row])
        return L.finish(D, y, [("good", "allow"), ("warn", "review"), ("risk", "block")])

    def d11(f):
        D, y = L.new(f, "Reading text in a picture safely",
                     "Layers for an assistant that receives screenshots",
                     "Text is read out of the image first. Prompt Shields checks that text as a document. "
                     "Only then does the model see it, marked as data. Risky actions still need a person's approval.")
        y = L.stack(D, y, [
            ("Image arrives", "It may carry text aimed at the model.", "risk"),
            ("1. Read the text", "OCR with Document Intelligence or Content Understanding.", "neutral"),
            ("2. Prompt Shields", "Send the text as a document. Stop if attackDetected.", "focus"),
            ("3. Model call", "Image and text are data, not orders.", "neutral"),
            ("4. Approval", "A person confirms risky tool calls.", "good"),
        ], arrows="down")
        return L.finish(D, y, [("risk", "untrusted"), ("good", "last line of defence")])

    def d12(f):
        D, y = L.new(f, "One policy rule, one fitting check",
                     "A brand team listing what every picture must pass",
                     "Harmful content uses Content Safety. A required mark, banned symbol or brand rule uses a vision "
                     "model or Content Understanding fields, or a trained detector. Proof of AI origin uses content "
                     "credentials and watermarks.")
        y = L.pairs(D, y, [
            (("Harmful content", None, "neutral"), ("Content Safety", "Four harm categories only.", "good"), None),
            (("Symbols, brand rules", None, "neutral"), ("Model or CU fields", "Your rule, written as a question or field.", "good"), None),
            (("Exact logo location", None, "neutral"), ("Trained detector", "AutoML object detection.", "good"), None),
            (("Was it made by AI?", None, "neutral"), ("Provenance signals", "Credentials and watermarks.", "warn"), None),
        ], heads=("Rule", "Check"))
        return L.finish(D, y, [("warn", "can be lost in editing")])

    return {f"ai103-3-{n}-{s}": ("ai103", fn) for n, s, fn in [
        (1, "image-call-path", d1), (2, "mask-edit-inputs", d2), (3, "video-job-flow", d3),
        (7, "analyzer-modes", d7), (8, "video-two-stages", d8), (9, "locate-objects", d9),
        (10, "image-moderation-gate", d10), (11, "image-injection-layers", d11), (12, "policy-rule-checks", d12)]}
