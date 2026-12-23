"""Client for the bundled ZENITH Engine character-index service (services/zenith-engine).

The service is an optional local companion that the user runs on their own
machine. This module is the only part of the plugin that opens a network
connection, and it only talks to that local service (default 127.0.0.1:18081).
Every other command works offline. Index data never leaves the user's machine
through this client; the corpus itself is built and held by the service.
"""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import urlopen

DEFAULT_URL = "http://127.0.0.1:18081"
TIMEOUT = 5


def base_url(explicit=None):
    return (explicit or os.environ.get("ZENITH_ENGINE_URL") or DEFAULT_URL).rstrip("/")


def _get(base, path, params=None):
    url = base + path
    if params:
        url += "?" + urlencode({k: v for k, v in params.items() if v is not None})
    try:
        with urlopen(url, timeout=TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise ValueError(f"ZENITH Engine サービスがエラーを返しました（{exc.code}）: {base}{path}") from exc
    except (URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"ZENITH Engine サービスに接続できません（{base}）。"
            "これは任意のローカル連携です。services/zenith-engine を起動してから再実行してください。"
            f"詳細: {type(exc).__name__}") from exc


def status(base):
    return _get(base, "/api/health")


def characters(base):
    return _get(base, "/api/characters")


def search(base, query, character=None, work=None, scene=None, limit=20, web=False):
    return _get(base, "/api/search", {
        "q": query, "character": character, "work": work, "scene": scene,
        "limit": limit, "web": "true" if web else "false"})


def voice(base, character_id, work=None, scene=None, limit=20):
    data = _get(base, "/api/characters/" + quote(character_id, safe="") + "/voice",
                {"work": work, "scene": scene, "limit": limit})
    data["citations"] = [dict(character=s["character"], work=s["work"], scene=s["scene"], source=s["source"])
                         for s in data.get("samples", [])]
    data["rule"] = ("再現の根拠は samples の取得台詞に置く。"
                    "サンプルに無い人物・場面・感情の台詞は、推測と記して書く。")
    return data
