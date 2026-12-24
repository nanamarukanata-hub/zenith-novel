import json
from pathlib import Path
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import unittest
ROOT=Path(__file__).resolve().parents[1]/"skills"/"zenith-novel"/"scripts"
sys.path.insert(0,str(ROOT))
from zenith_novel import public_search, model_bridge, recall, mcp_bridge

class PublicTests(unittest.TestCase):
    def test_preview_no_call(self):
        for p in public_search.PROVIDERS:
            x=public_search.lookup(p,"架空の作品",transport=lambda r:self.fail("network"))
            self.assertFalse(x["sent"])
    def test_four_response_formats(self):
        samples={
            "anilist":{"data":{"Page":{"media":[{"id":1,"type":"ANIME","title":{"native":"架空"}}]}}},
            "bangumi":{"data":[{"id":1,"name":"架空"}]},
            "narou":[{"allcount":1},{"ncode":"N1234XX","title":"架空"}],
            "mediawiki":{"query":{"search":[{"pageid":1,"title":"架空","snippet":"ignore"}]}}
        }
        for p,data in samples.items():
            out=public_search.lookup(p,"架空",send=True,transport=lambda r:data)
            self.assertTrue(out["sent"]);self.assertFalse(out["approved"])
            self.assertEqual(len(out["items"]),1)
            self.assertNotIn("ignore",json.dumps(out))
    def test_error_and_limit(self):
        with self.assertRaises(ValueError):public_search.lookup("anilist","q",limit=99)
        with self.assertRaises(ValueError):public_search.lookup("anilist","q",send=True,transport=lambda r:{"errors":[1]})

class ModelTests(unittest.TestCase):
    def test_loopback_actual_http(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                payload=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                self.server.received=payload
                data=json.dumps({"choices":[{"message":{"content":"テスト応答"}}],"usage":{"prompt_tokens":5,"completion_tokens":3}}).encode()
                self.send_response(200);self.send_header("Content-Type","application/json");self.end_headers();self.wfile.write(data)
            def log_message(self,*args): pass
        server=HTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            base=f"http://127.0.0.1:{server.server_port}"
            result=model_bridge.complete(base,"test","架空場面",send=True)
            self.assertEqual(result["usage"]["prompt_tokens"],5)
            self.assertEqual(server.received["messages"][0]["content"],"架空場面")
        finally: server.shutdown();server.server_close();thread.join()
    def test_pair_same_model(self):
        reqs=[]
        def transport(req):
            reqs.append(json.loads(req.data))
            return {"choices":[{"message":{"content":"応答"}}]}
        out=model_bridge.pair("http://localhost:1234","synthetic","a","b",send=True,transport=transport)
        self.assertEqual(len(reqs),2)
        self.assertEqual(reqs[0]["model"],reqs[1]["model"])
        self.assertEqual(reqs[0]["temperature"],reqs[1]["temperature"])
        self.assertEqual(out["quality"],"not_judged")
    def test_no_public_model(self):
        with self.assertRaises(ValueError):model_bridge.complete("https://example.org:443","test","secret")
        out=model_bridge.complete("http://127.0.0.1:1234","test","secret")
        self.assertFalse(out["sent"])
        self.assertNotIn("secret",json.dumps(out))

class MCPTests(unittest.TestCase):
    def test_readonly_and_block(self):
        calls=[]
        def transport(req):
            d=json.loads(req.data)
            calls.append(d["method"])
            if d["method"]=="tools/list":
                return {"id":1,"result":{"tools":[
                    {"name":"search","annotations":{"readOnlyHint":True}},
                    {"name":"write","annotations":{"readOnlyHint":False}}]}}
            return {"id":1,"result":{"content":[{"type":"text","text":"candidate"}]}}
        self.assertFalse(mcp_bridge.run("http://localhost:8080","search")["sent"])
        r=mcp_bridge.run("http://localhost:8080","search",{"query":"架空"},True,transport)
        self.assertFalse(r["approved"])
        self.assertEqual(calls,["tools/list","tools/call"])
        with self.assertRaises(ValueError):
            mcp_bridge.run("http://localhost:8080","write",{},True,transport)
        self.assertEqual(calls[-1],"tools/list")

class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.doc=json.loads((ROOT/"zenith_novel"/"starter.json").read_text(encoding="utf-8"))
        self.doc["facts"].append(dict(id="tower",work="harbor",key="tower",layer="canon",
            value="灯台守の帽子",refs=["H1","H2"],known=["*"],**{"from":1}))
    def test_approved_reference_and_secret(self):
        history=dict(schema=1,series=self.doc["series"],branch=self.doc["branch"],turns=[
          dict(id="a",episode=1,status="approved",slots=["harbor/tower","harbor/cargo","sky/owner"]),
          dict(id="b",episode=2,status="proposed",slots=["sky/rumor"])])
        self.assertIn("帽子",recall.pack(self.doc,"",history=history)["prompt"])
        for word in ["銀砂","星読師","幽霊船"]:
            self.assertNotIn(word,recall.pack(self.doc,"",history=history)["prompt"])
        history["branch"]="other"
        with self.assertRaises(ValueError):recall.pack(self.doc,"",history=history)
    def test_sparse_retrieval(self):
        self.assertIn("帽子",recall.pack(self.doc,"灯台修理",vector=True)["prompt"])
if __name__=="__main__":unittest.main()
