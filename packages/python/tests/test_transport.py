"""Failures over a real HTTP server: mocks cannot show stalled bodies, resets or redirects."""

import asyncio
import copy
import json
import pickle
import threading
import time
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from numinos import AsyncNuminosClient, NuminosApiError, NuminosClient, NuminosValidationError, __version__

KEY = "nag_test"
OK = {"result": {"reduced": 3}}


class Server:
    def __init__(self, respond):
        self.seen = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def handle_any(self):
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                outer.seen.append((self.command, self.path, {k.lower(): v for k, v in self.headers.items()}, body))
                respond(self, len(outer.seen))

            do_GET = do_POST = handle_any

            def log_message(self, *args):
                pass

            def reply(self, status, body, **headers):
                raw = body if isinstance(body, bytes) else json.dumps(body).encode()
                self.send_response(status)
                for name, value in headers.items():
                    self.send_header(name.replace("_", "-"), value)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        self.http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.http.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.http.server_port}/numinos-api"
        threading.Thread(target=self.http.serve_forever, args=(0.02,), daemon=True).start()


@pytest.fixture
def serve():
    servers = []

    def start(respond):
        servers.append(Server(respond))
        return servers[-1]

    yield start
    for s in servers:
        s.http.shutdown()
        s.http.server_close()


@pytest.fixture(params=["sync", "async"])
def run(request):
    """run(server, method, *args, config={}, **kwargs) on both clients."""
    def go(server, method, *args, config=None, **kwargs):
        config = {"api_key": KEY, "base_url": server.url, **(config or {})}
        if request.param == "sync":
            with NuminosClient(**config) as client:
                return getattr(client, method)(*args, **kwargs)

        async def main():
            async with AsyncNuminosClient(**config) as client:
                return await getattr(client, method)(*args, **kwargs)
        return asyncio.run(main())
    return go


def failure(call, *args, **kwargs):
    with pytest.raises(NuminosApiError) as exc:
        call(*args, **kwargs)
    return exc.value


def test_trickling_body_cannot_outlive_the_timeout(serve, run):
    def trickle(h, n):
        h.send_response(200)
        h.send_header("Content-Length", "1000")
        h.end_headers()
        try:
            for _ in range(40):
                h.wfile.write(b" ")
                h.wfile.flush()
                time.sleep(0.05)
        except OSError:
            pass
        h.close_connection = True
    server, start = serve(trickle), time.monotonic()
    e = failure(run, server, "life_path", "1990-05-15", config={"timeout": 0.3})
    assert (e.status, e.code, e.outcome_unknown) == (0, "timeout", True)
    assert time.monotonic() - start < 1.5
    assert len(server.seen) == 1


def test_short_429_and_503_are_retried_with_one_idempotency_key(serve, run):
    server = serve(lambda h, n: h.reply({1: 429, 2: 503}.get(n, 200), OK, Retry_After="0"))
    assert run(server, "life_path", "1990-05-15") == {"reduced": 3}
    keys = {s[2]["idempotency-key"] for s in server.seen}
    assert len(server.seen) == 3 and len(keys) == 1


def test_daily_limit_is_reported_not_slept_through(serve, run):
    server = serve(lambda h, n: h.reply(429, {"error": "rate_limit_exceeded", "retry_after_seconds": 3600}))
    e = failure(run, server, "life_path", "1990-05-15")
    assert e.retry_after_seconds == 3600 and e.help_url.endswith("/pricing")
    assert len(server.seen) == 1


@pytest.mark.parametrize("status", [500, 502, 504])
def test_possible_charge_is_not_repeated_unless_asked(serve, run, status):
    server = serve(lambda h, n: h.reply(status if n in (1, 2) else 200, OK if n > 2 else {"error": "internal_error"}))
    e = failure(run, server, "life_path", "1990-05-15")
    assert e.outcome_unknown and len(server.seen) == 1
    run(server, "life_path", "1990-05-15", config={"retry_unknown_outcome": True})
    assert len(server.seen) == 3


def test_dropped_connection_is_not_repeated_but_a_refused_one_is(serve, run, monkeypatch):
    def drop(h, n):
        h.close_connection = True
        h.connection.close()
    server = serve(drop)
    e = failure(run, server, "life_path", "1990-05-15")
    assert (e.status, e.code, e.outcome_unknown) == (0, "network_error", True)
    assert len(server.seen) == 1

    server.http.shutdown()
    server.http.server_close()
    attempts = []
    for cls in (NuminosClient, AsyncNuminosClient):
        original = cls._attempt
        monkeypatch.setattr(cls, "_attempt", lambda self, r, o=original: (attempts.append(1), o(self, r))[1])
    e = failure(run, server, "life_path", "1990-05-15", config={"max_retries": 1})
    assert e.code == "network_error" and not e.outcome_unknown and len(attempts) == 2


@pytest.mark.parametrize("status", [400, 401, 402, 404])
def test_client_errors_are_never_retried(serve, run, status):
    server = serve(lambda h, n: h.reply(status, {"error": "x"}, X_Request_Id="req-1"))
    e = failure(run, server, "life_path", "1990-05-15")
    assert (e.status, e.request_id, e.outcome_unknown) == (status, "req-1", False)
    assert [s[1] for s in server.seen] == ["/numinos-api"]  # in particular: a 402 never recharges


@pytest.mark.parametrize("body", [b"<html>", b"", b"null", b"[1]", b'"x"', b'{"error":"boom"}', b'{"result":', b"\xff", b"[" * 100_000])
def test_unusable_success_is_an_api_error(serve, run, body):
    e = failure(run, serve(lambda h, n: h.reply(200, body)), "life_path", "1990-05-15")
    assert e.code == "invalid_response" and e.outcome_unknown


def test_non_json_error_keeps_its_text(serve, run):
    e = failure(run, serve(lambda h, n: h.reply(400, b"Bad gateway page")), "life_path", "1990-05-15")
    assert "Bad gateway page" in str(e)
    e = failure(run, serve(lambda h, n: h.reply(400, [1])), "life_path", "1990-05-15")
    assert e.code == "http_error"


def test_retry_after_http_date_and_nonsense(serve, run):
    at = format_datetime(datetime.now(timezone.utc) + timedelta(seconds=90), usegmt=True)
    e = failure(run, serve(lambda h, n: h.reply(429, {}, Retry_After=at)), "life_path", "1990-05-15")
    assert 80 < e.retry_after_seconds <= 91
    e = failure(run, serve(lambda h, n: h.reply(400, {}, Retry_After="soon")), "life_path", "1990-05-15")
    assert e.retry_after_seconds is None


def test_key_is_not_sent_to_a_redirect_target(serve, run):
    other = serve(lambda h, n: h.reply(200, OK))
    server = serve(lambda h, n: h.reply(307, {}, Location=other.url))
    assert failure(run, server, "life_path", "1990-05-15").code == "unexpected_redirect"
    assert other.seen == []


def test_key_is_not_in_errors_or_repr(serve, run):
    secret = "nag_" + "s3cr3t" * 4
    server = serve(lambda h, n: h.reply(401, {"error": "invalid_api_key", "message": f"Bad key {secret}"}))
    e = failure(run, server, "life_path", "1990-05-15", config={"api_key": secret})
    assert secret not in f"{e} {e!r} {e.body} {NuminosClient(secret)!r}"
    assert e.help_url.endswith("/account")


def test_broken_keys_and_unsafe_addresses_are_refused():
    for bad in ("nag_a b", "nag_a\nX-Evil: 1", "nag_\u043a", None, 5):
        with pytest.raises(NuminosValidationError) as exc:
            NuminosClient(bad)
        assert not isinstance(bad, str) or bad not in str(exc.value)
    for url in ("http://example.com", "ftp://example.com", "nope", "https://[", "https://u:p@example.com",
                "https://example.com?a=1", "https://example.com:99999", None):
        with pytest.raises(NuminosValidationError):
            NuminosClient(KEY, base_url=url)
    for bad in ({"timeout": 0}, {"timeout": float("nan")}, {"timeout": float("inf")}, {"timeout": None},
                {"max_retries": -1}, {"max_retries": 1.5}, {"max_retries": True}):
        with pytest.raises(NuminosValidationError):
            NuminosClient(KEY, **bad)


def test_headers(serve, run):
    server = serve(lambda h, n: h.reply(200, OK))
    run(server, "life_path", "1990-05-15", config={"api_key": KEY + "\n"})
    headers = server.seen[0][2]
    assert headers["x-api-key"] == KEY
    assert headers["x-client-info"] == headers["user-agent"] == f"numinos-python/{__version__}"


def test_connection_is_reused_across_calls_and_threads(serve):
    ports = set()

    def respond(h, n):
        ports.add(h.client_address[1])
        h.reply(200, OK)
    server = serve(respond)
    with NuminosClient(KEY, base_url=server.url) as client:
        for _ in range(5):
            client.life_path("1990-05-15")
        assert len(ports) == 1
        threads = [threading.Thread(target=client.life_path, args=("1990-05-15",)) for _ in range(8)]
        [t.start() for t in threads]
        [t.join() for t in threads]
    assert len(server.seen) == 13


def test_errors_survive_pickle_and_copy():
    e = NuminosApiError(402, {"error": "payment_required", "message": "m"}, 3, request_id="r",
                        idempotency_key="k", outcome_unknown=True)
    for other in (pickle.loads(pickle.dumps(e)), copy.copy(e)):
        assert other.__dict__ == e.__dict__ and str(other) == str(e)
    v = pickle.loads(pickle.dumps(NuminosValidationError("birth_date", "bad")))
    assert (v.field, str(v)) == ("birth_date", "birth_date: bad")


def test_balance_and_payment_status(serve, run):
    def respond(h, n):
        h.reply(500 if n == 1 else 200, {"status": "succeeded"} if "status" in h.path else {"balance_cents": 496})
    server = serve(respond)
    assert run(server, "balance") == {"balance_cents": 496}  # free, so the 500 is retried
    assert run(server, "payment_status", "a&b") == {"status": "succeeded"}
    assert [s[:2] for s in server.seen] == [
        ("GET", "/agent-pay/balance"), ("GET", "/agent-pay/balance"), ("GET", "/agent-pay/status?payment_intent_id=a%26b")]


def test_recharge_is_never_repeated_by_the_sdk(serve, run):
    def respond(h, n):
        if n == 1:
            h.close_connection = True
            h.connection.close()
        else:
            h.reply(200, {"success": True, "calls_added": 125})
    server = serve(respond)
    e = failure(run, server, "recharge", "small", config={"max_retries": 5, "retry_unknown_outcome": True})
    assert e.outcome_unknown and len(server.seen) == 1
    run(server, "recharge", "small", idempotency_key=e.idempotency_key)
    assert server.seen[0][2]["idempotency-key"] == server.seen[1][2]["idempotency-key"]
    assert json.loads(server.seen[1][3]) == {"recharge_option": "small"}


def test_refused_recharge_raises(serve, run):
    server = serve(lambda h, n: h.reply(200, {"success": False, "limit_exceeded": True}))
    e = failure(run, server, "recharge", amount_cents=700)
    assert e.code == "recharge_failed" and e.body["limit_exceeded"] is True


def test_impossible_recharges_send_nothing(serve):
    server = serve(lambda h, n: h.reply(200, OK))
    with NuminosClient(KEY, base_url=server.url) as client:
        for args, kwargs in ((("huge",), {}), ((), {}), ((500,), {}), ((), {"amount_cents": 0}),
                             ((), {"amount_cents": 1.5}), ((), {"amount_cents": True}), (("small",), {"amount_cents": 500})):
            with pytest.raises(NuminosValidationError):
                client.recharge(*args, **kwargs)
    with pytest.raises(NuminosValidationError, match="nag_"):
        NuminosClient("nmk_test", base_url=server.url).balance()
    assert server.seen == []


def test_raw_call_cannot_have_its_endpoint_replaced(serve, run):
    server = serve(lambda h, n: h.reply(200, OK))
    run(server, "call", "life-path", {"endpoint": "full-profile", "birthDate": "1990-05-15"}, config={"compact": True})
    assert json.loads(server.seen[0][3]) == {"endpoint": "life-path", "birthDate": "1990-05-15", "compact": True}
