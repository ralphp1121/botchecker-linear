"""FastAPI application for BotCheck."""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

# The interactive docs and the OpenAPI schema are not served (spec: API docs not exposed).
app = FastAPI(
    title="BotCheck",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

ROOT_PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>BotCheck</title>
</head>
<body>
  <h1>BotCheck</h1>
  <p>BotCheck will scan one public URL and report how ready it is for bot traffic.</p>
  <p>The scanner is not built yet.</p>
</body>
</html>
"""


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def root() -> str:
    return ROOT_PAGE
