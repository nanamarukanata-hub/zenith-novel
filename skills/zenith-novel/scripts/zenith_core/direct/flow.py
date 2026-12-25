"""作品が、いまどの工程にあるか。保存せず、ファイルから毎回読み取る。会話が切れても続きから入れる。"""
from ..store.commit import drafts, drifted, tampered
from ..store.threads import audit
from ..store.timeline import tag


def accepted(work, branch=None):
    return {r["id"]: r for r in work.journal.live(work.lineage(branch)) if r["op"] == "accept"}


def overview(work):
    done = accepted(work)
    waiting = [c for c in work.cards.values() if c["id"] not in done]
    ledger = audit(work)
    alarms = []
    if work.journal.broken:
        alarms.append(f"journal.jsonl の {work.journal.broken}行目が書き換えられている")
    if drifted(work):
        alarms.append("canon/ が承認の手続きを通らずに変わっている。作者の変更なら `zenith adopt --seal`")
    alarms += [f"{k} の確定稿が、確定した時から変わっている" for k in tampered(work)]
    out = dict(title=work.config["title"], branch=work.branch, people=len(work.people), facts=len(work.facts), scenes=f"{len(done)}/{len(work.cards)}",
               chars=sum(r["draft"]["chars"] for r in done.values()))
    if alarms:
        out["警告"] = alarms
    if ledger["findings"]:
        out["伏線"] = [dict(id=f["thread"], rule=f["rule"], at=tag(f["at"])) for f in ledger["findings"][:8]]
    out["next"] = step(work, waiting)
    return out


def step(work, waiting):
    if not work.people:
        return dict(do="people", note="人物と事実の案を作る")
    if not waiting:
        return dict(do="cards", note="次の場面カードを作る")
    card = waiting[0]
    past = drafts(work, card["id"])
    return dict(scene=card["id"], do="write" if not past else "check", draft=past[-1].name if past else None)
