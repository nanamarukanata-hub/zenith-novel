"""比較用。2.0 の作品とカードを、同じ中身のまま 1.7.0 の scene.json に写す。

    python evals/v1_scene.py 作品フォルダ 場面ID > scene.json
    python 1.7.0のスキル/scripts/zenith.py plan scene.json --format prompt
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/zenith-novel/scripts"))
from zenith_engine.store import View, Work  # noqa: E402
from zenith_engine.check.gap import planned  # noqa: E402

PERSON = {"first": "一人称", "third": "三人称"}


def scene(work, key, pool=None):
    card = work.card(key)
    view = View(work, card, planned(work, card["at"]))
    cast, chapter = set(card["cast"]), card["at"][0]
    facts = [f for f in work.facts.values() if pool is None or f["id"] in pool]
    needs = {n for b in card["beats"] for n in b.get("needs", [])}
    return dict(
        schema=1, series=work.config["title"], branch="main", episode=chapter, confirmed=chapter - 1, strict=False, scope={"w": chapter}, pov=card["pov"],
        goal=f"{card['goal']}　{card.get('turn', '')}", stop=card["stop"], balance="balanced", style=f"{PERSON[work.config['person']]}。{work.config['style']}",
        length=card.get("length", work.config["length"]), avoid=card.get("avoid", []), required=sorted({"w/" + k for k in [*card.get("use", []), *needs]}),
        cast={w: dict(name=work.name(w), voice=f"{'・'.join(work.people[w].get('self', []))}。{work.people[w].get('voice', '')}", aim=work.people[w].get("want", ""),
                      boundary=work.people[w].get("limit", ""), avoid=work.people[w].get("avoid", []),
                      address={t: c for t, c in work.people[w].get("calls", {}).items() if t in cast}) for w in card["cast"]},
        sources={"A": dict(kind="official", origin="作者", locator="設定")},
        facts=[dict(id=f["id"], work="w", key=f["id"], **{"from": 0}, layer="canon", value=f["text"], refs=["A"], seal=f.get("secret", {}).get("words", []),
                    known=[w for w in f.get("known", ["*"]) if w == "*" or w in cast]) for f in facts],
        stock=dict(view.stock_before),
        beats=[dict(id=b["id"], actor=b["who"], action=b["do"], marker=b.get("mark") or b["do"][:2], after=b.get("after", []), requires=["w/" + n for n in b.get("needs", [])],
                    spend=b.get("spend", {})) for b in card["beats"]])


if __name__ == "__main__":
    book = Work(sys.argv[1])
    print(json.dumps(scene(book, sys.argv[2], set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None), ensure_ascii=False, indent=1))
