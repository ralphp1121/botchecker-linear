# Tasks

## 1. Setup and URL validation

- [ ] 1.1 Move `httpx` from the `dev` extra to `dependencies` in `pyproject.toml` and add `src/botcheck/fetcher.py` with the `FetchResult` dataclass, the `FetchError` kinds and fixed messages, and the `USER_AGENT` constant; verify `pip install -e ".[dev]"` succeeds and `ruff check .` passes.
- [ ] 1.2 Implement URL validation (scheme, host present, no userinfo, port 80/443, length ≤ 2048) and add `tests/test_fetcher_url.py` covering `file://`, `ftp://`, userinfo, port 6379, empty host and an over-long URL, each asserting no DNS lookup is made (fake resolver records calls); verify `pytest` passes with no network.

## 2. Address guard and pinned connection

- [ ] 2.1 Implement the address check (`ipaddress`, `is_global`, unwrap IPv4-mapped IPv6, reject if any answer fails) and add table-driven tests for `127.0.0.1`, `::1`, `10.0.0.5`, `172.16.0.1`, `192.168.1.1`, `169.254.169.254`, `100.64.0.1`, `0.0.0.0`, `224.0.0.1`, `fc00::1`, `fe80::1`, `::ffff:127.0.0.1` and one public address; verify `pytest` passes.
- [ ] 2.2 Add resolver-based tests: `localhost`, a hostname resolving to `10.1.2.3`, a mixed public + `127.0.0.1` answer, and the odd spellings `2130706433`, `0x7f.1`, `0177.0.0.1`, `[::ffff:127.0.0.1]`; verify each is rejected with `blocked_address`, no connection is attempted, and the error text does not contain the resolved IP. Note in the test file which spellings the platform resolver rewrites, and verify `pytest` passes.
- [ ] 2.3 Implement the single-hop request pinned to the checked IP (`Host` header = hostname, `sni_hostname` extension for HTTPS) and add tests with `httpx.MockTransport` that a second DNS answer of `127.0.0.1` is never connected to; also add one local TLS test (self-signed server on a loopback test fixture, guard patched for that test only) that a certificate for the wrong name is rejected. If the TLS test fails, switch to the custom network backend from design decision 5. Consult secops. Verify `pytest` passes.

## 3. Redirects, limits and headers

- [ ] 3.1 Implement manual redirect following (max 5, relative `Location` via `urljoin`, guard on every hop) and add tests: redirect to `http://10.0.0.1/admin` (no request sent to it), redirect to `http://169.254.169.254/latest/meta-data/`, redirect to `file:///etc/passwd`, a 6-hop chain stopping with `too_many_redirects`, and a valid one-hop public redirect reporting `final_url` and `redirects == 1`; verify `pytest` passes.
- [ ] 3.2 Implement the 10 s total deadline (`asyncio.timeout`, plus httpx timeouts) and add a test with a slow mock transport asserting a `timeout` error and exactly one attempt (no retry), using a short patched deadline so the test stays fast; verify `pytest` passes.
- [ ] 3.3 Implement the streamed 2 MB cap after decompression and add tests: an oversized body returns exactly 2 MB with `truncated=True` and the stream is closed early, a small gzip body that expands past 2 MB is capped, and a body under the cap is not truncated; verify `pytest` passes.
- [ ] 3.4 Send the fixed headers on every hop and add tests that the User-Agent equals the spec string on the first request and on a redirect hop, that no caller can override it, and that no cookies are sent or kept between hops; verify `pytest` passes.
- [ ] 3.5 Add a test that `403`, `429` and `503` responses are returned unchanged with exactly one request made (no retry, no second attempt with different headers); verify `pytest` passes.

## 4. Errors, logging and docs

- [ ] 4.1 Map connection failures (DNS failure, refused, TLS error, bad response) to fixed `FetchError` kinds with chained-`from None` exceptions, and add tests asserting messages contain no IPs, library text or tracebacks, and each has a plain-English `message` and `next_step`; verify `pytest` passes.
- [ ] 4.2 Add a log-capture test that fetching `https://example.com/page?token=abc` (success and failure) logs no query string and no client IP; verify `pytest` passes. Consult secops.
- [ ] 4.3 Add a short "What the fetcher refuses" section to `README.md` (schemes, ports, internal addresses, limits, User-Agent); verify the statements match the spec and `ruff check .` and `pytest` pass.

## 5. Integration check

- [ ] 5.1 Run a local smoke script (not committed) that calls `fetch()` against one real public URL, `http://localhost:8000/healthz` and `http://169.254.169.254/`; verify the first returns a result, the other two raise `blocked_address`, and nothing connected to the latter two.
- [ ] 5.2 Run the full suite and linters (`ruff check .`, `pytest`) and confirm the GitHub Actions run on the PR is green.

## Workflow follow-up

- Secops threat model (gate 1) before Ralph approves the spec; secops review (gate 2) before the PR is ready.
- Branch: `ralph/bot-2-safe-fetcher-with-ssrf-guard` (Linear's branch name). PR description includes `Fixes BOT-2`; comment on BOT-2 in Linear when the PR opens.
- Do not merge or deploy without Ralph's explicit yes.
- After merge, archive the change and remind Ralph to comment "Spec archived: openspec/specs/safe-fetch".
