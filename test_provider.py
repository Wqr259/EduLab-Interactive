"""Offline checks. Never start a model process or use saved lessons."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import server


class ProviderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.adapter = Mock()
        (self.root / "provider_local.py").touch()
        for change in (patch.dict(os.environ, EDULAB_PROVIDER="local"),
                       patch.dict(sys.modules, provider_local=self.adapter),
                       patch.multiple(server, ROOT=self.root, OUTPUT=self.root, JOBS={})):
            change.start()
            self.addCleanup(change.stop)

    def test_multimodal_thread(self):
        def answer(*, prompt, images, followup, preview):
            received = [path.read_bytes() for path in images]
            if followup:
                self.assertEqual(received, [b"A", b"B", b"C"])
                self.assertIn("first", prompt)
                return "reply <b>text</b>"
            self.assertEqual(received, [b"A", b"B"])
            preview("<main>first</main>")
            return '<html><main>first</main><aside id="visual"></aside></html>'

        self.adapter.answer.side_effect = answer
        root = self.root / ("a" * 32)
        server.generate("test", [b"A", b"B"], root, [])
        self.assertTrue(server.progress(server.JOBS[root.name])["drawing"])
        original = (root / "index.html").read_bytes()
        for name, files in [("b", [b"C"]), ("c", [])]:
            dest = self.root / (name * 32)
            server.generate("why", files, dest, server.conversation(root.name if files else "b" * 32))
            self.assertIn("&lt;b&gt;", (dest / "index.html").read_text("utf8"))
        self.assertEqual(original, (root / "index.html").read_bytes())
        self.assertEqual(len(server.conversation("c" * 32)), 3)

    def test_error_no_fallback(self):
        self.adapter.answer.side_effect = RuntimeError("private-data")
        with self.assertRaisesRegex(RuntimeError, "本机 AI 调用失败") as exc:
            server.request_answer("", "", [], "job", False)
        self.assertNotIn("private-data", str(exc.exception))
        self.adapter.answer.assert_called_once()

    def test_missing_adapter(self):
        (self.root / "provider_local.py").unlink()
        with self.assertRaisesRegex(RuntimeError, "AI_SETUP"):
            server.request_answer("", "", [], "job", False)

    def test_default(self):
        os.environ.pop("EDULAB_PROVIDER")
        with patch.object(server, "codex_cli", return_value=["mock"]), patch.object(
                server, "stream_answer", return_value="ok"):
            self.assertEqual(server.request_answer("", "", [], "job", False), "ok")
        self.adapter.answer.assert_not_called()
