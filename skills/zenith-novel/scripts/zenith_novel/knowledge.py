"""ZENITH Knowledge: normalize authorized metadata exports, never promote them to canon."""
from urllib.parse import urlparse
from .scene import require, label
import hashlib
import json

PROVIDERS = {
    "anilist": ("https://anilist.co/", "media"),
    "bangumi": ("https://bgm.tv/", "subject"),
    "vndb": ("https://vndb.org/", "visual-novel"),
    "mediawiki": (None, "wiki-page"),
    "fandom": (None, "wiki-page"),
    "wiki-gg": (None, "wiki-page"),
    "madb": (None, "media"),
    "narou": ("https://ncode.syosetu.com/", "web-novel"),
    "animedb": (None, "anime"),
    "pixiv-dic": (None, "wiki-page"),
    "atwiki": (None, "wiki-page"),
    "nicopedia": (None, "wiki-page"),
    "wikiwiki": (None, "wiki-page"),
    "hoyo-local": (None, "game-data"),
    "generic": (None, "metadata"),
}

def url(value):
    label(value)
    p = urlparse(value)
    require(p.scheme == "https" and p.hostname and not p.username and not p.password,
            "source locator must be an HTTPS URL")
    return value

def _items(data):
    if isinstance(data, list):
        return data
    require(isinstance(data, dict), "invalid metadata payload")
    for key in ("results", "data", "items"):
        if isinstance(data.get(key), list):
            return data[key]
    # Standard AniList GraphQL Page/Media data envelope.
    if isinstance(data.get("data"), dict):
        page = data["data"].get("Page", {})
        if isinstance(page, dict) and isinstance(page.get("media"), list):
            return page["media"]
        if isinstance(data["data"].get("Media"), dict):
            return [data["data"]["Media"]]
    if isinstance(data.get("query"), dict) and isinstance(data["query"].get("search"), list):
        return data["query"]["search"]
    return [data]

def normalize(provider, data, locator=None):
    require(provider in PROVIDERS, "unknown metadata provider")
    rows = _items(data)
    require(len(rows) <= 10000, "too many metadata rows")
    if locator is not None:
        url(locator)
    out, seen = [], set()
    for row in rows:
        require(isinstance(row, dict), "invalid metadata row")
        title = row.get("title") or row.get("name") or row.get("name_cn")
        if isinstance(title, dict):
            title = title.get("native") or title.get("romaji") or title.get("english")
        require(isinstance(title, str) and 0 < len(title) <= 500, "invalid metadata title")
        rid = row.get("id", row.get("pageid", row.get("ncode")))
        require(type(rid) in (str,int) and 0 < len(str(rid)) <= 128, "missing metadata ID")
        site = row.get("siteUrl") or row.get("url") or locator
        if not site:
            if provider == "anilist" and str(rid).isdigit():
                media_type = {"ANIME":"anime","MANGA":"manga"}.get(row.get("type"))
                if media_type:
                    site = f"https://anilist.co/{media_type}/{rid}"
            elif provider == "bangumi" and str(rid).isdigit():
                site = f"https://bgm.tv/subject/{rid}"
            elif provider == "vndb" and str(rid).startswith("v") and str(rid)[1:].isdigit():
                site = f"https://vndb.org/{rid}"
            elif provider == "narou" and str(rid).isalnum():
                site = f"https://ncode.syosetu.com/{rid.lower()}/"
        require(site is not None, "missing source URL; specify --locator")
        site = url(site)
        dedup = (str(rid), site, title)
        if dedup in seen:
            continue
        seen.add(dedup)
        # Do not import descriptions, snippets, prompts, copyrighted dialog or attachments.
        out.append(dict(provider=provider,id=str(rid),title=title,locator=site,
                        category=PROVIDERS[provider][1],approved=False))
    digest = hashlib.sha256(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return dict(status="candidates_only", approved=False, source_sha256=digest, items=out, network=False)
