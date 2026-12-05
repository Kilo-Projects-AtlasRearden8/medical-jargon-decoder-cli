"""Offline tests for the jargon decoder CLI.

Uses a mocked HTTP endpoint — no network, no API keys.
"""

from __future__ import annotations

import io
import json
import unittest
from unittest import mock

import urllib.request

from decoder_cli.client import DEFAULT_ENDPOINT, DEFAULT_MODEL, DecoderClient, DecodeResult
import decoder_cli.client as client_module
from decoder_cli.cli import DISCLAIMER, main


class FakeResponse:
    """Fake urllib response for a successful chat-completions call."""

    def __init__(self, content: str) -> None:
        self._body = json.dumps(
            {"choices": [{"message": {"content": content}}]}
        ).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class DecoderClientTests(unittest.TestCase):
    def test_decode_returns_rewrite(self):
        captured = {}

        def fake_open(request, timeout=None):
            captured["url"] = request.full_url
            captured["method"] = request.method
            captured["body"] = json.loads(request.data.decode("utf-8"))
            captured["headers"] = dict(request.header_items())
            return FakeResponse("You have high cholesterol.")

        with mock.patch.object(urllib.request, "urlopen", side_effect=fake_open):
            result = DecoderClient().decode("LDL 162 mg/dL.")

        self.assertEqual(result.plain_english, "You have high cholesterol.")
        self.assertEqual(result.model, DEFAULT_MODEL)
        self.assertEqual(result.endpoint, DEFAULT_ENDPOINT)
        self.assertEqual(captured["method"], "POST")
        content_types = [
            v for k, v in captured["headers"].items()
            if k.lower() == "content-type"
        ]
        self.assertEqual(content_types, ["application/json"])
        self.assertEqual(captured["body"]["model"], DEFAULT_MODEL)
        self.assertFalse(captured["body"]["stream"])
        self.assertIn("LDL 162 mg/dL", captured["body"]["messages"][1]["content"])
        self.assertEqual(
            captured["body"]["messages"][0]["role"], "system"
        )

    def test_decode_custom_endpoint_and_model(self):
        def fake_open(request, timeout=None):
            return FakeResponse("plain english")

        with mock.patch.object(urllib.request, "urlopen", side_effect=fake_open):
            client = DecoderClient(
                endpoint="http://localhost:1234/v1/chat/completions",
                model="mistral",
            )
            result = client.decode("note text")

        self.assertEqual(result.endpoint, "http://localhost:1234/v1/chat/completions")
        self.assertEqual(result.model, "mistral")

    def test_decode_invalid_json_raises(self):
        class BadJson:
            def read(self):
                return b"{not json"

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        with mock.patch.object(urllib.request, "urlopen", return_value=BadJson()):
            with self.assertRaises(client_module.DecoderError):
                DecoderClient().decode("note text")

    def test_decode_unexpected_shape_raises(self):
        # Return a valid JSON body with no choices.
        class EmptyBody:
            def read(self):
                return json.dumps({}).encode("utf-8")

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        with mock.patch.object(urllib.request, "urlopen", return_value=EmptyBody()):
            with self.assertRaises(client_module.DecoderError):
                DecoderClient().decode("note text")


class CliTests(unittest.TestCase):
    def run_cli(self, argv, monkeypatched_decode=None):
        stdout = io.StringIO()
        stderr = io.StringIO()

        def fake_decode(self, text):
            return monkeypatched_decode or DecodeResult(
                plain_english="You have high cholesterol.",
                model=self.model,
                endpoint=self.endpoint,
            )

        with mock.patch.object(
            client_module.DecoderClient, "decode", new=fake_decode
        ):
            with mock.patch("sys.stdout", stdout), mock.patch("sys.stderr", stderr):
                try:
                    code = main(argv)
                except SystemExit as exc:
                    code = int(exc.code)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_help_exits_zero(self):
        code, out, err = self.run_cli(["--help"])
        self.assertEqual(code, 0)
        self.assertIn("plain English", out + err)

    def test_version_exits_zero(self):
        code, out, err = self.run_cli(["--version"])
        self.assertEqual(code, 0)
        self.assertIn("0.1.0", out + err)

    def test_text_input_prints_result_and_disclaimer(self):
        code, out, err = self.run_cli(
            ["--text", "LDL 162 mg/dL", "--endpoint", "http://mock", "--model", "test-model"]
        )
        self.assertEqual(code, 0)
        self.assertIn("You have high cholesterol.", out)
        self.assertIn("EDUCATION ONLY — NOT MEDICAL ADVICE", out)
        self.assertIn("test-model", out)
        self.assertIn("http://mock", out)

    def test_empty_input_fails(self):
        code, out, err = self.run_cli(["--text", "   "])
        self.assertEqual(code, 1)
        self.assertIn("empty", err.lower())

    def test_missing_input_fails(self):
        code, out, err = self.run_cli([])
        self.assertEqual(code, 2)  # argparse error

    def test_disclaimer_is_present_in_module(self):
        self.assertIn("NOT MEDICAL ADVICE", DISCLAIMER)


if __name__ == "__main__":
    unittest.main()
