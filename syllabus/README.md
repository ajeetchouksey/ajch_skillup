# Syllabus check

`npm run syllabus` compares each exam with its official guide and lists what changed. It reads only.

- `sources.json`: where each official guide is, and why some tracks have none.
- `matched.json`: what the content was last matched to: date, weights, and a short fingerprint of each line, not the guide's text.

| Result | Meaning |
|---|---|
| CURRENT | The guide is the one our content follows |
| DRIFTED | The guide changed, or our content follows an older one |
| UNREACHABLE | The guide couldn't be read, so nothing is claimed about it |
| NO_SOURCE | An exam folder that `sources.json` doesn't list |

**Microsoft and GitHub exams** are compared line by line: date, domains, weights and every bullet.
**Claude exams** have PDF guides, and a new version gets a new address. The check watches the
certification page for a guide link it doesn't know, and checks that the known file is unchanged. It
doesn't say what changed inside a PDF; the blueprint-gap-analyst agent does that.

Anthropic sometimes uploads the same guide again at a new address. Compare it with the one we have
(`pdftotext -layout`); if the syllabus is the same, add the address to `knownGuides`.

After an exam has been rebuilt, in the same pull request:

1. For a new Claude guide, update the address in `sources.json` and in the exam's `task-statements.json`.
2. Run `node scripts/check-syllabus.mjs --record <exam>`.

The workflow `.github/workflows/check-syllabus.yml` runs every Monday at 06:00 UTC and by hand.
It keeps one open issue listing what changed or couldn't be read.
