"""Plan and check novels and game scripts locally. No model calls.

Core commands are offline. Optional explicit connections: engine, source-search,
model, model-pair, and mcp-search. Model and MCP endpoints are loopback only.
"""
import argparse
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
try:
    import yaml
    YAML_ERROR = yaml.YAMLError
except ImportError:
    YAML_ERROR = ValueError

from . import engine as chara_engine
from .binding import bind, load, lookup, read_text, request
from .hosts import STUDIO, adapt, bundle, routes
from .ingest import ingest
from .prose import brief, lint
from .review import inspect, blind
from .scene import prepare, require
from . import __version__, script, threads, recall, chronicle, knowledge, benchmark, graph_import, public_search, model_bridge, mcp_bridge


def options():
    parser = argparse.ArgumentParser(prog="zenith-novel", description=__doc__)
    parser.add_argument("--version", action="version", version="%(prog)s " + __version__)
    sub = parser.add_subparsers(dest="op", required=True)
    sub.add_parser("routes", help="show six upstream pins and their roles")
    sub.add_parser("bundle", help="export project skills and plugin manifests").add_argument("out")
    sub.add_parser("bind", help="validate a local engine snapshot").add_argument("engine")
    a = sub.add_parser("adapt", help="verify pinned local SKILL.md files and optimize privately")
    a.add_argument("source")
    a.add_argument("out")
    a = sub.add_parser("init", help="create an editable demonstration scene")
    a.add_argument("out")
    a.add_argument("--engine")
    a = sub.add_parser("lookup", help="look up undated address candidates")
    a.add_argument("db")
    a.add_argument("speaker")
    a.add_argument("listener")
    a = sub.add_parser("ingest", help="preview unverified lore, cards or webnovel state")
    a.add_argument("file")
    a.add_argument("--sandbox", action="store_true")
    a = sub.add_parser("search", help="preview public query terms; external search unavailable")
    a.add_argument("terms", nargs="+")
    a.add_argument("--public", action="store_true", help="send these terms to configured search engines")
    a.add_argument("--language", default="ja")
    a.add_argument("--limit", type=int, default=6)
    a = sub.add_parser("blind", help="randomize two manuscripts for a separate reviewer")
    a.add_argument("first")
    a.add_argument("second")
    a.add_argument("--out", required=True)
    for key in ("plan", "inspect"):
        a = sub.add_parser(key, help="compile an offline scene" if key == "plan" else "audit UTF-8 prose")
        a.add_argument("scene")
        a.add_argument("--engine")
        if key == "plan":
            a.add_argument("--format", choices=["report", "z7", "prompt", "studio", "request"], default="report")
            a.add_argument("--location", help="location for v46 test request")
            a.add_argument("--session", help="local production bootstrap JSON")
            a.add_argument("--compact", action="store_true", help="opt-in lossless compact rows when smaller")
            a.add_argument("--budget", type=int, default=16000, help="writing brief budget, UTF-8 bytes")
            a.add_argument("--model", choices=["wonder", "muse", "claude", "gpt"], default="wonder")
        else:
            a.add_argument("draft")
            a.add_argument("--speakers", help="JSON list of IDs in outer quotation order")
    a = sub.add_parser("lint", help="check the terms of a request and list style observations, without a scene file")
    a.add_argument("draft")
    a.add_argument("--person", choices=["first", "third"], help="person of the narration")
    a.add_argument("--length", type=int, nargs=2, metavar=("MIN", "MAX"), help="allowed characters")
    a.add_argument("--forbid", nargs="+", default=[], metavar="WORD", help="words the request rules out")
    sub.add_parser("chronicle", help="audit approved cross-chapter state transitions").add_argument("ledger")
    a = sub.add_parser("source-search", help="explicit public metadata query, preview by default")
    a.add_argument("provider", choices=public_search.PROVIDERS)
    a.add_argument("query")
    a.add_argument("--limit", type=int, default=6)
    a.add_argument("--public", action="store_true")
    a = sub.add_parser("mcp-search", help="opt-in local stateless MCP read-only lookup")
    a.add_argument("--base-url", required=True)
    a.add_argument("--tool")
    a.add_argument("--arguments", help="JSON file with only explicitly authorized query arguments")
    a.add_argument("--send", action="store_true")
    a = sub.add_parser("model", help="opt-in loopback model inference for a supplied prompt")
    a.add_argument("prompt")
    a.add_argument("--base-url", required=True)
    a.add_argument("--model", required=True)
    a.add_argument("--max-tokens", type=int, default=512)
    a.add_argument("--send", action="store_true")
    a = sub.add_parser("model-pair", help="opt-in same-model paired generation from supplied prompts")
    a.add_argument("baseline")
    a.add_argument("candidate")
    a.add_argument("--base-url", required=True)
    a.add_argument("--model", required=True)
    a.add_argument("--max-tokens", type=int, default=512)
    a.add_argument("--send", action="store_true")
    a = sub.add_parser("knowledge", help="normalize authorized metadata exports (offline)")
    a.add_argument("provider", choices=sorted(knowledge.PROVIDERS))
    a.add_argument("file")
    a.add_argument("--locator")
    sub.add_parser("measure", help="paired deterministic checks of supplied manuscripts").add_argument("manifest")
    a = sub.add_parser("recall", help="compile a bounded RP context from authorized scene facts")
    a.add_argument("scene")
    a.add_argument("--query", default="", help="optional relevant terms, separated by spaces")
    a.add_argument("--history", help="approved fact references from past RP turns")
    a.add_argument("--vector", action="store_true", help="opt-in sparse Japanese bigram cosine ranking")
    a.add_argument("--related", action="store_true", help="opt-in Japanese character bigram matching")
    a.add_argument("--controlled", nargs="*", default=[], help="user-controlled character IDs")
    a.add_argument("--budget", type=int, default=16000)
    a.add_argument("--engine")
    sub.add_parser("threads", help="audit a long-form ledger of promises and clues").add_argument("ledger")
    eng = sub.add_parser("engine", help="query the local ZENITH Engine character index (optional service)").add_subparsers(
        dest="action", required=True)
    for key, help_ in (("status", "engine service health and index size"),
                       ("characters", "characters in the index, grouped across works")):
        a = eng.add_parser(key, help=help_)
        a.add_argument("--base-url", help="default: ZENITH_ENGINE_URL or " + chara_engine.DEFAULT_URL)
    a = eng.add_parser("search", help="search speaker-attributed lines in the index")
    a.add_argument("query")
    a.add_argument("--character", help="filter by characterId or display name")
    a.add_argument("--work")
    a.add_argument("--scene")
    a.add_argument("--limit", type=int, default=20)
    a.add_argument("--web", action="store_true", help="append RustXNG web results as a separate, non-evidence block")
    a.add_argument("--base-url", help="default: ZENITH_ENGINE_URL or " + chara_engine.DEFAULT_URL)
    a = eng.add_parser("voice", help="measured voice profile and cited samples for one character")
    a.add_argument("character_id")
    a.add_argument("--work")
    a.add_argument("--scene")
    a.add_argument("--limit", type=int, default=20)
    a.add_argument("--base-url", help="default: ZENITH_ENGINE_URL or " + chara_engine.DEFAULT_URL)
    kinds = sub.add_parser("script", help="check or export a branching game script").add_subparsers(
        dest="action", required=True)
    a = kinds.add_parser("import", help="convert a static narrative source subset without executing it")
    a.add_argument("file")
    a.add_argument("--format", choices=["twee","yarn","ink","renpy"], required=True)
    a.add_argument("--title", default="Imported story")
    a = kinds.add_parser("check", help="audit branches, speakers, secrets and box length")
    a.add_argument("scene")
    a.add_argument("script")
    a.add_argument("--engine")
    a = kinds.add_parser("render", help="export for reading (md) or recording and localization (csv)")
    a.add_argument("script")
    a.add_argument("--format", choices=["md", "csv"], default="md")
    a.add_argument("--scene", help="scene file that supplies display names")
    a.add_argument("--out", help="new file to write; CSV gets a byte-order mark for spreadsheets")
    return parser


def dispatch(a):
    if a.op == "routes":
        return routes()
    if a.op == "bundle":
        return bundle(a.out)
    if a.op == "adapt":
        return adapt(a.source, a.out)
    if a.op == "bind":
        return bind(a.engine)
    if a.op == "init":
        scene = load(Path(__file__).with_name("starter.json"))
        if a.engine:
            info = bind(a.engine)
            scene = dict(schema=1, binding=info, confirmed=info["confirmed"], episode=info["next"],
                         series="", branch="", scope={}, pov="", cast={}, style="", goal="", stop="",
                         balance="balanced", sources={}, facts=[], required=[], stock={}, beats=[],
                         avoid=[], length=[4000, 7000])
        with Path(a.out).open("x", encoding="utf-8") as f:
            json.dump(scene, f, ensure_ascii=False, indent=2)
        return dict(path=a.out, sample=not bool(a.engine), save_advanced=False)
    if a.op == "lookup":
        return lookup(a.db, a.speaker, a.listener)
    if a.op == "ingest":
        return ingest(a.file, a.sandbox)
    if a.op == "search":
        if a.public:
            raise ValueError("Public search is not included in this standalone release")
        return dict(executed=False, terms=a.terms, approved=False)
    if a.op == "blind":
        return blind(read_text(a.first), read_text(a.second), a.out)
    if a.op == "lint":
        text = read_text(a.draft)
        require(text.strip(), "empty manuscript")
        return dict(chars=len(text.strip()), errors=brief(text, a.person, a.length, a.forbid), findings=lint(text),
                    review_required=True)
    if a.op == "source-search":
        return public_search.lookup(a.provider, a.query, a.limit, a.public)
    if a.op == "mcp-search":
        return mcp_bridge.run(a.base_url, a.tool, load(a.arguments) if a.arguments else None, a.send)
    if a.op == "model-pair":
        return model_bridge.pair(a.base_url, a.model, read_text(a.baseline), read_text(a.candidate),
                                 a.max_tokens, a.send)
    if a.op == "model":
        return model_bridge.complete(a.base_url, a.model, read_text(a.prompt), a.max_tokens, a.send)
    if a.op == "chronicle":
        return chronicle.check(load(a.ledger))
    if a.op == "knowledge":
        return knowledge.normalize(a.provider, load(a.file), a.locator)
    if a.op == "measure":
        return benchmark.compare(load(a.manifest), Path(a.manifest).parent)
    if a.op == "recall":
        return recall.pack(load(a.scene), a.query, a.budget, a.controlled,
                           bind(a.engine) if a.engine else None, a.related,
                           load(a.history) if a.history else None, a.vector)
    if a.op == "threads":
        return threads.check(load(a.ledger), Path(a.ledger).parent)
    if a.op == "engine":
        base = chara_engine.base_url(a.base_url)
        if a.action == "status":
            return chara_engine.status(base)
        if a.action == "characters":
            return chara_engine.characters(base)
        if a.action == "search":
            return chara_engine.search(base, a.query, a.character, a.work, a.scene, a.limit, a.web)
        return chara_engine.voice(base, a.character_id, a.work, a.scene, a.limit)
    if a.op == "script" and a.action == "import":
        return graph_import.convert(read_text(a.file), a.format, a.title)
    if a.op == "script" and a.action == "render":
        text = script.render(load(a.script), a.format, load(a.scene)["cast"] if a.scene else None)
        if not a.out:
            return text
        with Path(a.out).open("x", encoding="utf-8-sig" if a.format == "csv" else "utf-8", newline="\n") as f:
            f.write(text)
        return dict(path=a.out)
    doc = load(a.scene)
    binding = bind(a.engine) if a.engine else None
    if a.op == "script":
        return script.check(doc, load(a.script), binding)
    if a.op == "inspect":
        return inspect(doc, read_text(a.draft), load(a.speakers) if a.speakers else None, binding)
    task, report, _ = prepare(doc, binding)
    require(not a.compact or a.format in {"report", "prompt", "studio"}, "--compact requires report, prompt or studio")
    if a.format == "request":
        session = load(a.session)["session"] if a.session else None
        require(a.location, "--location required for a test request")
        return request(doc, task, report, a.location, session)
    if a.format == "z7":
        return task
    from .prompt import build
    require(0 < a.budget <= 1000000, "invalid byte budget")
    prompt, ledger = build(task, model=a.model, budget=a.budget, count=lambda s: len(s.encode()), compact_mode=a.compact)
    if a.format == "studio":
        return dict(system_instruction=STUDIO, user_prompt=prompt, sent=False)
    if a.format == "prompt":
        return prompt
    report["packet"] = ledger
    report["evidence"] = {r: doc["sources"][r] for v in report["selected"].values() for r in v["refs"]}
    return report


def main(argv=None):
    a = options().parse_args(argv)
    try:
        result = dispatch(a)
        if isinstance(result, str):
            sys.stdout.write(result)
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return int(isinstance(result, dict) and bool(result.get("errors")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError,
            sqlite3.Error, YAML_ERROR, subprocess.TimeoutExpired) as exc:
        message = str(exc) if type(exc) is ValueError else type(exc).__name__
        print("zenith-novel: " + message, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
