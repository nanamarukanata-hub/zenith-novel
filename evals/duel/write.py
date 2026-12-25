"""比較用の稿を書かせる（開発用。1稿につき1回呼ぶ）。

    python evals/duel/write.py 指示書のフォルダ 出力フォルダ   指示書は 名前.old.txt と 名前.new.txt
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/zenith-novel/scripts"))
from zenith_engine.connect.models import claude  # noqa: E402
from zenith_engine.direct.extract import prose  # noqa: E402

MODEL, EFFORT = "opus", "high"


def main(source, target):
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)

    def one(path):
        name, arm = path.name.split(".")[:2]
        body = prose(claude(path.read_text(encoding="utf-8"), MODEL, EFFORT)["text"]).strip("\n") + "\n"
        (target / f"{name}.{dict(old='v1', new='v2')[arm]}.txt").write_text(body, encoding="utf-8")
        return name, arm, len(body)
    with ThreadPoolExecutor(6) as pool:
        for row in pool.map(one, sorted([*Path(source).glob("*.old.txt"), *Path(source).glob("*.new.txt")])):
            print(*row, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
