"""Regression tests for compact prompts, bounded evidence reuse and NotebookLM packaging."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/zenith-novel"
sys.path.insert(0, str(SKILL / "scripts"))
from zenith_novel import scene, prompt, __version__

SAMPLE = SKILL / "scripts/zenith_novel/starter.json"

class OptimizationTests(unittest.TestCase):
    def test_compact_data_and_budget(self):
        for path in (SAMPLE, ROOT / "tests/data/v1-four-minutes/scene.json"):
            with self.subTest(path=path):
                doc = json.loads(path.read_text(encoding="utf-8"))
                task, _, barred = scene.prepare(doc)
                count = lambda text: len(text.encode())
                old, base = prompt.build(task, "gpt", 16000, count)
                short, ledger = prompt.build(task, "gpt", 16000, count, compact_mode=True)
                self.assertLess(ledger["bytes"], base["bytes"])
                self.assertEqual(ledger["baseline_bytes"], base["bytes"])
                self.assertEqual(ledger["compression"], "compact-rows")
                lines = short.splitlines()
                rows = [json.loads(line) for line in lines if line.startswith("[")]
                state = task["state"]
                self.assertEqual(rows[0], [state["series"], state["branch"], state["episode"],
                                           state["scope"], state["pov"]])
                people = [[who, p["name"], p["voice"], p["aim"], p["boundary"], p["address"]]
                          for who, p in state["cast"].items()]
                facts = []
                for src in task["sources"]:
                    f = json.loads(src["text"])
                    facts.append([f["slot"], f["id"], f["value"], f["layer"], f["known"], f["refs"], src["pin"]])
                beats = [[b["id"], b["actor"], b["action"], b.get("after", []), b.get("requires", []),
                          b.get("spend", {}), b.get("gain", {})] for b in state["beats"]]
                self.assertEqual(rows[1:], people + facts + beats)
                self.assertIn("残量[前,後]:" + json.dumps([state["before"], state["after"]],
                              ensure_ascii=False, separators=(",", ":")), short)
                for rule in task["must"] + task["accept"] + list(prompt.CRAFT):
                    self.assertIn(prompt.flat(rule), short)
                for term in barred:
                    self.assertNotIn(scene.norm(term), scene.norm(short))
                with self.assertRaisesRegex(ValueError, "budget"):
                    prompt.build(task, "gpt", 1, count, compact_mode=True)
                self.assertEqual(prompt.build(task, "gpt", 16000, count)[0], old)

    def test_reused_evidence_never_crosses_invocations(self):
        doc = json.loads(SAMPLE.read_text(encoding="utf-8"))
        row = doc["facts"][2]
        doc["facts"] = [dict(row, id=f"f{i}", key=f"k{i}") for i in range(100)]
        with patch.object(scene, "norm", wraps=scene.norm) as norm:
            selected, _, _, excluded = scene.resolve(doc)
            self.assertEqual(len(selected), 100)
            self.assertEqual(norm.call_count, 4)
        doc["sources"]["S2"]["origin"] = doc["sources"]["S1"]["origin"]
        selected, _, _, excluded = scene.resolve(doc)
        self.assertFalse(selected)
        self.assertEqual(excluded["insufficient"], 100)
        doc["strict"] = False
        self.assertEqual(len(scene.resolve(doc)[0]), 100)

    def test_notebooklm_standalone_notice(self):
        standalone = (ROOT / "notebooklm/ZENITH-Novel-NotebookLM.md").read_text(encoding="utf-8")
        license_text = (SKILL / "LICENSE").read_text(encoding="utf-8").strip()
        self.assertIn(license_text, standalone)
        self.assertIn(__version__, standalone)
        for marker in ("FAST", "STRICT", "REVISE", "EVIDENCE", "SCRIPT", "SAVE", "UNKNOWN", "未測定"):
            self.assertIn(marker, standalone)
        # Keep a small standalone source rather than duplicating the entire reference corpus.
        self.assertLess(len(standalone.encode()), 16000)
