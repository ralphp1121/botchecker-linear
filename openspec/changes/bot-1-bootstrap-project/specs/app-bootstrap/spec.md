# Spec Delta

## Purpose

Defines the minimum runnable BotCheck app: a health endpoint, safe local-only defaults, configurable host and port, documented ways to run it locally and through a Cloudflare Tunnel, and CI that checks every pull request.

## ADDED Requirements

### Requirement: Health endpoint
The app SHALL expose `GET /healthz` that returns HTTP 200 with the JSON body `{"status":"ok"}`.

#### Scenario: Healthy app
- **WHEN** a client sends `GET /healthz`
- **THEN** the response status is 200
- **AND** the JSON body is `{"status":"ok"}`

### Requirement: Root page
The app SHALL respond to `GET /` with a minimal page that identifies the app as BotCheck.

#### Scenario: Visiting the root
- **WHEN** a client sends `GET /`
- **THEN** the response status is 200
- **AND** the body names BotCheck

### Requirement: Local-only binding by default
The app SHALL bind to `127.0.0.1` unless the operator sets a different host. It MUST NOT default to `0.0.0.0`.

#### Scenario: No host configured
- **GIVEN** the `HOST` environment variable is unset
- **WHEN** the app is started with its documented run command
- **THEN** it listens on `127.0.0.1` only

### Requirement: Host and port from environment
The app SHALL read its listen host and port from the `HOST` and `PORT` environment variables, defaulting to `127.0.0.1` and `8000`.

#### Scenario: Port override
- **GIVEN** `PORT=9000` is set
- **WHEN** the app is started with its documented run command
- **THEN** it listens on port 9000

### Requirement: Tunnel config hygiene
The repository SHALL contain only a template for Cloudflare Tunnel configuration. Tunnel credentials and the real tunnel config MUST NOT be committed.

#### Scenario: Template only
- **WHEN** the repository is inspected
- **THEN** `deploy/cloudflared/config.example.yml` exists and points ingress at `http://127.0.0.1:8000`
- **AND** `.gitignore` excludes tunnel credential files and any real `config.yml` under `deploy/`

### Requirement: Run documentation
The README SHALL document how to run the app locally and how to expose it through a Cloudflare Tunnel.

#### Scenario: Following the README
- **WHEN** a reader follows the README local-run steps
- **THEN** `curl -i localhost:8000/healthz` returns 200
- **AND** the README has an "Expose via Cloudflare Tunnel" section covering login, tunnel creation, DNS routing and running the tunnel

### Requirement: CI on pull requests
The repository SHALL run lint and tests in CI on every pull request, using Python 3.12.

#### Scenario: Pull request opened
- **WHEN** a pull request is opened or updated
- **THEN** CI installs dependencies, runs `ruff check` and `pytest`
- **AND** the check fails if either command fails

### Requirement: Tests need no network
Automated tests SHALL run without any outbound network access.

#### Scenario: Offline test run
- **WHEN** `pytest` runs with no network available
- **THEN** all tests pass
