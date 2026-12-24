"""ZENITH Recall: budgeted scene facts for interactive Japanese fiction."""
import json
from .scene import prepare, norm, require, names

RP_RULES = (
    "RP：指定された人物の声・目的・知識・関係を守る。"
    "ユーザー担当人物の新たな発言・意思決定・内心を代行しない。"
    "行動結果は確定済みの条件に従い、次の選択を残す。"
    "成人向け主題は登場人物の年齢・合意・境界を確認し、利用先の規則に従う。"
)


def pack(doc, query, budget=16000, controlled=(), binding=None, related=False, history=None, vector=False):
    require(type(budget) is int and 0 < budget <= 1000000, "invalid byte budget")
    require(isinstance(query, str) and len(query) <= 4096, "invalid recall query")
    task, report, barred = prepare(doc, binding)
    controlled = names(list(controlled))
    require(set(controlled) <= doc["cast"].keys(), "unknown user-controlled character")
    task["must"] = task["must"] + [RP_RULES, "ユーザー担当ID: " + (", ".join(controlled) or "指定なし")]
    # The query is a selector, never part of the output context. NFKC enables
    # Japanese full/half-width matching. Explicit term separation avoids treating
    # a whole long natural-language request as a single keyword.
    import re
    terms = set(filter(None, (norm(x) for x in re.split(r"[\s、。！？,;]+", query))))
    require(len(terms) <= 128, "too many recall terms")
    # Character bigrams of Japanese runs improve recall of compounds without
    # dependencies. Opt in; approximate matches may add irrelevant facts.
    grams = set()
    if related or vector:
        for run in re.findall(r"[ぁ-ゖァ-ヺ一-龯々]+", norm(query)):
            grams.update(run[i:i+2] for i in range(len(run)-1))
        require(len(grams) <= 512, "too many related query terms")
    remembered = {}
    if history is not None:
        from .memory import weights
        remembered = weights(doc, history, binding, selected=report['selected'])
    from math import sqrt
    from collections import Counter
    def sparse(text):
        letters = re.findall(r"[ぁ-ゖァ-ヺ一-龯々]+", text)
        return Counter(run[i:i+2] for run in letters for i in range(len(run)-1))
    qvec = sparse(norm(query)) if vector else {}
    qnorm = sqrt(sum(v*v for v in qvec.values()))
    required, optional = [], []
    for row in task["sources"]:
        fact = json.loads(row["text"])
        if row["pin"]:
            required.append(row)
        else:
            hay = norm(fact["slot"] + " " + fact["value"])
            score = 4*sum(len(t) for t in terms if t in hay) + sum(g in hay for g in grams)
            if qnorm:
                dvec = sparse(hay)
                dnorm = sqrt(sum(v*v for v in dvec.values()))
                if dnorm:
                    score += 10*sum(v*dvec.get(k,0) for k,v in qvec.items())/(qnorm*dnorm)
            score += remembered.get(fact["slot"],0)
            if score:
                optional.append((-score, fact["slot"], row))
    optional.sort(key=lambda item: (item[0], item[1]))
    count = lambda text: len(text.encode("utf-8"))
    # Preserve the complete mandatory scene envelope. For the optional records,
    # use the byte delta of individually encoded compact rows plus one newline.
    # A fixed compact representation makes the selection linear after sorting.
    from .prompt import compact
    selected = list(required)
    task["sources"] = selected
    base = compact(task)
    require(count(base) <= budget, "mandatory RP context exceeds byte budget")
    # The representation has a placeholder for an empty source list.
    remaining = budget - count(base)
    if not selected:
        remaining += count("なし。場面で観察した事実に限る。\n")
    for _, _, item in optional:
        f = json.loads(item["text"])
        row_bytes = count(json.dumps([f["slot"], f["id"], f["value"], f["layer"],
                                      f["known"], f["refs"], item["pin"]],
                                     ensure_ascii=False, separators=(",", ":")) + "\n")
        if row_bytes <= remaining:
            selected.append(item)
            remaining -= row_bytes
    prompt = compact(task)
    require(count(prompt) <= budget, "RP context exceeds byte budget")
    require(not any(norm(t) in norm(prompt) for t in barred), "sealed literal in RP context")
    # Do not expose IDs or contents of hidden facts in the output.
    return dict(prompt=prompt, bytes=count(prompt), budget=budget,
                selected=len(selected), eligible=len(required)+len(optional),
                required=len(required), omitted=len(report["selected"])-len(selected),
                save_advanced=False, review_required=True)
