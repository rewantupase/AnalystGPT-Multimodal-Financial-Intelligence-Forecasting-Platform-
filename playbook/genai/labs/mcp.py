"""A tiny MCP server and client following the 2026-07-28 rules: no handshake, no session."""
import http.client, json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from plot import record
from tools import call, describe, search_orders
V, P = "2026-07-28", "io.modelcontextprotocol/"
TOOLS = {f.__name__: f for f in (search_orders,)}
# region server
def handle(method, params):
    """Everything needed is inside the request, so any copy of the server can answer it."""
    if method == "server/discover":
        return {"supportedVersions": [V], "capabilities": {"tools": {}}, "ttlMs": 3_600_000, "cacheScope": "public"}
    if method == "tools/list":
        tools = [{"name": d["name"], "description": d["description"], "inputSchema": d["input_schema"]}
                 for d in map(describe, sorted(TOOLS.values(), key=lambda f: f.__name__))]   # fixed order: cacheable
        return {"tools": tools, "ttlMs": 300_000, "cacheScope": "public"}
    if method == "tools/call":
        if params["name"] not in TOOLS: raise ValueError("unknown tool")
        out = call(TOOLS[params["name"]], params.get("arguments", {}))
        return {"content": [{"type": "text", "text": json.dumps(out)}], "isError": not out["ok"]}
    raise LookupError(method)

class Server(BaseHTTPRequestHandler):
    def do_POST(self):
        r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        meta = r.get("params", {}).get("_meta", {})
        if self.headers.get("Origin") not in (None, "http://localhost"): return self.send_error(403)
        if self.headers.get("MCP-Protocol-Version") != meta.get(P + "protocolVersion") \
           or self.headers.get("Mcp-Method") != r["method"]:
            return self.reply(400, r, error={"code": -32020, "message": "Header mismatch"})
        if meta[P + "protocolVersion"] != V:
            return self.reply(400, r, error={"code": -32022, "message": "Unsupported version", "data": {"supported": [V]}})
        try: self.reply(200, r, result={"resultType": "complete", **handle(r["method"], r["params"])})
        except LookupError: self.reply(404, r, error={"code": -32601, "message": "Method not found"})
        except ValueError as e: self.reply(400, r, error={"code": -32602, "message": str(e)})

    def reply(self, status, request, **body):
        data = json.dumps({"jsonrpc": "2.0", "id": request["id"], **body}).encode()
        self.send_response(status); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
# endregion
    def log_message(self, *a): pass
# region client
def request(port, method, version=V, **params):
    params["_meta"] = {P + "protocolVersion": version, P + "clientCapabilities": {},
                       P + "clientInfo": {"name": "playbook", "version": "1.0"}}
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "MCP-Protocol-Version": version, "Mcp-Method": method}
    if "name" in params: headers["Mcp-Name"] = params["name"]
    c = http.client.HTTPConnection("127.0.0.1", port)
    c.request("POST", "/mcp", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), headers)
    r = c.getresponse(); return r.status, json.loads(r.read())
# endregion
if __name__ == "__main__":
    S = [ThreadingHTTPServer(("127.0.0.1", 0), Server) for _ in range(2)]; [threading.Thread(target=s.serve_forever, daemon=True).start() for s in S]; a, b = [s.server_address[1] for s in S]
    assert request(a, "server/discover")[1]["result"]["supportedVersions"] == [V]; t = request(a, "tools/list")[1]["result"]["tools"][0]["name"]
    s, r = request(b, "tools/call", name=t, arguments={"customer": "c1"}); assert s == 200 and not r["result"]["isError"]     # listed on one server, called on another
    assert request(a, "tools/call", name=t, arguments={})[1]["result"]["isError"]; assert request(a, "ping")[0] == 404; assert request(a, "tools/list", version="2025-11-25")[1]["error"]["code"] == -32022; record("mcp", ok=True)
