"""伏せた2稿の比較を、実モデルの判定役で行う（開発用。1組につき2回呼ぶ）。

    python evals/duel/judge.py calibrate 出力.json        良い稿と、わざと劣化させた稿の4組
    python evals/duel/judge.py round 組の一覧.json 出力.json   [{"work","scene","a","b"}]
"""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "skills/zenith-novel/scripts"))
from zenith_engine.connect.models import claude  # noqa: E402
from zenith_engine.judge import duel  # noqa: E402
from zenith_engine.store import Work  # noqa: E402

MODEL, EFFORT = "opus", "medium"


def pair(p):
    work = Work(ROOT / p["work"])
    texts = [(ROOT / p[k]).read_text(encoding="utf-8") for k in ("a", "b")]
    return p["scene"], duel.compare(duel.brief(work, work.card(p["scene"])), *texts, lambda prompt: claude(prompt, MODEL, EFFORT)["text"])


def main(mode, *args):
    if mode == "calibrate":
        rows = json.loads((HERE / "calibration/pairs.json").read_text(encoding="utf-8"))
        pairs = [dict(work="evals/bench/work" if k == "c04s1" else "examples/lost-property", scene=k, a=f"evals/duel/calibration/{k}.worse.txt", b=v["good"]) for k, v in rows.items()]
    else:
        pairs, args = json.loads(Path(args[0]).read_text(encoding="utf-8")), args[1:]
    with ThreadPoolExecutor(4) as pool:
        done = dict(pool.map(pair, pairs))
    tally = duel.tally(list(done.values()))
    Path(args[0]).write_text(json.dumps(dict(judge=f"{MODEL}・{EFFORT}", calls=2 * len(done), tally=tally, pairs=done), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally, ensure_ascii=False))
    for key, r in done.items():
        print(key, r["winner"], "引用", r["quoted"], [(v["winner"], v["margin"], "先：" + v["first"], v["reason"]) for v in r["votes"]])


if __name__ == "__main__":
    main(*sys.argv[1:])
