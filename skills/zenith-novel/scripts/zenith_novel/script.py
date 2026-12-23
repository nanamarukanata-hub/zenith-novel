"""Branching game scripts: structural and knowledge checks, plus reading and recording exports."""
from collections import deque
import csv
import io
import re

from .review import restricted
from .scene import fields, ident, label, names, norm, number, prepare, require

FIX = {
    "box_length": "相手が反応できる所で枠を分ける。",
    "monologue": "途中に相手の反応、動き、操作を挟む。",
    "flat_choice": "選んだ言葉にだけ通じる reply を書くか、行き先を分ける。",
    "duplicate_choice": "選択肢の態度を分ける。",
    "unused_flag": "後の場面で思い出させるか、印を消す。別の章で使うなら残す。",
    "conditional_only": "条件を満たさない人が進めなくなる。条件のない選択肢を足す。",
    "sealed_direction": "演出の指示に伏せた語がある。画面や字幕に出ないかを確かめる。",
    "voice": "この人物が使わない語がある。",
}


def visible(text):
    """Length as displayed: ruby readings and markers do not take up space."""
    return len(re.sub(r"《[^》]*》|｜|\s", "", text))


def parse(script):
    fields(script, "schema title start nodes", "box_limit")
    require(type(script["schema"]) is int and script["schema"] == 1, "expected script schema 1")
    label(script["title"])
    require(number(script.get("box_limit", 60)) >= 1, "invalid box limit")
    require(isinstance(script["nodes"], list) and 0 < len(script["nodes"]) <= 5000, "expected 1-5000 nodes")
    nodes = {}
    for node in script["nodes"]:
        fields(node, "id lines", "place time choices next end set assumes")
        require(ident(node["id"]) not in nodes, "duplicate node " + node["id"])
        for key in ("place", "time", "end"):
            if key in node:
                label(node[key])
        for key in ("set", "assumes"):
            names(node.get(key, []))
        ways = [k for k in ("choices", "next", "end") if k in node]
        require(len(ways) == 1, f"node {node['id']} needs exactly one of choices, next, end")
        lines(node["lines"], node["id"])
        if "next" in node:
            ident(node["next"])
        if "choices" in node:
            require(isinstance(node["choices"], list) and node["choices"], "empty choices at " + node["id"])
            for c in node["choices"]:
                fields(c, "text next", "reply set needs")
                label(c["text"])
                ident(c["next"])
                lines(c.get("reply", []), node["id"])
                for key in ("set", "needs"):
                    names(c.get(key, []))
        nodes[node["id"]] = node
    ident(script["start"])
    return nodes


def lines(rows, where):
    require(isinstance(rows, list), "expected lines at " + where)
    for row in rows:
        fields(row, "", "who text stage voice face")
        require("text" in row or ("stage" in row and "who" not in row), "a line needs text, or stage alone, at " + where)
        for value in row.values():
            label(value)


def targets(node):
    return [c["next"] for c in node.get("choices", [])] or ([node["next"]] if "next" in node else [])


def walk(edges, starts):
    seen, queue = set(), [s for s in starts if s in edges]
    while queue:
        at = queue.pop()
        if at not in seen:
            seen.add(at)
            queue += [t for t in edges[at] if t in edges]
    return seen


def explore(nodes, start, cap=20000):
    """Visit every reachable (node, flags) state. Returns states with their shortest route, or None past the cap."""
    used = {f for n in nodes.values() for f in n.get("assumes", [])}
    used |= {f for n in nodes.values() for c in n.get("choices", []) for f in c.get("needs", [])}

    def enter(key, flags):
        return key, frozenset(flags | (used & set(nodes[key].get("set", []))))

    first = enter(start, set())
    came, queue = {first: None}, deque([first])
    while queue:
        at = queue.popleft()
        key, flags = at
        node = nodes[key]
        ways = [(c["next"], set(c.get("set", []))) for c in node.get("choices", []) if flags >= set(c.get("needs", []))]
        ways += [(node["next"], set())] if "next" in node else []
        for target, gained in ways:
            if target in nodes:
                state = enter(target, flags | (used & gained))
                if state not in came:
                    if len(came) >= cap:
                        return None
                    came[state] = at
                    queue.append(state)
    return came


def route(came, state):
    path = []
    while state:
        path.append(state[0])
        state = came[state]
    return path[::-1]


def rows(script):
    """Yield every row with a stable ID, in file order."""
    for node in script["nodes"]:
        count = 0

        def make(kind, row):
            nonlocal count
            count += 10
            return dict(id=f"{node['id']}-{count:04d}", node=node["id"], kind=kind, who=row.get("who", ""),
                        text=row.get("text", ""), voice=row.get("voice", ""), face=row.get("face", ""),
                        stage=row.get("stage", ""), next=row.get("next", ""))

        def emit(row, reply=False):
            kind = "line" if "who" in row else "narration" if "text" in row else "stage"
            return make("reply_" + kind if reply else kind, row)

        for row in node["lines"]:
            yield emit(row)
        for c in node.get("choices", []):
            yield make("choice", dict(text=c["text"], next=c["next"]))
            for row in c.get("reply", []):
                yield emit(row, True)


def check(doc, script, binding=None):
    _, report, barred = prepare(doc, binding)
    nodes = parse(script)
    errors, found = [], []
    limit = script.get("box_limit", 60)

    def error(rule, where, detail="", path=None):
        if any(norm(t) in norm(detail) for t in barred):
            detail = ""
        errors.append(dict(rule=rule, at=where, detail=detail, **({"path": path} if path else {})))

    def note(rule, where, excerpt=""):
        # Reports may be shared, so an excerpt never repeats a hidden term.
        if any(norm(t) in norm(excerpt) for t in barred):
            excerpt = ""
        found.append(dict(rule=rule, at=where, excerpt=excerpt[:48], fix=FIX[rule]))

    if script["start"] not in nodes:
        error("unknown_target", "start", script["start"])
    edges = {k: targets(n) for k, n in nodes.items()}
    for key, outs in edges.items():
        for t in outs:
            if t not in nodes:
                error("unknown_target", key, t)
    reached = walk(edges, [script["start"]])
    for key in nodes:
        if key not in reached:
            error("unreachable", key)
    back = {k: [] for k in nodes}
    for key, outs in edges.items():
        for t in outs:
            if t in nodes:
                back[t].append(key)
    finishing = walk(back, [k for k, n in nodes.items() if "end" in n])
    for key in nodes:
        if key in reached and key not in finishing:
            error("no_ending", key)

    def sets(node):
        return {f for part in (node, *node.get("choices", [])) for f in part.get("set", [])}

    raised = {f for k in reached for f in sets(nodes[k])}
    needed = {f for n in nodes.values() for part in (n, *n.get("choices", []))
              for f in part.get("needs", []) + part.get("assumes", [])}
    came = explore(nodes, script["start"]) if script["start"] in nodes else {}
    by_node = {}
    for state in came or {}:
        by_node.setdefault(state[0], []).append(state)
    for key, node in nodes.items():
        for flag in sorted(sets(node) - needed):
            note("unused_flag", key, flag)
        choices = node.get("choices", [])
        for c in choices:
            for flag in c.get("needs", []):
                if flag not in raised:
                    error("flag_never_set", key, flag)
            wanted = set(c.get("needs", []))
            if wanted and wanted <= raised and key in by_node and not any(s[1] >= wanted for s in by_node[key]):
                error("never_offered", key, c["text"])
        for flag in node.get("assumes", []):
            if flag not in raised:
                error("flag_never_set", key, flag)
            else:
                gap = next((s for s in by_node.get(key, []) if flag not in s[1]), None)
                if gap:
                    error("path_missing", key, flag, route(came, gap))
        if choices and all(c.get("needs") for c in choices):
            if came is None:
                note("conditional_only", key)
            elif not any(set(c["needs"]) - raised for c in choices):
                shut = next((s for s in by_node.get(key, []) if not any(s[1] >= set(c["needs"]) for c in choices)), None)
                if shut:
                    error("stuck", key, "", route(came, shut))
        if len({norm(c["text"]) for c in choices}) < len(choices):
            note("duplicate_choice", key)
        outcomes = [(c["next"], repr(c.get("reply", [])), tuple(sorted(c.get("set", [])))) for c in choices]
        if len(choices) > 1 and len(set(outcomes)) < len(outcomes):
            note("flat_choice", key, " / ".join(c["text"] for c in choices))
        same, last = 0, None
        for row in node["lines"]:
            who = row.get("who")
            same = same + 1 if who and who == last else 1
            last = who
            if who and same == 4:
                note("monologue", key, row["text"])

    everything = ""
    for row in rows(script):
        text, who = row["text"], row["who"]
        if row["node"] in reached:
            everything += norm(text + row["stage"]) + "\n"
        if who and who not in doc["cast"]:
            error("unknown_speaker", row["id"], who)
            continue
        if any(norm(t) in norm(text) for t in barred):
            error("sealed_literal", row["id"])
        if any(norm(t) in norm(row["stage"] + row["voice"] + row["face"]) for t in barred):
            note("sealed_direction", row["id"])
        if who:
            if any(norm(t) in norm(text) for t in restricted(doc, report, who)):
                error("speaker_knowledge", row["id"], who)
            if any(norm(t) in norm(text) for t in doc["cast"][who].get("avoid", [])):
                note("voice", row["id"], text)
        if row["kind"] != "choice" and visible(text) > limit:
            note("box_length", row["id"], f"{visible(text)}字: {text}")
    for beat in doc["beats"]:
        if "marker" in beat and norm(beat["marker"]) not in everything:
            error("marker", beat["id"])
    arrivals = {}
    for key in (k for k in nodes if k in reached):
        for i, t in enumerate(edges[key], 1):
            arrivals.setdefault(t, []).append(f"{key}#{i}" if "choices" in nodes[key] else key)
    joins = {k: v for k, v in arrivals.items() if k in nodes and len(v) > 1}
    talk = [r for r in rows(script) if r["who"]]
    return dict(scene_sha256=report["scene_sha256"], errors=errors, findings=found, review_required=True,
                save_advanced=False, joins=joins,
                metrics=dict(
                    nodes=len(nodes), endings=sorted({n["end"] for n in nodes.values() if "end" in n}),
                    choices=sum(len(n.get("choices", [])) for n in nodes.values()), voiced_lines=len(talk),
                    chars=sum(visible(r["text"]) for r in rows(script)),
                    lines_by_speaker={w: sum(r["who"] == w for r in talk) for w in sorted({r["who"] for r in talk})}))


def render(script, form, cast=None):
    parse(script)
    title = {k: v["name"] for k, v in (cast or {}).items()}
    if form == "csv":
        out = io.StringIO(newline="")
        writer = csv.DictWriter(out, "id node kind who speaker text voice face stage next".split(), lineterminator="\n")
        writer.writeheader()
        for row in rows(script):
            writer.writerow(dict(row, speaker=title.get(row["who"], row["who"])))
        return out.getvalue()
    table = iter(list(rows(script)))
    out = [f"# {script['title']}", ""]

    def show(count, indent=""):
        for _ in range(count):
            r = next(table)
            if r["text"]:
                side = "　".join(x for x in (r["face"] and f"表情：{r['face']}", r["voice"] and f"声：{r['voice']}",
                                            r["stage"] and f"演出：{r['stage']}") if x)
                speaker = f"**{title.get(r['who'], r['who'])}**　" if r["who"] else ""
                out.append(f"{indent}{speaker}{r['text']}" + (f"  \n{indent}*（{side}）*" if side else ""))
            else:
                out.append(f"{indent}*〔{r['stage']}〕*")
            out.append("")

    for node in script["nodes"]:
        place = "　".join(node[k] for k in ("place", "time") if k in node)
        out += [f"## {node['id']}" + (f"　{place}" if place else ""), ""]
        show(len(node["lines"]))
        for c in node.get("choices", []):
            next(table)
            extra = "".join(f"　[{word}：{'、'.join(c[k])}]" for k, word in (("needs", "条件"), ("set", "記録")) if c.get(k))
            out += [f"- ▶ **{c['text']}** → `{c['next']}`{extra}", ""]
            show(len(c.get("reply", [])), "  ")
        if "next" in node:
            out += [f"→ `{node['next']}`", ""]
        if "end" in node:
            out += [f"**終：{node['end']}**", ""]
    return "\n".join(out)
