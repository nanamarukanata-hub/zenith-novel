"""Explicit public metadata lookup. Fixed official endpoints; no user data files."""
import json
from urllib.parse import urlencode
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError, URLError
from .engine import _NoRedirect, MAX_RESPONSE_BYTES
from .scene import require
from .knowledge import normalize

PROVIDERS=("anilist","bangumi","narou","mediawiki")
AGENT="ZENITH-Novel/1.7 (https://github.com/nanamarukanata-hub/zenith-novel)"

def request(provider, query, limit):
    require(provider in PROVIDERS,"unsupported public source")
    require(isinstance(query,str) and 0<len(query.strip())<=200 and not any(ord(c)<32 for c in query),
            "expected short public search terms")
    require(type(limit) is int and 1<=limit<=20,"limit must be 1-20")
    data=None
    if provider=="anilist":
        endpoint="https://graphql.anilist.co"
        data={"query":"query($q:String,$n:Int){Page(perPage:$n){media(search:$q,isAdult:false){id type title{native romaji english} siteUrl}}}","variables":{"q":query,"n":limit}}
    elif provider=="bangumi":
        endpoint="https://api.bgm.tv/v0/search/subjects?"+urlencode({"limit":limit})
        data={"keyword":query,"filter":{"nsfw":False}}
    elif provider=="narou":
        endpoint="https://api.syosetu.com/novelapi/api/?"+urlencode({"out":"json","word":query,"lim":limit,"of":"t-n"})
    else:
        endpoint="https://ja.wikipedia.org/w/api.php?"+urlencode({"action":"query","list":"search","srsearch":query,"srlimit":limit,"format":"json"})
    return Request(endpoint,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),
                   headers={"User-Agent":AGENT,"Accept":"application/json","Content-Type":"application/json"})

def fetch(req):
    try:
        with build_opener(ProxyHandler({}),_NoRedirect()).open(req,timeout=8) as r:
            raw=r.read(MAX_RESPONSE_BYTES+1)
            require(len(raw)<=MAX_RESPONSE_BYTES,"public response exceeds limit")
            return json.loads(raw.decode("utf-8"))
    except (HTTPError,URLError,TimeoutError,UnicodeError,json.JSONDecodeError) as error:
        raise ValueError("public source unavailable: "+type(error).__name__) from error

def lookup(provider,query,limit=6,send=False,transport=fetch):
    req=request(provider,query,limit)
    if not send:
        return dict(provider=provider,method=req.get_method(),endpoint=req.full_url.split("?")[0],
                    sent=False,approved=False)
    data=transport(req)
    if isinstance(data,dict):
        require(not data.get("errors") and not data.get("error"),"public provider reported an error")
    if provider=="narou":
        require(isinstance(data,list),"invalid web novel response")
        data=[r for r in data if isinstance(r,dict) and "ncode" in r]
    if provider=="mediawiki":
        require(isinstance(data,dict),"invalid wiki response")
        rows=data.get("query",{}).get("search",[])
        require(isinstance(rows,list),"invalid wiki search response")
        data=[dict(id=r["pageid"],title=r["title"],url="https://ja.wikipedia.org/?curid="+str(r["pageid"])) for r in rows]
    result=normalize(provider,data)
    result.update(network=True,sent=True,items=result["items"][:limit])
    return result
