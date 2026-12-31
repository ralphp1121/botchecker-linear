# Spec Delta

## Purpose

Lets BotCheck fetch one user-supplied public URL without being tricked into reaching internal networks, and without being slow, large or impolite. Every scanner check relies on it for outbound requests.

## ADDED Requirements

### Requirement: Only http and https URLs on standard ports
The fetcher SHALL accept only absolute `http` and `https` URLs that name a host, use port 80 or 443 (explicit or implied), and carry no userinfo. It SHALL reject any other URL before any network activity.

#### Scenario: Non-web scheme
- **WHEN** the URL is `file:///etc/passwd` or `ftp://example.com/`
- **THEN** the fetch is rejected as "not a web address"
- **AND** no DNS lookup or connection is made

#### Scenario: Userinfo in the URL
- **WHEN** the URL is `http://user:pass@example.com/`
- **THEN** the fetch is rejected
- **AND** no DNS lookup or connection is made

#### Scenario: Non-standard port
- **WHEN** the URL is `http://example.com:6379/`
- **THEN** the fetch is rejected as using a port BotCheck does not scan

#### Scenario: Missing host or over-long URL
- **WHEN** the URL has no host, or is longer than 2048 characters
- **THEN** the fetch is rejected

### Requirement: Block internal and reserved addresses
The fetcher SHALL resolve the hostname and reject the fetch if ANY resolved address is private, loopback, link-local, cloud metadata, unspecified, multicast or otherwise reserved, for both IPv4 and IPv6. IPv4-mapped IPv6 addresses SHALL be judged by their IPv4 value.

#### Scenario: Localhost
- **WHEN** the URL host is `localhost`, `127.0.0.1` or `[::1]`
- **THEN** the fetch is rejected as an internal address
- **AND** no connection is made

#### Scenario: Private network address
- **WHEN** the URL host is `10.0.0.5`, `172.16.0.1` or `192.168.1.1`
- **THEN** the fetch is rejected as an internal address

#### Scenario: Cloud metadata address
- **WHEN** the URL host is `169.254.169.254`
- **THEN** the fetch is rejected as an internal address

#### Scenario: Hostname that resolves to a private address
- **WHEN** a public-looking hostname resolves to `10.1.2.3`
- **THEN** the fetch is rejected as an internal address

#### Scenario: Mixed public and private answers
- **WHEN** a hostname resolves to both a public address and `127.0.0.1`
- **THEN** the fetch is rejected

#### Scenario: Odd IP spellings
- **WHEN** the URL host is `2130706433`, `0x7f.1`, `0177.0.0.1` or `[::ffff:127.0.0.1]`
- **THEN** the fetch is rejected as an internal address

### Requirement: Connect only to the address that was checked
The fetcher SHALL open the connection to an address that passed the check, not to a second lookup of the hostname. A hostname that gives a different answer on a later lookup SHALL NOT change where the connection goes.

#### Scenario: DNS answer changes after the check
- **GIVEN** a hostname first resolves to a public address and would resolve to `127.0.0.1` on a second lookup
- **WHEN** the fetcher fetches it
- **THEN** the connection goes to the public address that passed the check
- **AND** the request is never sent to `127.0.0.1`

### Requirement: Guard every redirect
The fetcher SHALL follow redirects itself, up to 5. Before each hop it SHALL apply every URL and address rule to the redirect target, including relative targets resolved against the current URL.

#### Scenario: Redirect to a private address
- **GIVEN** a public URL that answers `302` with `Location: http://10.0.0.1/admin`
- **WHEN** the fetcher follows it
- **THEN** the fetch is rejected as an internal address
- **AND** no request is sent to `10.0.0.1`

#### Scenario: Redirect to the metadata address
- **GIVEN** a public URL that answers `301` with `Location: http://169.254.169.254/latest/meta-data/`
- **WHEN** the fetcher follows it
- **THEN** the fetch is rejected as an internal address

#### Scenario: Redirect to a non-web scheme
- **GIVEN** a public URL that answers `302` with `Location: file:///etc/passwd`
- **WHEN** the fetcher follows it
- **THEN** the fetch is rejected as "not a web address"

#### Scenario: Too many redirects
- **GIVEN** a chain of redirects that is longer than 5
- **WHEN** the fetcher follows it
- **THEN** the fetch stops after the 5th redirect with a "too many redirects" error

#### Scenario: Valid redirect chain
- **GIVEN** a public URL that redirects once to another public URL
- **WHEN** the fetcher follows it
- **THEN** it returns the final response
- **AND** the result reports the final URL and the number of redirects followed

### Requirement: Time limit
The fetcher SHALL finish or give up within 10 seconds in total for one fetch, redirects included. It SHALL NOT retry.

#### Scenario: Slow server
- **GIVEN** a server that does not finish responding within 10 seconds
- **WHEN** the fetcher fetches it
- **THEN** it returns a "timed out" error
- **AND** it makes no second attempt

### Requirement: Body size cap
The fetcher SHALL read at most 2 MB of response body, measured after decompression. If the body is larger it SHALL stop reading, return the first 2 MB and mark the result as truncated. A truncated body is not an error.

#### Scenario: Oversized body
- **GIVEN** a response with a body larger than 2 MB
- **WHEN** the fetcher fetches it
- **THEN** the result holds exactly the first 2 MB
- **AND** the result is marked truncated
- **AND** the rest of the body is not downloaded

#### Scenario: Compressed body that expands past the cap
- **GIVEN** a small compressed response that expands to more than 2 MB
- **WHEN** the fetcher fetches it
- **THEN** the result is capped at 2 MB and marked truncated

### Requirement: Honest User-Agent
The fetcher SHALL send `User-Agent: BotCheck/0.1 (+https://github.com/ralphp1121/botchecker-linear)` on every request, including every redirect hop. Callers SHALL NOT be able to change it.

#### Scenario: User-Agent on each hop
- **WHEN** the fetcher follows a redirect
- **THEN** both requests carry the BotCheck User-Agent

### Requirement: Responses are returned, never worked around
The fetcher SHALL return any HTTP response it receives, including 403, 429 and 503, with its status and headers. It SHALL NOT retry, change its identity or try to get past a block, challenge or rate limit.

#### Scenario: Blocked by the target site
- **GIVEN** a site that answers `403` with a challenge page
- **WHEN** the fetcher fetches it
- **THEN** it returns the `403` response as it is
- **AND** it sends no further request to that site

### Requirement: Safe, plain-English errors
Every failure SHALL be reported as one of a fixed set of error kinds, each with a one-sentence plain-English message and a one-sentence next step. Messages SHALL NOT include resolved IP addresses, stack traces or library error text. Logs SHALL NOT contain query strings or client IPs.

#### Scenario: Internal address error text
- **WHEN** a fetch is rejected because the host resolves to `10.1.2.3`
- **THEN** the message says the address is not a public website and suggests using a public URL
- **AND** the message does not contain `10.1.2.3`

#### Scenario: Connection failure
- **WHEN** the host cannot be resolved or the connection is refused
- **THEN** the error kind is a fixed "could not reach the site" value
- **AND** the message does not contain library or system error text

#### Scenario: Logging a fetch
- **WHEN** a fetch of `https://example.com/page?token=abc` completes or fails
- **THEN** nothing logged contains `token=abc`
