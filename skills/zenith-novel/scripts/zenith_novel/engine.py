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
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler

DEFAULT_URL = "http://127.0.0.1:18081"
TIMEOUT = 5
MAX_RESPONSE_BYTES = 8 * 1024 * 1024


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _local_origin(value):
    try:
        if not value or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in value):
            raise ValueError
        origin = urlsplit(value)
        if (origin.scheme != "http" or origin.hostname not in {"127.0.0.1", "::1", "localhost"}
                or origin.username is not None or origin.password is not None
                or origin.path not in {"", "/"} or "?" in value or "#" in value
                or not origin.port):
            raise ValueError
        host = "[::1]" if origin.hostname == "::1" else "127.0.0.1"
        return f"http://{host}:{origin.port}"
    except (ValueError, TypeError):
        raise ValueError("ZENITH Engine は明示ポート付きのローカル HTTP のみ対応します") from None


def base_url(explicit=None):
    return _local_origin(explicit or os.environ.get("ZENITH_ENGINE_URL") or DEFAULT_URL)


def _get(base, path, params=None):
    base = _local_origin(base)
    url = base + path
    if params:
        url += "?" + urlencode({k: v for k, v in params.items() if v is not None})
    try:
        with build_opener(ProxyHandler({}), _NoRedirect()).open(url, timeout=TIMEOUT) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise ValueError("ZENITH Engine 応答が上限を超えました。検索件数を減らしてください。")
            return json.loads(raw.decode("utf-8"))
    except HTTPError as exc:
        raise ValueError(f"ZENITH Engine サービスがエラーを返しました（{exc.code}）: {base}{path}") from exc
    except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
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
