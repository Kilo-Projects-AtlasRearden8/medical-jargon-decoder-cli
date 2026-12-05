"""Command-line interface for the jargon decoder."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .client import DEFAULT_ENDPOINT, DEFAULT_MODEL, DecodeResult, DecoderClient

DISCLAIMER = (
    "\n"
    "================================================================\n"
    "EDUCATION ONLY — NOT MEDICAL ADVICE\n"
    "----------------------------------------------------------------\n"
    "This rewrite is for general education only. It is not medical\n"
    "advice, diagnosis, or treatment, and it does not replace a\n"
    "qualified healthcare professional. Always talk to your doctor,\n"
    "nurse, or care team about your health, medications, test results,\n"
    "or care plan before making any decisions.\n"
    "================================================================\n"
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jargon-decoder",
        description=(
            "Rewrite doctors' notes and after-visit summaries into plain "
            "English using a local OpenAI-compatible LLM (default Ollama). "
            "Education only — never medical advice."
        ),
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s 0.1.0"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Note text to decode, passed directly.")
    group.add_argument(
        "--input", help="Path to a file containing the note text to decode."
    )
    group.add_argument(
        "--stdin", action="store_true", help="Read note text from standard input."
    )
    parser.add_argument(
        "--output", help="Path to write the plain-English result (default: print)."
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help=f"OpenAI-compatible chat-completions endpoint (default: {DEFAULT_ENDPOINT}).",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model name to use (default: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--no-disclaimer",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    return parser


def read_input(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if args.input is not None:
        with open(args.input, "r", encoding="utf-8") as handle:
            return handle.read()
    if args.stdin:
        return sys.stdin.read()
    raise SystemExit("no input provided: use --text, --input, or --stdin")


def format_output(result: DecodeResult, include_disclaimer: bool) -> str:
    lines: List[str] = []
    lines.append(result.plain_english)
    if include_disclaimer:
        lines.append(DISCLAIMER)
    lines.append(
        f"\nDecoded with model '{result.model}' at {result.endpoint}\n"
    )
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    text = read_input(args)
    if not text.strip():
        print("error: input text is empty", file=sys.stderr)
        return 1

    client = DecoderClient(endpoint=args.endpoint, model=args.model)
    try:
        result = client.decode(text)
    except Exception as exc:  # network/model errors are user-facing here
        print(f"error: {exc}", file=sys.stderr)
        return 1

    output = format_output(result, include_disclaimer=not args.no_disclaimer)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(output)
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
