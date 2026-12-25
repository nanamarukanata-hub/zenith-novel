"""自走。次の役の作業票を発行し、モデルを呼び、結果を検査して保存する。確定と採用は、しない。

呼び出し回数の上限は必須。--ahead を付けると、確定を待つ場面を仮に済んだとみなして、先の場面も書く。
"""
from datetime import datetime, timezone
import json

from ..base import ZenithError, read_text, require, save
from ..check import claims
from ..direct import flow, tickets
from ..direct.extract import document, prose
from ..store import Work
from ..store.commit import drafts, put
from .models import VIA

# 書く役と判定する役に、別の力加減を渡せるようにする。
DEFAULTS = {"writer": {"effort": "high"}, "reviser": {"effort": "medium"}, "verifier": {"effort": "medium"}, "reader": {"effort": "low"}, "architect": {"effort": "high"}}


def store(work, move, raw):
    """返事を、役に応じた場所へ保存する。"""
    role, key = move["role"], move.get("scene")
    if role == "writer":
        return dict(draft=put(work, key, prose(raw)).name)
    if role == "reviser":
        return flow.patch(work, key, document(raw))
    if role == "verifier":
        result = claims.file(work, work.card(key), read_text(drafts(work, key)[-1]), document(raw))
        return dict(status=result["status"], findings=[f"{f['title']}：{f['detail']}" for f in result["findings"]])
    doc = document(raw)
    require(isinstance(doc, dict), "設計の返事がオブジェクトではない")
    if move.get("task") == "people":
        save(work.root / "plan/proposals/first.json", doc)
        return dict(proposal="first.json")
    card, extra = doc.get("card", doc), {k: v for k, v in (doc.get("proposal") or {}).items() if v}
    if extra:
        # 正本の採用を待つ間、カードは提案の隣に置いておく。
        save(work.root / f"plan/proposals/{card['id']}.json", extra)
        save(work.root / f"plan/proposals/held/{card['id']}.json", card)
        return dict(proposal=f"{card['id']}.json", held=card["id"])
    require(isinstance(card, dict) and card.get("id") not in work.cards, "同じ ID の場面がすでにある")
    path = work.root / f"plan/{card.get('id')}.json"
    save(path, card)
    try:
        Work(work.root).cards  # noqa: B018
    except ZenithError:
        path.unlink()
        raise
    return dict(card=card["id"])


def moves(work, ahead):
    """手を付けられる場面を、前から順に。"""
    first = flow.step(work)
    if first["role"] != "author" or "scene" not in first:
        return [first]
    waiting = [c for c in work.cards.values() if c["id"] not in flow.accepted(work)][:ahead + 1]
    return [flow.scene_step(work, c) for c in waiting]


def run(root, calls, via="claude", ahead=0, roles=None, plan=False, log=print, **options):
    require(calls >= 1, "--max-calls は1以上")
    roles, used, cost, tries, trail = roles or {}, 0, 0.0, {}, []
    while used < calls:
        work = Work(root)
        move = next((m for m in moves(work, ahead) if m["role"] != "author"), None)
        if move is None or (move["role"] == "architect" and not plan):
            break
        name = (move.get("scene"), move["role"])
        tries[name] = tries.get(name, 0) + 1
        if tries[name] > flow.ROUNDS:
            trail.append(dict(scene=move.get("scene"), role=move["role"], result=f"{flow.ROUNDS}回で直らないため、止めた"))
            break
        setting = {**DEFAULTS.get(move["role"], {}), **options, **roles.get(move["role"], {})}
        log(f"[{used + 1}/{calls}] {tickets.ROLES[move['role']]}　{move.get('scene', '')}　{move['why']}")
        used += 1
        try:
            answer = VIA[via](flow.ticket(work, move), **setting)
            cost += answer["cost"] or 0
            result = store(work, move, answer["text"])
        except ZenithError as error:
            result = dict(error=str(error))
            answer = {"out": None}
        trail.append(dict(scene=move.get("scene"), role=move["role"], result=result))
        with (work.root / "reports" / "run.jsonl").open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(dict(at=datetime.now(timezone.utc).isoformat(timespec="seconds"), via=via, model=setting.get("model"), out=answer["out"], **trail[-1]), ensure_ascii=False) + "\n")
        if "error" in result:
            log(f"    {result['error']}")
    work = Work(root)
    return dict(calls=used, cost_usd=round(cost, 4), trail=[dict(scene=t["scene"], role=t["role"], result=t["result"]) for t in trail],
                next=flow.step(work))
