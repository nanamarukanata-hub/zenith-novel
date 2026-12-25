from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/zenith-novel/scripts"
sys.path.insert(0, str(SCRIPTS))
from zenith_engine.base import load, save  # noqa: E402
from zenith_engine.store import create  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.root = Path(box.name) / "w"
        create(self.root, "試し")
        save(self.root / "canon/a.json", {"people": {"a": {"name": "朝倉"}}})


class Guard(Base):
    def ask(self, name, given, **more):
        run = subprocess.run([sys.executable, str(ROOT / "hooks/guard.py"), "tool"], input=json.dumps(dict(tool_name=name, tool_input=given, cwd=str(self.root), **more)),
                             capture_output=True, encoding="utf-8", timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)["hookSpecificOutput"]["permissionDecision"] if run.stdout else None

    def test_canon_and_accepted_are_kept(self):
        for target in ("canon/a.json", "accepted/s.txt", "journal.jsonl", str(self.root / "rights.jsonl"), "plan/../canon/a.json"):
            self.assertEqual(self.ask("Write", {"file_path": target}), "deny", target)
        for target in ("plan/s.json", "plan/proposals/x.json", "drafts/s.r1.txt", "/tmp/canon/a.json"):
            self.assertIsNone(self.ask("Edit", {"file_path": target}), target)
        for command in ("zenith accept s", 'python3 "x/zenith.py" --work . adopt p.json', "zenith-novel revoke s", "cd w && zenith --work . retcon f"):
            self.assertEqual(self.ask("Bash", {"command": command}), "ask", command)
        for command in ("zenith status", "zenith next --ahead 1", "zenith --work ./w recall 弟が海に落ちた話 --at 7.1", "cd w && zenith take"):
            self.assertEqual(self.ask("Bash", {"command": command}), "allow", command)
        for command in ("zenith next; echo accept", "zenith status && rm -rf x", "zenith recall $(id)", "zenith status > x", "zenith check --file /etc/passwd", "zenith run --max-calls 3",
                        "zenith status\nid", "x/zenith status", "cat canon/a.json", "grep accept notes.txt"):
            self.assertIsNone(self.ask("Bash", {"command": command}), command)

    def test_roles_see_only_the_desk(self):
        role = {"agent_type": "zenith-novel:writer"}
        self.assertIsNone(self.ask("Read", {"file_path": "desk/s.r0.writer.md"}, **role))
        self.assertIsNone(self.ask("Write", {"file_path": "desk/s.r0.writer.answer.txt"}, **role))
        for name, given in (("Read", {"file_path": "canon/b.json"}), ("Read", {"file_path": "desk/done/x.md"}), ("Write", {"file_path": "desk/s.r0.writer.md"}),
                            ("Write", {"file_path": "drafts/s.r1.txt"}), ("Bash", {"command": "ls"}), ("Grep", {"pattern": "x"})):
            self.assertEqual(self.ask(name, given, **role), "deny", (name, given))
        self.assertIsNone(self.ask("Read", {"file_path": "canon/b.json"}, agent_type="Explore"))

    def test_start_tells_where_we_are(self):
        run = subprocess.run([sys.executable, str(ROOT / "hooks/guard.py"), "start"], input=json.dumps({"cwd": str(self.root)}), capture_output=True, encoding="utf-8", timeout=30)
        self.assertIn("試し", run.stdout)
        with tempfile.TemporaryDirectory() as empty:
            run = subprocess.run([sys.executable, str(ROOT / "hooks/guard.py"), "start"], input=json.dumps({"cwd": empty}), capture_output=True, encoding="utf-8", timeout=30)
            self.assertEqual((run.returncode, run.stdout), (0, ""))


class Roles(unittest.TestCase):
    def test_every_role_has_an_agent_with_the_same_limits(self):
        from zenith_engine.direct.tickets import ROLES
        self.assertEqual({p.stem for p in (ROOT / "agents").glob("*.md")}, set(ROLES))
        for path in (ROOT / "agents").glob("*.md"):
            head = path.read_text(encoding="utf-8").split("---")[1]
            self.assertIn(f"name: {path.stem}\n", head)
            self.assertIn("tools: Read, Write\n", head)
        hooks = load(ROOT / "hooks/hooks.json")["hooks"]
        self.assertEqual(set(hooks), {"SessionStart", "PreToolUse"})


class Bundle(unittest.TestCase):
    def test_the_engine_is_an_untouched_copy(self):
        """写しを手で直すと、次の作り直しで消える。直すなら zenith-engine の側で。"""
        folder, total, files = SCRIPTS / "zenith_engine", sha256(), {}
        for path in folder.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.name != "BUNDLE.json":
                files[path.relative_to(folder).as_posix()] = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for name, mark in sorted(files.items()):
            total.update(f"{name}\0{mark}\n".encode())
        note = load(folder / "BUNDLE.json")
        self.assertEqual((len(files), total.hexdigest()), (note["files"], note["sha256"]))


if __name__ == "__main__":
    unittest.main()
