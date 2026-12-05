"""HTTP client for the OpenAI-compatible decode endpoint.

No API keys, no secrets. Default endpoint is a local Ollama server.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Iterable

DEFAULT_ENDPOINT = "http://localhost:11434/v1/chat/completions"
DEFAULT_MODEL = "llama3"
DEFAULT_TIMEOUT = 60

SYSTEM_PROMPT = (
    "You rewrite doctors' notes and after-visit summaries into plain English "
    "for patients. Use short sentences and common words. Explain medical terms "
    "in simple language the first time they appear. Do not diagnose, do not "
    "give medical advice, do not change the meaning of the note, and do not "
    "invent facts. If something is unclear, say so plainly. End with a short "
    "list of questions the patient may want to ask their care team."
)


@dataclass
class DecodeResult:
    plain_english: str
    model: str
    endpoint: str


class DecoderClient:
    """Small stdlib HTTP client for an OpenAI-compatible chat-completions API."""

    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        model: str = DEFAULT_MODEL,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        self.endpoint = endpoint
        self.model = model
        self.timeout = timeout

    def decode(self, text: str) -> DecodeResult:
        """Send ``text`` to the endpoint and return the plain-English rewrite."""
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            "temperature": 0.3,
            "stream": False,
        }
        data = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        request = urllib.request.Request(
            self.endpoint, data=data, headers=headers, method="POST"
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:  # pragma: no cover - network path
            raise DecoderError(
                f"could not reach decode endpoint {self.endpoint}: {exc}"
            ) from exc
        except json.JSONDecodeError as exc:  # pragma: no cover - network path
            raise DecoderError(
                f"endpoint {self.endpoint} returned invalid JSON: {exc}"
            ) from exc

        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise DecoderError(
                f"endpoint {self.endpoint} returned unexpected response: {body!r}"
            ) from exc

        return DecodeResult(
            plain_english=str(content).strip(),
            model=self.model,
            endpoint=self.endpoint,
        )


class DecoderError(RuntimeError):
    """Raised when the decode endpoint cannot be used."""


def iter_input_lines(text: str) -> Iterable[str]:
    """Yield non-empty stripped lines of ``text``."""
    for line in text.splitlines():
        line = line.strip()
        if line:
            yield line
