"""Checks on committed files: tunnel template, ignore rules, CI workflow, README."""

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "deploy" / "cloudflared" / "config.example.yml"
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"
README = ROOT / "README.md"

SECRET_NAMES = [
    "deploy/cloudflared/11111111-2222-3333-4444-555555555555.json",
    "deploy/cloudflared/cert.pem",
    "deploy/cloudflared/credentials.json",
    "deploy/cloudflared/credentials-botcheck.json",
    "deploy/cloudflared/config.yml",
    ".cloudflared/11111111-2222-3333-4444-555555555555.json",
    ".cloudflared/cert.pem",
    ".cloudflared/credentials.json",
    ".cloudflared/config.yml",
]


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)


def test_template_points_at_loopback_and_ends_with_404_catch_all():
    text = TEMPLATE.read_text()
    assert "service: http://127.0.0.1:8000" in text
    services = re.findall(r"^\s*-?\s*service:\s*(\S+)", text, flags=re.MULTILINE)
    assert services[-1] == "http_status:404"


def test_template_uses_placeholders_only():
    text = TEMPLATE.read_text()
    for line in text.splitlines():
        if line.strip().startswith("#"):
            continue
        for key in ("tunnel:", "hostname:"):
            if key in line:
                assert re.search(r"<[A-Z_]+>", line), f"not a placeholder: {line!r}"
    assert not re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", text)
    assert "@" not in text  # no account email


def test_credential_files_are_ignored_and_template_is_tracked(tmp_path):
    _git(tmp_path, "init", "-q")
    shutil.copy(ROOT / ".gitignore", tmp_path / ".gitignore")
    (tmp_path / "deploy" / "cloudflared").mkdir(parents=True)
    (tmp_path / ".cloudflared").mkdir()
    shutil.copy(TEMPLATE, tmp_path / "deploy" / "cloudflared" / "config.example.yml")
    for name in SECRET_NAMES:
        (tmp_path / name).write_text("secret")

    for name in SECRET_NAMES:
        assert _git(tmp_path, "check-ignore", "-q", name).returncode == 0, name
    assert (
        _git(tmp_path, "check-ignore", "-q", "deploy/cloudflared/config.example.yml").returncode
        == 1
    )

    status = _git(tmp_path, "status", "--porcelain", "-uall").stdout
    assert status.splitlines() == [
        "?? .gitignore",
        "?? deploy/cloudflared/config.example.yml",
    ]


def test_ci_least_privilege():
    text = WORKFLOW.read_text()
    assert re.search(r"^permissions:\s*\n\s+contents: read\s*$", text, flags=re.MULTILINE)
    assert "pull_request_target" not in text
    assert re.search(r"^on:\s*\n\s+pull_request:", text, flags=re.MULTILINE)


def test_ci_actions_are_pinned_to_commit_sha():
    uses = re.findall(r"uses:\s*(\S+)", WORKFLOW.read_text())
    assert uses
    for ref in uses:
        assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", ref), ref


def test_ci_checkout_does_not_persist_credentials():
    assert "persist-credentials: false" in WORKFLOW.read_text()


def test_ci_runs_python_312_lint_and_tests():
    text = WORKFLOW.read_text()
    assert 'python-version: "3.12"' in text
    assert "ruff check" in text
    assert "pytest" in text


def test_readme_documents_run_and_tunnel():
    text = README.read_text()
    assert "curl -i localhost:8000/healthz" in text
    assert "--no-proxy-headers" in text
    assert "## Expose via Cloudflare Tunnel" in text
    for command in (
        "cloudflared tunnel login",
        "cloudflared tunnel create",
        "cloudflared tunnel route dns",
        "cloudflared tunnel run",
    ):
        assert command in text


def test_readme_tunnel_safety_notes():
    text = README.read_text().split("## Expose via Cloudflare Tunnel", 1)[1]
    assert "only while you are testing" in text
    assert "Stop `cloudflared`" in text
    assert "Do not use `--reload`" in text
    assert "cert.pem" in text
    assert "Never commit or share" in text
