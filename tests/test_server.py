import socket
import threading
import time

import uvicorn

from botcheck.main import app
from botcheck.server import DEFAULT_HOST, DEFAULT_PORT, build_config, get_bind

# These tests start a real uvicorn server on the loopback interface only.
# No outbound network access is used.


def test_bind_defaults_to_loopback_8000():
    assert get_bind({}) == ("127.0.0.1", 8000)
    assert (DEFAULT_HOST, DEFAULT_PORT) == ("127.0.0.1", 8000)
    assert DEFAULT_HOST != "0.0.0.0"  # noqa: S104


def test_bind_port_override():
    assert get_bind({"PORT": "9000"}) == ("127.0.0.1", 9000)


def test_bind_host_override():
    assert get_bind({"HOST": "192.168.1.5", "PORT": "9000"}) == ("192.168.1.5", 9000)


def test_bind_empty_values_use_defaults():
    assert get_bind({"HOST": "", "PORT": ""}) == ("127.0.0.1", 8000)


def test_launch_config_is_safe():
    config = build_config({})
    assert config.host == "127.0.0.1"
    assert config.port == 8000
    assert config.proxy_headers is False
    assert config.access_log is False


def _run_server(config: uvicorn.Config):
    """Start the server on a free port; return (server, thread, port)."""
    config.port = 0
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    assert server.started, "server did not start"
    port = server.servers[0].sockets[0].getsockname()[1]
    return server, thread, port


def _raw_get(port: int, path: str, headers: dict[str, str] | None = None) -> tuple[bytes, int]:
    lines = [f"GET {path} HTTP/1.1", f"Host: 127.0.0.1:{port}", "Connection: close"]
    lines += [f"{k}: {v}" for k, v in (headers or {}).items()]
    request = ("\r\n".join(lines) + "\r\n\r\n").encode()
    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
        client_port = sock.getsockname()[1]
        sock.sendall(request)
        chunks = []
        while chunk := sock.recv(4096):
            chunks.append(chunk)
    return b"".join(chunks), client_port


def _serve_and_request(config: uvicorn.Config, path: str, headers=None) -> int:
    """Run one request against a real server; return the client's source port."""
    server, thread, port = _run_server(config)
    try:
        response, client_port = _raw_get(port, path, headers)
        assert b"200 OK" in response
    finally:
        server.should_exit = True
        thread.join(timeout=5)
    return client_port


def test_no_query_string_or_client_ip_in_logs(capsys):
    client_port = _serve_and_request(build_config({}), "/healthz?x=secret")
    captured = capsys.readouterr()
    output = captured.out + captured.err
    assert "Uvicorn running on" in output  # logging is on, so the check below means something
    assert "x=secret" not in output
    assert "HTTP/1.1" not in output  # no access-log line at all
    assert f"127.0.0.1:{client_port}" not in output  # no client address


def test_control_access_log_would_leak_query_string(capsys):
    # Negative control: proves the test above can detect a leak.
    config = uvicorn.Config(app, host="127.0.0.1", port=0, access_log=True)
    client_port = _serve_and_request(config, "/healthz?x=secret")
    captured = capsys.readouterr()
    output = captured.out + captured.err
    assert "x=secret" in output
    assert f"127.0.0.1:{client_port}" in output


class _RecordClient:
    """ASGI wrapper that records the client address the server hands to the app."""

    def __init__(self, inner):
        self.inner = inner
        self.clients: list[str] = []

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            self.clients.append(scope["client"][0])
        await self.inner(scope, receive, send)


FORWARDED = {"X-Forwarded-For": "203.0.113.9", "CF-Connecting-IP": "203.0.113.9"}


def test_forwarded_headers_are_ignored():
    recorder = _RecordClient(app)
    _serve_and_request(build_config({}, app=recorder), "/healthz", FORWARDED)
    assert recorder.clients == ["127.0.0.1"]


def test_control_proxy_headers_would_be_trusted():
    # Negative control: uvicorn trusts X-Forwarded-For from 127.0.0.1 unless disabled.
    recorder = _RecordClient(app)
    config = uvicorn.Config(recorder, host="127.0.0.1", port=0, proxy_headers=True)
    _serve_and_request(config, "/healthz", FORWARDED)
    assert recorder.clients == ["203.0.113.9"]
