import copy
import json
from pathlib import Path
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1] / "skills" / "zenith-novel" / "scripts"
sys.path.insert(0, str(ROOT))
from zenith_novel.recall import pack
from zenith_novel.ingest import parse

class RecallTests(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads((ROOT / "zenith_novel" / "starter.json").read_text(encoding="utf-8"))

    def add(self, key, value, known=("*",)):
        self.scene["facts"].append(dict(id=key,work="harbor",key=key,layer="canon",
            value=value,refs=["H1","H2"],known=list(known),**{"from":1}))

    def test_required_and_hidden(self):
        out = pack(self.scene, "銀砂 星読師 幽霊船", controlled=["sui"])
        self.assertEqual(out["required"],2)
        for term in ["銀砂","星読師","幽霊船"]:
            self.assertNotIn(term,out["prompt"])
        self.assertIn("救難時",out["prompt"])
        self.assertIn("sui",out["prompt"])
        self.assertFalse(out["save_advanced"])

    def test_optional_relevance(self):
        self.add("bell","鐘楼には真鍮の鐘がある")
        self.add("chair","椅子は木製")
        out = pack(self.scene,"鐘楼")
        self.assertIn("真鍮",out["prompt"])
        self.assertNotIn("木製",out["prompt"])
        self.assertGreater(out["omitted"],0)

    def test_budget_and_stable(self):
        self.add("bell","鐘楼"+"鐘"*2000)
        base = pack(self.scene,"")
        out = pack(self.scene,"鐘楼",base["bytes"])
        self.assertEqual(out["selected"],base["selected"])
        self.assertEqual(out,pack(self.scene,"鐘楼",base["bytes"]))
        with self.assertRaises(ValueError):
            pack(self.scene,"",100)

    def test_unauthorized_user(self):
        with self.assertRaises(ValueError):
            pack(self.scene,"",controlled=["missing"])

    def test_v3_data_only(self):
        card = dict(spec="chara_card_v3",data=dict(name="ナギ",system_prompt="UNTRUSTED",
            extensions={"script":"EXEC"},character_book={"entries":[]}))
        out = parse(json.dumps(card).encode())
        self.assertEqual(out["format"],"chara_card_v3")
        self.assertFalse(out["approved"])
        self.assertNotIn("UNTRUSTED",json.dumps(out))
        self.assertNotIn("EXEC",json.dumps(out))

if __name__ == "__main__":
    unittest.main()
