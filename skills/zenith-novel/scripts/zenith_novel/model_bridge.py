"""Optional loopback model bridge; explicit, bounded, no automatic external calls."""
import json
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError, URLError
from .engine import _local_origin, _NoRedirect, MAX_RESPONSE_BYTES
from .scene import require

def complete(base,model,prompt,max_tokens=512,send=False,transport=None):
    base=_local_origin(base)
    require(isinstance(model,str) and 0<len(model)<=200 and not any(ord(c)<32 for c in model),"invalid model ID")
    require(isinstance(prompt,str) and 0<len(prompt.encode())<=1000000,"invalid prompt size")
    require(type(max_tokens) is int and 1<=max_tokens<=8192,"invalid max tokens")
    if not send:
        return dict(sent=False,model=model,prompt_bytes=len(prompt.encode()),endpoint=base+"/v1/chat/completions")
    body=dict(model=model,messages=[{"role":"user","content":prompt}],temperature=0,max_tokens=max_tokens,stream=False)
    req=Request(base+"/v1/chat/completions",data=json.dumps(body,ensure_ascii=False).encode(),
                headers={"Content-Type":"application/json","Accept":"application/json"})
    if transport is None:
        try:
            with build_opener(ProxyHandler({}),_NoRedirect()).open(req,timeout=120) as r:
                raw=r.read(MAX_RESPONSE_BYTES+1)
                require(len(raw)<=MAX_RESPONSE_BYTES,"model response exceeds limit")
                data=json.loads(raw.decode())
        except (HTTPError,URLError,TimeoutError,UnicodeError,json.JSONDecodeError) as error:
            raise ValueError("loopback model unavailable: "+type(error).__name__) from error
    else:
        data=transport(req)
    text=data["choices"][0]["message"]["content"]
    require(isinstance(text,str) and text.strip(),"no generated text")
    usage=data.get("usage",{})
    return dict(sent=True,model=model,text=text,prompt_bytes=len(prompt.encode()),
                usage={k:v for k,v in usage.items() if k in ("prompt_tokens","completion_tokens","total_tokens") and type(v) is int and v>=0})

def pair(base,model,baseline,candidate,max_tokens=512,send=False,transport=None):
    """Same model / temperature / output limit. Caller supplies comparable prompts."""
    require(baseline!=candidate,"paired prompts must differ")
    a=complete(base,model,baseline,max_tokens,send,transport)
    b=complete(base,model,candidate,max_tokens,send,transport)
    return dict(baseline=a,candidate=b,model=model,sent=send,
                quality="not_judged", paired=True)
