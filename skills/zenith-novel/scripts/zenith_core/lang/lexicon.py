"""言い換えと読みの小さな辞書。作品ごとの語（canon の words）を上に重ねる。"""
from functools import lru_cache
from pathlib import Path
import re

from ..base import norm
from .kana import hira


@lru_cache(maxsize=1)
def groups():
    out = []
    for line in (Path(__file__).parent / "lexicon.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            head, read, rest = re.fullmatch(r"([^（]+)（([^）]+)）(.*)", line).groups()
            out.append((norm(head), read, tuple(norm(w) for w in rest.split())))
    return out


class Lexicon:
    def __init__(self, words=()):
        self.same, self.read = {}, {}
        for head, read, rest in groups():
            self._group(head, read, rest)
        for row in words:
            self._group(norm(row["w"]), hira(row.get("read", "")), tuple(norm(w) for w in row.get("same", [])))
        self.longest = max(map(len, [*self.same, *self.read]), default=1)

    def _group(self, head, read, rest):
        for word in (head, *rest):
            self.same.setdefault(word, {}).update({w: (0.7 if word == head or w == head else 0.45) for w in (head, *rest) if w != word})
        if read:
            self.read.setdefault(hira(norm(read)), []).append(head)

    def find(self, text):
        """文中に出る見出し語を、長いものから重ならずに拾う。読みだけの語（カネ）も拾う。"""
        text, out, i = norm(text), [], 0
        plain = hira(text)
        while i < len(text):
            for size in range(min(self.longest, len(text) - i), 0, -1):
                part = text[i:i + size]
                if part in self.same:
                    out.append((part, i, i + size, [part]))
                    i += size
                    break
                kana = plain[i:i + size]
                # 仮名1字の読みは助詞と区別できない。
                if size >= 2 and kana in self.read and (re.fullmatch(r"[ァ-ヶー]+", part) or size >= 3):
                    out.append((part, i, i + size, self.read[kana]))
                    i += size
                    break
            else:
                i += 1
        return out

    def expand(self, text):
        """検索語を、言い換えと読みで広げる。語 → 重み。"""
        out = {}
        for part, _, _, heads in self.find(text):
            for head in heads:
                out[head] = max(out.get(head, 0), 1.0 if head == part else 0.8)
                for word, weight in self.same.get(head, {}).items():
                    out[word] = max(out.get(word, 0), weight)
        return out

    def key(self, word):
        """同じ群の語なら同じ札になる集合。"""
        word = norm(word)
        return {word, *self.same.get(word, {})}
