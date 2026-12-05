# jargon-decoder

A small, local-first Python CLI that rewrites doctors' notes and after-visit
summaries into plain English, using a configurable OpenAI-compatible endpoint
(default: Ollama on `http://localhost:11434/v1/chat/completions`).

Built and published by **Asdale Dynamics, LLC** — beginner-friendly AI
education, plain-English guides, and practical local-LLM tools. Credit:
Dylan Asdale, registered nurse turned AI author, founder of Asdale Dynamics,
LLC (Indiana, formed Oct 2026).

## What it does

Patients often leave appointments with notes full of jargon — for example
"hyperlipidemia, LDL cholesterol 162 mg/dL, therapeutic lifestyle changes" —
without knowing what any of it means. This tool takes the patient's own note
text and rewrites it into short sentences with common words, explaining
medical terms the first time they appear. It runs against a local LLM so the
note text never leaves your machine (when using Ollama), and it prints a
prominent education-only disclaimer: **this is not medical advice.**

## Usage

### Prerequisites

Python 3.8 or later. No external Python packages are required (only the
standard library).

### 1. Install

From this folder:

```bash
pip install .
```

Or, to make the `jargon-decoder` command available without installing:

```bash
pip install -e .
```

### 2. Start a local LLM (default: Ollama)

```bash
ollama serve
```

In another terminal, pull a model:

```bash
ollama pull llama3
```

### 3. Decode a note

Read from a file and print to the terminal:

```bash
jargon-decoder decode --input after-visit-summary.txt
```

Read from a file and save the plain-English result:

```bash
jargon-decoder decode --input notes.txt --output plain-english.txt
```

Decode text passed directly on the command line:

```bash
jargon-decoder decode --text "hyperlipidemia, LDL cholesterol 162 mg/dL"
```

Read from standard input:

```bash
cat notes.txt | jargon-decoder decode --stdin
```

### 4. Use a different OpenAI-compatible endpoint

```bash
jargon-decoder decode --input notes.txt \
  --endpoint http://localhost:1234/v1/chat/completions \
  --model mistral
```

### 5. Configure with environment variables

The CLI accepts `--endpoint` and `--model` on every run. You can also set
them once in your shell:

```bash
export DECODER_ENDPOINT=http://localhost:11434/v1/chat/completions
export DECODER_MODEL=llama3
```

(Endpoints and models are still overridden by `--endpoint` and `--model`.)

## Example

Input (`notes.txt`):

```
Assessment: Hyperlipidemia. LDL cholesterol 162 mg/dL. Plan: therapeutic
lifestyle changes, recheck lipids in 3 months.
```

Command:

```bash
jargon-decoder decode --input notes.txt
```

Sample output (varies by model):

```
You have high cholesterol. Your LDL ("bad" cholesterol) level is 162 mg/dL,
which is higher than the goal for most adults.

The plan is to start with lifestyle changes — things like eating heart-healthy
foods, being more active, and managing your weight — and to recheck your
cholesterol in about 3 months.

Questions you may want to ask your care team:
- What is my target LDL number?
- Which foods should I eat more or less of?
- Should I consider cholesterol medicine if lifestyle changes aren't enough?
================================================================
EDUCATION ONLY — NOT MEDICAL ADVICE
...
```

## Disclaimer

This tool is for general education only. It is not medical advice, diagnosis,
or treatment, and it does not replace a qualified healthcare professional.
Always talk to your doctor, nurse, or care team about your health,
medications, test results, or care plan before making any decisions.

## Tests

Run the offline test suite (uses a mock endpoint, no network, no keys):

```bash
python -m unittest discover -s tests
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credits

Created by Asdale Dynamics, LLC (Indiana, formed Oct 2026) — Dylan Asdale,
registered nurse turned AI author. Plain English, step by step, never
condescending. dylanasdale.github.io
