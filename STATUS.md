# STATUS — jargon-decoder

## What was built

A small, local-first Python CLI (`jargon-decoder`) that rewrites doctors' notes
and after-visit summaries into plain English using a configurable OpenAI-compatible
endpoint (default: Ollama at `http://localhost:11434/v1/chat/completions`). It
prints a prominent education-only disclaimer: **this is not medical advice.**

Package: `decoder_cli` (modules `client.py`, `cli.py`), console script
`jargon-decoder`, MIT licensed, copyright Asdale Dynamics, LLC.

## Files

- `idea.md` — problem framing and build verdict (VERDICT: BUILD)
- `README.md` — usage, example, disclaimer, tests, license, credits
- `LICENSE` — MIT, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`
- `pyproject.toml` — project metadata + `jargon-decoder` console script entry point
- `decoder_cli/__init__.py` — package marker, version 0.1.0
- `decoder_cli/client.py` — stdlib HTTP client for the decode endpoint
- `decoder_cli/cli.py` — argparse CLI (--text/--input/--stdin, --output,
  --endpoint, --model, education-only disclaimer)
- `tests/test_decoder.py` — offline tests using a mocked HTTP endpoint
- `STATUS.md` — this file

## How to run it

Prerequisites: Python 3.8+. No third-party Python packages required.

1. Install (from this folder):
   ```bash
   pip install .
   ```
   (Use a venv if your system Python is externally managed.)

2. Start a local LLM (default Ollama):
   ```bash
   ollama serve
   ollama pull llama3
   ```

3. Decode a note:
   ```bash
   jargon-decoder decode --input after-visit-summary.txt
   jargon-decoder decode --input notes.txt --output plain-english.txt
   jargon-decoder decode --text "LDL cholesterol 162 mg/dL"
   cat notes.txt | jargon-decoder decode --stdin
   ```

4. Different endpoint/model:
   ```bash
   jargon-decoder decode --input notes.txt \
     --endpoint http://localhost:1234/v1/chat/completions --model mistral
   ```

## Verification results

- `python3 -m pytest` — 10 passed, 0 failed (offline; mock endpoint, no network,
  no API keys)
- `python3 -m unittest discover -s tests` — all tests pass
- `pip install .` into a clean venv — installs successfully
- `jargon-decoder --help` / `--version` — runs, exit code 0
- `jargon-decoder decode --text "..."` — prints plain-English rewrite with the
  education-only disclaimer

No secrets, API keys, or personal data in any file. No `.github/workflows`
directory. No stubs, TODOs, or placeholder content.

## Known gaps

- Requires a running OpenAI-compatible LLM (default Ollama) to actually rewrite
  text; the CLI validates input and reports connection errors clearly but cannot
  produce output without a model server.
- No integration test against a real Ollama instance (tests are fully mocked by
  design, per the no-keys/no-network requirement).
- Single model call per run; no batching of multiple notes.
- Disclaimer can be suppressed via `--no-disclaimer` (hidden flag) for testing
  only; default behavior always includes it.
