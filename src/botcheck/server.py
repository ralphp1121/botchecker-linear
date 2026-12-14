"""Server launch settings, kept in one place so the defaults cannot drift.

Safe defaults: loopback only, forwarded headers not trusted, no access log
(the access log records client IPs and query strings).
"""

import os
from collections.abc import Mapping

import uvicorn

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000


def get_bind(environ: Mapping[str, str] | None = None) -> tuple[str, int]:
    """Return (host, port) from HOST and PORT, defaulting to 127.0.0.1:8000."""
    env = os.environ if environ is None else environ
    host = env.get("HOST") or DEFAULT_HOST
    port = int(env.get("PORT") or DEFAULT_PORT)
    return host, port


def build_config(environ: Mapping[str, str] | None = None, app: object = None) -> uvicorn.Config:
    """Build the uvicorn config used by `python -m botcheck`."""
    if app is None:
        from botcheck.main import app as botcheck_app

        app = botcheck_app
    host, port = get_bind(environ)
    return uvicorn.Config(app, host=host, port=port, proxy_headers=False, access_log=False)


def run() -> None:
    uvicorn.Server(build_config()).run()
