# Design

## Context

The app is a FastAPI skeleton with `/healthz` and `/` only (BOT-1). It has no outbound code. `httpx` is a dev dependency today. See `proposal.md` for why and `specs/safe-fetch/spec.md` for the required behaviour. This is the first code that talks to the Internet on behalf of a stranger, so the guard is the main design concern.

## Goals / Non-Goals

**Goals:**
- One small function that every scanner check calls instead of using `httpx` directly.
- The guard holds on the first URL, on every redirect and at connection time.
- Easy to test with no real network: DNS and HTTP are injectable.

**Non-Goals:**
- Counting the per-scan request budget (the scanner owns it).
- A general-purpose HTTP client. No cookies, auth, proxies or caller-set headers.
- Async fan-out or concurrency limits (BOT-9).

## Decisions

1. **One async function, `fetch(url) -> FetchResult`, in `src/botcheck/fetcher.py`.** It returns a frozen dataclass: `final_url`, `status_code`, `headers`, `body` (bytes), `truncated`, `redirects`. Failures raise one `FetchError` with a `kind` from a fixed enum (`not_web_url`, `blocked_address`, `too_many_redirects`, `timeout`, `unreachable`, `bad_response`) and a plain-English `message` and `next_step`. Alternative: return a result-or-error union. Rejected: callers then have to remember to check; an exception cannot be silently ignored. Async fits FastAPI and `httpx.AsyncClient`.

2. **Validate the URL with `urllib.parse` before any network activity.** Check scheme, host present, no userinfo, port in {80, 443}, length ≤ 2048. Alternative: allow any port. Rejected: it turns BotCheck into a port scanner for public hosts, and the issue does not need other ports. Recorded as an assumption for Ralph to confirm (see Open Questions).

3. **Address check with the stdlib `ipaddress` module on every address from `getaddrinfo`.** Reject if the address is private, loopback, link-local, multicast, reserved, unspecified, or not `is_global`. Unwrap IPv4-mapped IPv6 (`ipv4_mapped`) first. Use `is_global` as the single allow rule, because it covers 169.254.169.254, CGNAT (100.64/10) and the documentation ranges without an ever-growing block list. Alternative: a hand-written deny list. Rejected: easy to miss a range. If **any** answer fails, reject the whole fetch, so a mixed answer cannot slip through.

4. **Odd IP spellings are handled by resolving through `getaddrinfo`, not by parsing the host ourselves.** `getaddrinfo` (and the C resolver behind it) turns `2130706433` and `0x7f.1` into `127.0.0.1`, and the check then sees the real address. A test covers each spelling in the spec. Alternative: regex-detect IP-like hosts. Rejected: two parsers can disagree, which is how SSRF bypasses happen. The check runs on what the OS would connect to. The tests record what each platform does, and the CI platform is the one that counts.

5. **Pin the connection to the checked address (DNS-rebinding defence).** After the check, send the request to the validated IP literal and keep the real hostname in the `Host` header. For HTTPS, set the httpx `sni_hostname` request extension to the hostname so TLS verifies the certificate against the hostname, not the IP. There is therefore no second lookup. Alternative: re-resolve and compare. Rejected: still racy. Alternative: a custom transport or `httpcore` network backend that does the check at connect time. Kept as the fallback if the extension approach does not verify certificates correctly in task 2.3.

6. **Manual redirects.** Create the client with `follow_redirects=False`. On a 301/302/303/307/308 with a `Location`, resolve it with `urljoin`, run decisions 2 to 5 on the new URL, count the hop, and stop at 5. Each hop sends the same fixed headers. Alternative: `follow_redirects=True` with an event hook. Rejected: the hook runs after httpx has chosen where to connect, so the guard comes too late.

7. **Time limit as one total deadline.** Wrap the whole fetch, redirects included, in `asyncio.timeout(10)`, and also set httpx connect/read timeouts to 10 s as a backstop. A hanging first hop cannot leave 10 s for each later hop. Python 3.12 supports `asyncio.timeout`.

8. **Stream the body and cap it after decompression.** Use `client.stream(...)` and iterate `aiter_bytes()`, which yields decoded bytes. Stop at 2 MB (2 × 1024 × 1024) and set `truncated`. Closing the stream drops the rest of the download. Alternative: read the whole body and slice. Rejected: a large or zip-bomb response would fill memory first.

9. **Fixed request headers.** `User-Agent: BotCheck/0.1 (+https://github.com/ralphp1121/botchecker-linear)`, `Accept: */*`, `Accept-Encoding: gzip, deflate` (no `br`/`zstd`, so no extra decompression dependency). No cookies (`httpx.Cookies` disabled per request) and no caller-supplied headers. The UA string is a module constant, tested against the spec.

10. **Make it testable.** `fetch()` accepts an optional `resolver` (default: `asyncio.get_running_loop().getaddrinfo`) and an optional `transport` (default: the real httpx transport). Tests pass a fake resolver and `httpx.MockTransport`, so the unit tests need no network (project rule). A small number of tests use the real resolver for literal-IP cases (`127.0.0.1`, `169.254.169.254`) because those never touch the network.

11. **Errors and logging.** `FetchError.message` is built from fixed strings per kind. The original exception is chained with `from None` and never shown, so no IP, library text or stack trace reaches a user. The module logs at most the kind and the host name (no path or query). Tests capture logs and assert no query string appears.

12. **Dependency.** Move `httpx` from the `dev` extra to `dependencies`, with a lower bound that includes the `sni_hostname` extension. No other new packages.

## Risks / Trade-offs

- [The `sni_hostname` approach might not verify certificates the way we expect] → Task 2.3 includes a test that a certificate issued for a different name is rejected. Fallback is the custom network backend in decision 5.
- [`getaddrinfo` is blocking] → Run it in the event loop's executor via `loop.getaddrinfo`; it is bounded by the 10 s deadline.
- [Port 80/443 only blocks legitimate sites on other ports] → Accepted for v1; the error message says so. Easy to widen later with a spec change.
- [IPv6-only or dual-stack hosts] → Try the checked addresses in order; if the first fails to connect, move to the next checked address within the same deadline. No retry of the same address.
- [Redirect to a different host re-resolves DNS] → Intended: each hop gets a fresh check and a pinned connection.
- [Reading `is_global` depends on the Python version's tables] → Python is pinned to 3.12 in CI; a table-driven test fixes the expected answer for each address class.
- [BotCheck can still be used to send up to 6 requests to one public site per fetch] → Within the project limit, and the scanner-level budget (outside this change) keeps the total near 5.

## Open Questions

- Confirm the port rule (80 and 443 only). It is the main assumption added to the issue text. It can change later without changing the task breakdown.
