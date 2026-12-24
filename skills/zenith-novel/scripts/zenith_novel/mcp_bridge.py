"""ZENITH MCP: opt-in local stateless MCP read-only discovery and calls."""
import json
from urllib.request import build_opener, ProxyHandler, Request
from urllib.error import HTTPError, URLError
from .engine import _local_origin, _NoRedirect, MAX_RESPONSE_BYTES
from .scene import require
import re

VERSION="2026-07-28"

def _request(base, method, params, name=None):
    base=_local_origin(base)
    payload=dict(jsonrpc="2.0",id=1,method=method,params=params)
    payload["params"]=dict(params,_meta={
        "io.modelcontextprotocol/protocolVersion":VERSION,
        "io.modelcontextprotocol/clientInfo":{"name":"ZENITH Novel","version":"1.7"},
        "io.modelcontextprotocol/clientCapabilities":{}})
    headers={"Content-Type":"application/json","Accept":"application/json","MCP-Protocol-Version":VERSION,
             "Mcp-Method":method}
    if name:headers["Mcp-Name"]=name
    return Request(base+"/mcp",data=json.dumps(payload,ensure_ascii=False).encode(),headers=headers)

def _fetch(req):
    try:
        with build_opener(ProxyHandler({}),_NoRedirect()).open(req,timeout=20) as r:
            raw=r.read(MAX_RESPONSE_BYTES+1)
            require(len(raw)<=MAX_RESPONSE_BYTES,"MCP response too large")
            return json.loads(raw.decode())
    except (HTTPError,URLError,TimeoutError,UnicodeError,json.JSONDecodeError) as error:
        raise ValueError("local MCP unavailable: "+type(error).__name__) from error

def _result(reply):
    require(isinstance(reply,dict) and reply.get("id")==1 and "error" not in reply
            and isinstance(reply.get("result"),dict),"MCP failed or unsupported response")
    return reply["result"]

def run(base,tool=None,arguments=None,send=False,transport=_fetch):
    base=_local_origin(base)
    require(tool is None or isinstance(tool,str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,128}",tool),
            "invalid MCP tool name")
    require(arguments is None or isinstance(arguments,dict),"expected arguments object")
    require(len(json.dumps(arguments or {},ensure_ascii=False).encode())<=16000,"arguments too large")
    if not send:
        return dict(sent=False,protocol=VERSION,endpoint=base+"/mcp",tool=tool)
    # Only first page; no automatic retries or broad tool enumeration.
    listing=_result(transport(_request(base,"tools/list",{})))
    rows=listing.get("tools")
    require(isinstance(rows,list),"invalid MCP tool list")
    safe={r["name"]:r for r in rows if isinstance(r,dict) and isinstance(r.get("name"),str)
          and isinstance(r.get("annotations"),dict) and r["annotations"].get("readOnlyHint") is True}
    if tool is None:
        return dict(sent=True,tools=sorted(safe),approved=False)
    require(tool in safe,"tool not declared read-only; no call")
    result=_result(transport(_request(base,"tools/call",{"name":tool,"arguments":arguments or {}},tool)))
    require(not result.get("isError"),"MCP tool reported failure")
    # Untrusted tool output is never run or automatically passed into the writer.
    return dict(sent=True,status="candidates_only",approved=False,result=result)
