"""Located style observations for Japanese prose. Every finding is a prompt to reread, not a verdict."""
import re
from collections import defaultdict

from .scene import norm

PAIR = {"「": "」", "『": "』", "“": "”", "«": "»", '"': '"'}
GAP = "\ue000"
STOCK = re.compile(
    r"息を[呑の飲]|目を(?:見開|丸く|伏せ|細め)|唇を噛|拳を握|肩をすくめ|眉をひそめ|"
    r"小さく(?:笑|微笑|頷|うなず|息)|ふっと(?:笑|息)|ほんの少し|その瞬間|ただ、それだけ|"
    r"(?:心臓|鼓動|胸)が(?:跳ね|高鳴|早鐘|締めつけ|締め付け)|背筋が(?:凍|冷)|言葉を失")
ABSTRACT = re.compile(
    r"(?:静寂|沈黙|空気|時間|時|想い|思い出|記憶|孤独|絶望|希望|闇)[がは]"
    r"[^。、\n]{0,8}?(?:落ち|降り|流れ|満ち|包|支配|張り詰|止ま|凍|溶け|横たわ|変わ)")
HEDGE = re.compile(r"まるで|かのよう|ような|ように|ようだ|どこか|なぜか|かすか|微か|わずか|僅か|何かが")
CONTRAST = re.compile(r"ではなく|でもなく|ではない。|じゃなくて")
EMOTION = re.compile(r"怒り|怒って|怒った|悲し|驚[いきく]|喜[びんぶ]|拒絶|感謝|謝罪|苛立|呆れ|不満|安堵|"
                     r"照れ|寂し|嬉し|戸惑|困惑|動揺|不安|緊張")
SUBJECT = re.compile(r"[ 　]*(彼女|彼|私|俺|僕|わたし|ぼく|おれ|あたし|[一-龥々]{1,5}|[ァ-ヶー]{2,10})[はが]")
SELF = re.compile(r"(?:私|わたし|わたくし|あたし|僕|ぼく|俺|おれ)(?=たち|[はがのをにもとへ、])")
KANA = re.compile(r"[ぁ-ん]")

FIX = {
    "repeated_endings": "文の主役や長さを変える。隣の文とつなげられないかを見る。",
    "repeated_subject": "分かる主語は省く。物、相手、作業から始める。",
    "repeated_sentence": "意図した反復でなければ、片方を消す。",
    "repeated_phrase": "二度目に新しい働きがなければ、言い換えずに消す。",
    "short_run": "続く動作は一文にまとめ、止まる所だけ短く切る。",
    "one_line_paragraphs": "意味のまとまりで段落をつなぐ。",
    "stock_phrases": "定型の反応を、その場の用事がどう乱れたかに替える。",
    "abstract_subject": "人か物を主語にし、誰が何をしそこねたかを書く。",
    "hedges": "ぼかす語を消すか、具体物で言い切る。",
    "contrast": "否定した側を消し、残る側だけを書く。",
    "emotion_after_line": "台詞で伝わるなら、説明を消す。",
    "dialogue_run": "人の動き、障害、場の変化で会話の流れを変える。",
    "notation_period": "閉じ括弧の前の句点を取る。",
    "notation_space": "文が続くなら、！？の後ろを全角1字空ける。",
    "notation_pair": "……と――は2字分で使う。",
    "notation_indent": "字下げの有無を全段落でそろえる。",
    "sealed_literal": "伏せた語が出ている。視点人物が知る方法を作るか、消す。",
    "reaction_chain": "全員に同じ驚きをさせない。前の反応を受けた人物は、予測と経験から違う反応にする。",
    "dialogue_sandwich": "短い地の文で台詞を等間隔に挟まない。地の文を段落にまとめるか、台詞を連ねる。",
    "repeated_closing": "場面の締めを同型にしない。各場面を、人物の次の判断や行動で閉じる。",
    "redundant_restatement": "同じ内容の言い直しは片方を消す。残すなら判断か行動に替える。",
    "unearned_praise": "称賛には根拠を添える。数値・固有名・結果で示せない称賛は地の文から消す。",
    "flat_temperature": "場面ごとの温度が均一で、感情の山が読み取れない疑い。記号と感情語の分布だけの弱い合図なので、転換点に契機があるかを通読で確かめる。",
}

REACTION = ("目を見開", "目を丸く", "息を呑", "息をのん", "絶句", "言葉を失",
            "驚愕", "愕然", "呆然", "動揺", "震え", "固まった", "固まり",
            "声を上げ", "叫んだ", "叫び", "仰天", "狼狽", "怯え",
            "驚いた", "驚きに", "凍りつ", "立ち尽く", "息を止め")
PRAISE = ("素晴らしい", "素晴らしく", "完璧", "天才", "誰もが認める", "誰もがその",
          "圧倒的な実力", "類まれ", "類いまれ", "非の打ちどころ", "驚異的",
          "比類なき", "誰をも魅了", "皆が魅了", "誰からも愛され",
          "完璧な実力", "素晴らしい才能")
EVIDENCE = re.compile(r"[0-9０-９]|[ァ-ヶー]{3,}|ことで|おかげで|結果として|ために成し|を成し遂げ|を救っ|を倒し")


def quotes(text):
    stack, spans, errors = [], [], []
    start = 0
    for index, char in enumerate(text):
        if stack and stack[-1] == char:
            stack.pop()
            if not stack:
                spans.append((start, index))
        elif char in PAIR:
            if not stack:
                start = index
            stack.append(PAIR[char])
        elif char in PAIR.values():
            errors.append(index)
    if stack:
        errors.append(start)
    return spans, errors


def narration(text, spans):
    """Blank quoted speech without moving any character position."""
    chars = list(text)
    for a, b in spans:
        chars[a:b + 1] = GAP * (b + 1 - a)
    return "".join(chars)


def sentences(masked):
    rows = []
    for m in re.finditer(r"[^。！？!?\n" + GAP + r"]+[。！？!?]*", masked):
        body = m.group()
        pieces = [(m.start(), body)]
        if not KANA.search(body):
            pieces, at = [], 0
            for part in re.split(r"(?<=\.)\s+", body):
                pieces.append((m.start() + body.index(part, at), part))
                at = body.index(part, at) + len(part)
        for start, part in pieces:
            core = part.strip().rstrip("。！？!?").strip()
            if core:
                rows.append((start + len(part) - len(part.lstrip()), core))
    return rows


def ending(sentence):
    for tail in ("ていた", "だった", "のだ", "ている", "である", "ない", "た", "だ", "る"):
        if sentence.endswith(tail):
            return tail
    return None


def lint(text):
    """Return findings ordered by line. Positions are 1-based source lines."""
    spans, _ = quotes(text)
    masked = narration(text, spans)
    rows = sentences(masked)
    found = []

    def add(rule, at, excerpt):
        found.append(dict(rule=rule, line=text.count("\n", 0, at) + 1,
                          excerpt=" ".join(excerpt.split())[:48], fix=FIX[rule]))

    def runs(keys, limit, rule):
        start = 0
        for i in range(1, len(keys) + 1):
            if i == len(keys) or keys[i] is None or keys[i] != keys[start]:
                need = limit(keys[start]) if callable(limit) else limit
                if keys[start] is not None and i - start >= need:
                    add(rule, rows[start][0], " / ".join(r[1][-12:] if rule == "repeated_endings" else r[1][:12]
                                                         for r in rows[start:i]))
                start = i

    ends = [ending(s) for _, s in rows]
    # Plain past tense is the default of narration, so it gets the longest leash.
    past = [None if e is None else ("た" if e in ("た", "ていた", "だった") else e) for e in ends]
    runs(past, lambda k: 6 if k == "た" else 4, "repeated_endings")
    exact = [e if e in ("ていた", "だった", "のだ", "ている", "である") else None for e in ends]
    if not any(f["rule"] == "repeated_endings" for f in found):
        runs(exact, 3, "repeated_endings")
    subjects = [(m.group(1) if (m := SUBJECT.match(s)) else None) for _, s in rows]
    runs(subjects, 3, "repeated_subject")
    runs(["短" if len(s) < 15 else None for _, s in rows], 4, "short_run")

    seen = {}
    for at, s in rows:
        key = norm(s)
        if len(key) >= 8 and key in seen:
            add("repeated_sentence", at, s)
        seen[key] = at

    grams, reported = defaultdict(list), set()
    for index, (at, s) in enumerate(rows):
        for i in range(len(s) - 8):
            gram = s[i:i + 9]
            if KANA.search(gram) and "、" not in gram:
                grams[gram].append((index, at + i))
    for gram, places in sorted(grams.items(), key=lambda kv: kv[1][0][1]):
        first, last = places[0], places[-1]
        same = norm(rows[first[0]][1]) == norm(rows[last[0]][1])
        if first[0] != last[0] and not same and (first[0], last[0]) not in reported:
            reported.add((first[0], last[0]))
            add("repeated_phrase", last[1], gram)

    def cluster(pattern, rule, least, density=0):
        hits = list(pattern.finditer(masked))
        if len(hits) >= least and len(hits) * density <= len(masked.replace(GAP, "")):
            return [add(rule, m.start(), masked[max(0, m.start() - 8):m.end() + 12].replace(GAP, "")) for m in hits]

    cluster(STOCK, "stock_phrases", 2)
    cluster(ABSTRACT, "abstract_subject", 1)
    cluster(CONTRAST, "contrast", 3)
    hedges = list(HEDGE.finditer(masked))
    size = len(masked.replace(GAP, "").strip())
    if len(hedges) >= 4 and len(hedges) * 120 > size:
        add("hedges", hedges[0].start(), f"{len(hedges)}回: " + "、".join(m.group() for m in hedges[:8]))

    for _, b in spans:
        tail = re.match(r"\s*([^。\n" + GAP + r"]+)。", masked[b + 1:])
        if tail and EMOTION.search(tail.group(1)):
            add("emotion_after_line", b + 1 + tail.start(1), tail.group(1))

    if KANA.search(text):
        structure(text, rows, add)
        notation(text, masked, add)
        paragraphs(text, masked, add)
    return sorted(found, key=lambda f: (f["line"], f["rule"]))


def _bigrams(s):
    s = re.sub(r"[\s、。！？!?「」『』――…]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def structure(text, rows, add):
    """Structural candidates, ported from the generic half of the v49
    structural checks: shapes no single sentence can show. `rows` are the
    masked narration sentences, so quoted speech is out of scope here.
    Every hit stays a prompt to reread; nothing is auto-edited."""

    def clean(s):
        return s.replace(GAP, "")

    run = []
    for at, s in [*rows, (0, "")]:
        if s and len(s) <= 22 and any(m in s for m in REACTION):
            run.append((at, s))
            continue
        if len(run) >= 3:
            add("reaction_chain", run[0][0], " / ".join(clean(r[1])[:12] for r in run))
        run = []

    for at, s in rows:
        if any(m in s for m in PRAISE) and not EVIDENCE.search(s):
            add("unearned_praise", at, clean(s))

    for (a_at, a), (_, b) in zip(rows, rows[1:]):
        if norm(a) == norm(b) or min(len(a), len(b)) < 10:
            continue
        ga, gb = _bigrams(a), _bigrams(b)
        if ga and gb and len(ga & gb) / min(len(ga), len(gb)) >= 0.30:
            add("redundant_restatement", a_at, clean(a)[:24] + " / " + clean(b)[:24])

    units = []
    at = 0
    for line in text.split("\n"):
        body = line.strip(" 　\t")
        if body:
            if body == "□":
                kind = "break"
            elif re.fullmatch(r"[ァ-ヶー・ーッ！!？?。\s]+", body):
                kind = "effect"
            else:
                quoted = sum(len(m) for m in re.findall(r"「[^」]*」|『[^』]*』", body))
                plain = len(re.sub(r"\s", "", body))
                kind = "dialogue" if body.startswith(("「", "『")) or (plain and quoted / plain >= 0.5) else "narration"
            units.append((kind, at + len(line) - len(line.lstrip()), body))
        at += len(line) + 1

    seq = [u for u in units if u[0] != "break"]
    i = 0
    while i < len(seq):
        if seq[i][0] != "dialogue":
            i += 1
            continue
        j, cycles = i, 0
        while (j + 2 < len(seq) and seq[j + 1][0] == "narration"
               and len(re.sub(r"\s", "", seq[j + 1][2])) <= 20 and seq[j + 2][0] == "dialogue"):
            cycles += 1
            j += 2
        if cycles >= 2:
            add("dialogue_sandwich", seq[i][1], " / ".join(u[2][:12] for u in seq[i:j + 1]))
            i = j + 1
        else:
            i += 1

    breaks = [u[1] for u in units if u[0] == "break"]
    finals = []
    for seg, edge in enumerate([*breaks, len(text) + 1]):
        lo = breaks[seg - 1] if seg else -1
        inside = [(a, s) for a, s in rows if lo < a < edge]
        if inside:
            finals.append(inside[-1])
    used = set()
    for i, (a_at, a) in enumerate(finals):
        if i in used or len(a) < 10:
            continue
        cluster = [(a_at, a)]
        for j, (b_at, b) in enumerate(finals[i + 1:], i + 1):
            ga, gb = _bigrams(a), _bigrams(b)
            if ga and gb and len(ga & gb) / len(ga | gb) >= 0.45:
                cluster.append((b_at, b))
                used.add(j)
        if len(cluster) >= 2:
            add("repeated_closing", cluster[0][0], " / ".join(clean(s) for _, s in cluster))

    # Uniform temperature: split at scene breaks (or in thirds when the
    # draft has none) and count expressive marks and emotion words per part.
    # Fires only when a long draft is near-empty in every part. Punctuation
    # rates are a weak proxy, so this stays a prompt to reread, never proof
    # that a draft is flat; see references/emotion.md.
    edges = [0, *breaks, len(text)]
    segments = [(edges[i], text[edges[i]:edges[i + 1]]) for i in range(len(edges) - 1)]
    segments = [(a, s) for a, s in segments if len(s.strip()) >= 250]
    if len(segments) < 3 and len(text) >= 900:
        third = len(text) // 3
        segments = [(i * third, text[i * third:(i + 1) * third or len(text)]) for i in range(3)]
    if len(segments) >= 3 and sum(len(s) for _, s in segments) >= 900:
        marks = [len(re.findall(r"[！？!?…]", s)) for _, s in segments]
        feelings = sum(len(EMOTION.findall(s)) for _, s in segments)
        if all(m == 0 for m in marks) and feelings <= 1:
            at, s = segments[1]
            add("flat_temperature", at, clean(s.strip()[:24]))


def brief(text, person=None, length=None, forbid=()):
    """Check the countable terms of a request. Quoted speech never decides the narrator's person."""
    spans, _ = quotes(text)
    masked = narration(text, spans)
    size, errors = len(text.strip()), []

    def error(rule, detail, at=None):
        errors.append(dict(rule=rule, detail=detail, **({} if at is None else {"line": text.count("\n", 0, at) + 1})))

    speaking = list(SELF.finditer(masked))
    # A thought or two may slip in unquoted; three or more means that the narrator is "I".
    if person == "third" and len(speaking) > 2:
        error("person", f"三人称の指定だが、地の文に一人称が{len(speaking)}回ある", speaking[0].start())
    if person == "first" and not speaking:
        error("person", "一人称の指定だが、地の文に一人称が一度もない")
    if length and not length[0] <= size <= length[1]:
        error("length", f"{size}字。指定は{length[0]}〜{length[1]}字")
    for word in forbid:
        if word in text:
            error("forbidden", word, text.index(word))
    return errors


def notation(text, masked, add):
    for m in re.finditer(r"。[」』]", text):
        add("notation_period", m.start(), text[max(0, m.start() - 10):m.end()])
    for m in re.finditer(r"[！？](?=[^！？!?」』）〉》\s　…―])", text):
        add("notation_space", m.start(), text[max(0, m.start() - 8):m.end() + 6])
    for m in re.finditer(r"(?<![…―—])(?:…|―|—)(?![…―—])", text):
        add("notation_pair", m.start(), text[max(0, m.start() - 8):m.end() + 6])


def paragraphs(text, masked, add):
    plain, at, talk, talk_at, short, short_at = [], 0, 0, 0, 0, 0
    for line in text.split("\n") + [None]:
        body = None if line is None else line.strip(" 　\t")
        if body == "":
            at += len(line) + 1
            continue
        rest = None if body is None else masked[at:at + len(line)].replace(GAP, "").strip(" 　")
        if body and rest == "":
            talk_at = talk_at if talk else at
            talk += 1
        else:
            if talk >= 10:
                add("dialogue_run", talk_at, f"台詞だけの行が{talk}連続")
            talk = 0
        if body and rest and body[0] not in "「『（#＊*◆◇■□―" and len(body) <= 20:
            short_at = short_at if short else at
            short += 1
        else:
            if short >= 5:
                add("one_line_paragraphs", short_at, f"短い段落が{short}連続")
            short = 0
        if line is None:
            break
        if rest and body[0] not in "「『（#＊*◆◇■□―…—|<" and len(body) > 8:
            plain.append((at, line.startswith("　"), body))
        at += len(line) + 1
    marked = sum(1 for p in plain if p[1])
    if len(plain) >= 3 and 0 < marked < len(plain):
        odd = next(p for p in plain if p[1] != (marked * 2 >= len(plain)))
        add("notation_indent", odd[0], odd[2][:20])
