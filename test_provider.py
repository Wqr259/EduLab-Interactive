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

    def test_default_uses_session_only(self):
        os.environ.pop("EDULAB_PROVIDER")
        with patch.object(server, "codex_cli") as cli, patch.object(
                server, "session_answer", return_value="ok") as session:
            self.assertEqual(server.request_answer("", "", [], "job", False), "ok")
            session.assert_called_once()
            cli.assert_not_called()
        self.adapter.answer.assert_not_called()

    def test_session_files(self):
        image = self.root / "source.png"
        image.write_bytes(b"image")
        task = self.root / "pending" / "job"

        def respond(_):
            self.assertEqual((task / "request.txt").read_text("utf8"), "prompt")
            self.assertEqual((task / "image-001.png").read_bytes(), b"image")
            (task / "answer.tmp").write_text("answer", "utf8")
            (task / "answer.tmp").rename(task / "answer.txt")

        with patch.object(server.time, "sleep", respond):
            self.assertEqual(server.session_answer("prompt", [image], "job"), "answer")
        self.assertFalse(task.exists())

    def test_timeout_removes_pending_files(self):
        with self.assertRaisesRegex(RuntimeError, "超时"):
            server.session_answer("prompt", [], "job", timeout=0)
        self.assertFalse((self.root / "pending" / "job").exists())

    def test_busy_port_gets_new_instance(self):
        with server.ThreadingHTTPServer((server.HOST, 0), server.Handler) as old:
            with patch.object(server, "PORT", old.server_port), patch.object(server, "URL", ""):
                with server.bind_server() as new:
                    self.assertNotEqual(new.server_port, old.server_port)
                    self.assertEqual(server.URL, f"http://{server.HOST}:{new.server_port}")

    def test_unknown_mode_never_switches(self):
        os.environ["EDULAB_PROVIDER"] = "unknown"
        with self.assertRaisesRegex(RuntimeError, "未知"):
            server.request_answer("", "", [], "job", False)
        self.adapter.answer.assert_not_called()

    def test_explicit_codex(self):
        os.environ["EDULAB_PROVIDER"] = "codex"
        with patch.object(server, "codex_cli", return_value=["mock"]), patch.object(
                server, "stream_answer", return_value="ok"):
            self.assertEqual(server.request_answer("", "", [], "job", False), "ok")
        self.adapter.answer.assert_not_called()
