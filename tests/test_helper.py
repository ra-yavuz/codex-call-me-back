import os
from pathlib import Path
import socket
import subprocess
import tempfile
import threading
import json
import unittest

CLI = Path(__file__).resolve().parents[1] / "bin/call-me-back"


class Routing(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.home = Path(work.name)
        self.runtime = self.home / "codex-call-me-back"
        self.runtime.mkdir()
        self.env = dict(os.environ, CODEX_THREAD_ID="example", XDG_RUNTIME_DIR=work.name)
        self.messages = []
        # Exercise the real CLI and sockets, keeping the desktop audio server out.
        pactl = self.home / "pactl"
        pactl.write_text("""#!/bin/sh
if [ "$1" = get-default-sink ]; then echo virtual
else echo '[{"name":"virtual","mute":false,"volume":{"mono":{"value":1}}}]'; fi
""")
        pactl.chmod(0o700)
        self.env["PATH"] = work.name + os.pathsep + self.env["PATH"]

    def serve(self, name, states):
        server = socket.socket(socket.AF_UNIX)
        server.bind(str(self.runtime / (name + ".sock")))
        server.listen()
        server.settimeout(3)

        def reply():
            with server:
                for state in states:
                    conn, _ = server.accept()
                    with conn, conn.makefile() as data:
                        self.messages.append(json.load(data))
                        conn.sendall(state.encode())

        worker = threading.Thread(target=reply)
        worker.start()
        self.addCleanup(worker.join)

    def cli(self, *args, data=""):
        return subprocess.run([CLI, *args], text=True, capture_output=True,
                              input=data, env=self.env, timeout=6)

    def test_update_then_close(self):
        self.serve("one", ["idle", "starting", "active", "idle"])
        result = self.cli("--brief", data="It passed.\nOnly one test ran.")
        self.assertEqual(result.stdout, "closed\n", result.stderr)
        self.assertEqual(self.messages[1], dict(thread_id="example", action="start",
                         opening="It passed.", context="Only one test ran."))

    def test_ambiguous_or_missing_never_opens(self):
        self.assertNotEqual(self.cli(data="Hello").returncode, 0)
        self.serve("one", ["idle"])
        self.serve("two", ["idle"])
        self.assertNotEqual(self.cli(data="Hello").returncode, 0)
        self.assertEqual([m["action"] for m in self.messages], ["status", "status"])

    def test_different_thread(self):
        self.serve("other", ["wrong_thread"])
        self.assertNotEqual(self.cli(data="Hello").returncode, 0)
        self.assertEqual(len(self.messages), 1)

    def test_handoff(self):
        self.serve("one", ["active", "speaking", "closing", "idle"])
        result = self.cli("--handoff", data="I'll call back.")
        self.assertEqual(result.stdout, "closed\n", result.stderr)
        self.assertEqual(self.messages[1]["action"], "handoff")
