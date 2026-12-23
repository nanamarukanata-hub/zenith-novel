"""Long-form ledger: promises, clues and questions that readers expect to see again."""
from pathlib import Path

from .binding import read_text
from .scene import fields, ident, label, norm, number, require

KINDS = ("clue", "promise", "question", "deadline", "motif")
FIX = {
    "overdue": "返す話を決め直すか、次の話で返す。",
    "forgotten": "筋の用事の中で一度触れるか、早めに返す。",
    "sudden": "もっと前の話に、別の用事を持たせて置く。",
    "thin_clue": "返す前に、違う顔でもう一度出す。",
    "crowded": "小さいものから、前の話で返しておく。",
}


def whole(value, low=1):
    require(type(value) is int and low <= value <= 100000, "chapter numbers are positive integers")
    return value


def parse(doc):
    fields(doc, "schema now threads", "complete gap chapters")
    require(type(doc["schema"]) is int and doc["schema"] == 1, "expected threads schema 1")
    whole(doc["now"], 0)
    whole(doc.get("gap", 5))
    require(type(doc.get("complete", False)) is bool, "complete must be true or false")
    require(isinstance(doc["threads"], list) and len(doc["threads"]) <= 5000, "expected at most 5000 threads")
    chapters = doc.get("chapters", {})
    require(isinstance(chapters, dict), "chapters must map numbers to files")
    for key, name in chapters.items():
        require(key.isascii() and key.isdigit() and str(int(key)) == key, "invalid chapter number")
        label(name)
    seen = set()
    for t in doc["threads"]:
        fields(t, "id kind text planted", "touched due paid word dropped")
        require(ident(t["id"]) not in seen, "duplicate thread " + t["id"])
        seen.add(t["id"])
        require(t["kind"] in KINDS, "unknown thread kind")
        for key in ("text", "word", "dropped"):
            if key in t:
                label(t[key])
        for key in ("planted", "due", "paid"):
            if key in t:
                whole(t[key])
        require(isinstance(t.get("touched", []), list), "touched must be a list")
        for n in t.get("touched", []):
            whole(n)
    return doc


def check(doc, folder="."):
    """Audit the ledger; when chapter files are listed, confirm that each word is really on the page."""
    parse(doc)
    now, gap, done = doc["now"], doc.get("gap", 5), doc.get("complete", False)
    errors, found, payoffs, pages = [], [], {}, {}

    def text(n):
        name = doc.get("chapters", {}).get(str(n))
        if name and n not in pages:
            pages[n] = norm(read_text(Path(folder) / name))
        return pages.get(n)

    def error(rule, t, chapter):
        errors.append(dict(rule=rule, thread=t["id"], chapter=chapter))

    def note(rule, thread, chapter):
        found.append(dict(rule=rule, thread=thread, chapter=chapter, fix=FIX[rule]))

    waiting = []
    for t in doc["threads"]:
        planted, paid = t["planted"], t.get("paid")
        written = paid is not None and paid <= now
        touched = sorted({n for n in t.get("touched", []) if n <= now})
        if paid is not None and paid < planted:
            error("paid_before_planted", t, paid)
        if "word" in t:
            for n in sorted({planted, *touched, *([paid] if written else [])}):
                if n <= now and text(n) is not None and norm(t["word"]) not in text(n):
                    error("not_on_page", t, n)
        if written:
            payoffs.setdefault(paid, []).append(t["id"])
            between = [n for n in touched if planted < n < paid]
            if t["kind"] == "clue" and planted <= paid:
                if paid - planted <= 1:
                    note("sudden", t["id"], paid)
                elif not between:
                    note("thin_clue", t["id"], paid)
            continue
        if "dropped" in t or planted > now:
            continue
        waiting.append(t["id"])
        if done:
            error("unpaid", t, now)
            continue
        if t.get("due", now + 1) <= now:
            note("overdue", t["id"], t["due"])
        last = max([planted, *touched])
        if now - last > gap:
            note("forgotten", t["id"], last)
    for n, ids in sorted(payoffs.items()):
        if len(ids) > 3:
            note("crowded", ", ".join(ids), n)
    return dict(errors=errors, findings=found, review_required=True,
                metrics=dict(threads=len(doc["threads"]), waiting=waiting, chapters_read=len(pages)))
