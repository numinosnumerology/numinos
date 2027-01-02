#!/usr/bin/env python3
"""Local stand-in for the NUMINOS API and MCP server: no key, no network, no cost.

    python3 examples/mock-server/server.py                # http://127.0.0.1:4010
    python3 examples/mock-server/server.py --port 5000 --strict

It calculates nothing. It replays answers recorded from the live API. A request that was never
recorded gets a real answer for a *different* input (see its `input` field), so the shape is right
and the numbers are not yours. `--strict` refuses such requests instead. Every answer says which
it is in the `X-Numinos-Mock` header: `recorded`, `example` or `simulated`.

Any non-empty key is accepted. `nag_empty` starts without credit, to practise the 402 recharge.
"""
import argparse
import json
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SPEC = load("spec/openapi.json")["components"]["schemas"]
TOOLS = load("spec/mcp-tools.json")
REQUIRED = {
    endpoint: SPEC[ref.rsplit("/", 1)[1]]["required"]
    for endpoint, ref in SPEC["CalculationRequest"]["discriminator"]["mapping"].items()
}
FIXTURES = load("benchmarks/fixtures.json")
RECORDED = {}  # endpoint or tool name -> [(params, status, answer)]
for vector in load("benchmarks/golden-vectors.json")["vectors"]:
    if vector["id"] in FIXTURES:
        saved = FIXTURES[vector["id"]]
        if saved["status"] in (200, 400):
            name = vector.get("endpoint") or vector.get("tool")
            RECORDED.setdefault(name, []).append((vector["params"], saved["status"], saved["response"]))
RECHARGES = {"small": (500, 125), "medium": (2000, 500), "large": (5000, 1250)}


def find(name, params, strict):
    """(kind, status, answer) for an exact recording, else any success with the same shape, else None."""
    saved = RECORDED.get(name, [])
    for known, status, answer in saved:
        if known == params:
            return "recorded", status, answer
    if not strict and not params.get("compact"):
        for known, status, answer in saved:
            if status == 200 and not known.get("compact"):
                return "example", status, answer
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    strict = False
    quiet = False
    funded = set()  # keys that recharged while the server ran

    def log_message(self, format, *args):  # noqa: A002 - signature of the base class
        if not self.quiet:
            print(f"{self.command} {self.path} {args[1] if len(args) > 1 else ''}", flush=True)

    def reply(self, status, body=None, kind="simulated"):
        data = b"" if body is None else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Request-Id", f"mock-{uuid.uuid4()}")
        self.send_header("X-Numinos-Mock", kind)
        self.end_headers()
        self.wfile.write(data)

    def refuse_without_key(self):
        """Same answers as the live API: 401 without a key, 402 without credit."""
        key = self.headers.get("X-API-Key", "")
        if not key:
            self.reply(401, {
                "error": "invalid_api_key",
                "message": "A NUMINOS API key is required. This is the mock server: any value works here. "
                           "For real answers create a key at https://www.numinosnumerology.com/account",
            })
        elif key == "nag_empty" and key not in self.funded:
            base = f"http://{self.headers.get('Host', '127.0.0.1')}"
            self.reply(402, {
                "error": "payment_required", "message": "Agent has insufficient credits for this call.",
                "payment_url": "https://www.numinosnumerology.com/pricing", "price_cents": 4,
                "auto_pay_eligible": True, "pay_endpoint": f"{base}/agent-pay",
                "balance_endpoint": f"{base}/agent-pay/balance", "balance_cents": 0,
                "spending_limit_cents": 2000, "period_spent_cents": 0, "limit_exceeded": False,
                "remediation": "Recharge by POSTing recharge_option to the pay_endpoint, then retry this call.",
            })
        else:
            return False
        return True

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/agent-pay/balance":
            empty = self.headers.get("X-API-Key") == "nag_empty" and "nag_empty" not in self.funded
            self.reply(200, {
                "agent_key_status": "active", "balance_cents": 0 if empty else 500,
                "calls_remaining": 0 if empty else 125, "free_calls_remaining": 0,
                "total_calls_available": 0 if empty else 125, "spending_limit_cents": 2000,
                "period_spent_cents": 0, "auto_recharge": False, "per_call_cost_cents": 4,
            })
        elif path == "/numinos-mcp":
            self.reply(405, {"error": "method_not_allowed"})
        elif path != "/":
            self.reply(404, {"error": "not_found", "message": f"{path} is not mocked"})
        else:
            self.reply(200, {"mock": True, "rest": "/numinos-api", "mcp": "/numinos-mcp", "pay": "/agent-pay"})

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        path = urlsplit(self.path).path
        handler = {"/numinos-api": self.calculate, "/numinos-mcp": self.mcp, "/agent-pay": self.pay}.get(path)
        if handler is None:
            self.reply(404, {"error": "not_found", "message": f"{path} is not mocked"})
            return
        try:
            body = json.loads(raw)
            if not isinstance(body, dict):
                raise ValueError("not an object")
        except ValueError:
            self.reply(400, {"error": "invalid_json", "message": "The request body is not a JSON object."})
            return
        handler(body)

    def calculate(self, body):
        if self.refuse_without_key():
            return
        endpoint = body.pop("endpoint", None)
        if endpoint not in REQUIRED:
            self.reply(400, {"error": "invalid_request", "message": f"Unknown endpoint. Use one of: {', '.join(REQUIRED)}"})
            return
        found = find(endpoint, body, self.strict)
        missing = [name for name in REQUIRED[endpoint] if name != "endpoint" and name not in body]
        if found and found[0] == "recorded":
            self.reply(found[1], found[2], found[0])
        elif missing:
            self.reply(400, {"error": "missing_required_param", "message": f"{missing[0]} is required"})
        elif found:
            self.reply(found[1], found[2], found[0])
        else:
            self.reply(501, {"error": "mock_not_recorded",
                             "message": "The mock server has no recorded answer for this request. Use a real key for it."})

    def pay(self, body):
        cents, calls = RECHARGES.get(body.get("recharge_option"), (None, None))
        if cents is None:
            self.reply(400, {"error": "invalid_request", "message": "recharge_option must be small, medium or large"})
            return
        self.funded.add(self.headers.get("X-API-Key", ""))
        self.reply(200, {
            "success": True, "message": "Mock recharge. No money was charged.", "amount_cents": cents,
            "calls_added": calls, "new_balance_cents": cents, "calls_available": calls,
            "payment_intent_id": str(uuid.uuid4()),
        })

    def mcp(self, body):
        method, params = body.get("method"), body.get("params") or {}
        if "id" not in body:  # notification
            self.reply(202)
            return
        kind = "simulated"
        if method == "initialize":
            result = {
                "protocolVersion": TOOLS["protocolVersion"], "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "numinos-mock", "version": TOOLS["serverVersion"]},
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result, kind = {"tools": TOOLS["tools"]}, "recorded"
        elif method == "tools/call":
            if self.refuse_without_key():
                return
            found = find(params.get("name"), params.get("arguments") or {}, self.strict)
            if found:
                kind, status, answer = found
                answer = answer if status != 200 else answer["result"]
                result = {"content": [{"type": "text", "text": json.dumps(answer, ensure_ascii=False)}],
                          **({"isError": True} if status != 200 else {})}
            else:
                known = ", ".join(sorted(n for n in RECORDED if n not in REQUIRED))
                text = f"The mock server has no recorded answer for this call. Recorded tools: {known}"
                result = {"content": [{"type": "text", "text": text}], "isError": True}
        else:
            self.reply(200, {"jsonrpc": "2.0", "id": body["id"],
                             "error": {"code": -32601, "message": f"{method} is not mocked"}})
            return
        self.reply(200, {"jsonrpc": "2.0", "id": body["id"], "result": result}, kind)


def create_server(port=4010, strict=False, quiet=False):
    handler = type("MockHandler", (Handler,), {"strict": strict, "quiet": quiet, "funded": set()})
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


def main():
    parser = argparse.ArgumentParser(description="Local NUMINOS mock: replays recorded answers, calculates nothing.")
    parser.add_argument("--port", type=int, default=4010)
    parser.add_argument("--strict", action="store_true", help="refuse requests that were never recorded")
    options = parser.parse_args()
    server = create_server(options.port, options.strict)
    base = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"NUMINOS mock, recorded answers only\n  REST {base}/numinos-api\n  MCP  {base}/numinos-mcp", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
