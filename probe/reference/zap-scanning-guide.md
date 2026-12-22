# ZAP Scanning Guide

Purpose: Use this file when you need OWASP ZAP defaults for baseline web scanning, API scanning, authentication testing, or ZAP daemon/API usage.

## Choose The Right Track

| Track | Use when | Default rule |
| --- | --- | --- |
| Baseline scan | General web app or first-pass DAST | Spider + passive + targeted active scan |
| API scan | OpenAPI/REST scope exists | Import schema and focus on API rules |
| Auth test | Session, login, logout, fixation, or privilege context matters | Use authenticated context and session checks |

## Core Safety Rules

- Prefer staging or pre-production.
- Production testing is passive-only unless explicitly approved.
- Never use destructive payloads as the first step.
- Keep proof safe and reversible.

## Running ZAP

- ZAP 2.17+ needs Java 17 or later. The third-party `zap-cli` wrapper is unmaintained; use the packaged scans or the Automation Framework.
- PR baseline: `zap-baseline.py -t <url>` from the official `zaproxy/zap-stable` image (spider plus passive scan).
- API: `zap-api-scan.py -t <schema-url> -f openapi`.
- Repeatable or authenticated scans: `zap.sh -cmd -autorun plan.yaml`. Use `spiderClient` for JavaScript-heavy front ends.
- When ZAP runs as a daemon, set an API key and bind it to localhost.

## Baseline Scan Defaults

| Setting | Default |
| --- | --- |
| Spider `maxDuration` | `5` minutes |
| Spider `maxDepth` | `5` |
| Passive scan wait | `10` minutes |
| Active rule max duration | `5` minutes |
| Total scan duration | `30` minutes |

Use this baseline when you need broad coverage without long-lived destructive testing.

## API Scan Defaults

| Item | Default |
| --- | --- |
| Schema import | OpenAPI first |
| Priority rules | XSS, SQLi, command injection, auth/authz, SSRF |
| Strength | High for injection families, Medium for noisy rules |
| Scope | Authenticated API surface only |

## Authentication Test Checklist

ZAP supports TOTP fields, multi-screen login flows, and Client Script Authentication via Zest scripts — use these for complex auth scenarios rather than falling back to unauthenticated scans.

Probe these scenarios whenever auth matters:

- Session fixation
- Session timeout
- Logout effectiveness
- Concurrent session handling
- Reuse of expired or rotated tokens
- Privilege switching after role change

## Output Expectations

For each ZAP run, capture:

- Target and environment
- Authentication context used
- Scan type and duration
- Rules emphasized or disabled
- Confirmed findings vs noisy signals
- Exported artifacts such as HTML, JSON, or SARIF-convertible results
- ZAP version and the active Automation Framework job set (`spiderClient`, `activeScan`, `passiveScan-wait`), for reproducibility
