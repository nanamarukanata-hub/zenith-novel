"""ZENITH Measure: deterministic paired evaluation of supplied draft files."""
from .scene import fields, label, names, require
from .prose import brief
from .binding import read_text
from pathlib import Path

def compare(doc, root):
    fields(doc, "schema cases")
    require(type(doc["schema"]) is int and doc["schema"] == 1, "expected benchmark schema 1")
    cases = doc["cases"]
    require(isinstance(cases,list) and 0 < len(cases) <= 1000, "invalid benchmark size")
    root = Path(root).resolve()
    ids, results = set(), []
    def read(rel):
        label(rel)
        path = Path(rel)
        require(not path.is_absolute() and ".." not in path.parts, "unsafe draft path")
        full = (root / path).resolve(strict=True)
        require(full.is_relative_to(root) and full == root / path, "unsafe draft path")
        return read_text(full)
    for c in cases:
        fields(c,"id baseline candidate","person length forbid must")
        key = label(c["id"])
        require(key not in ids, "duplicate benchmark case")
        ids.add(key)
        person = c.get("person")
        require(person in (None,"first","third"), "invalid person")
        length = c.get("length")
        require(length is None or (isinstance(length,list) and len(length)==2 and
                all(type(n) is int for n in length) and 0 < length[0] <= length[1]), "invalid length")
        banned, must = names(c.get("forbid",[])), names(c.get("must",[]))
        scores = []
        for source in ("baseline","candidate"):
            text = read(c[source])
            violations = len(brief(text,person,length,banned)) + sum(word not in text for word in must)
            scores.append(dict(violations=violations,bytes=len(text.encode("utf-8"))))
        a,b = scores
        results.append(dict(id=key, baseline=a,candidate=b, verdict="win" if b["violations"] < a["violations"]
                        else "loss" if b["violations"] > a["violations"] else "tie"))
    return dict(cases=results,wins=sum(r["verdict"]=="win" for r in results),
                losses=sum(r["verdict"]=="loss" for r in results),ties=sum(r["verdict"]=="tie" for r in results),
                metric="mechanical_constraints_only",literary_quality="not_measured")
