# SARIF Integration

Purpose: Use this file when Probe findings must be exported to SARIF, uploaded to GitHub Security, or enforced through machine-readable gates.

## Severity Mapping

| Source severity | SARIF level |
| --- | --- |
| `High` | `error` |
| `Medium` | `warning` |
| `Low` | `note` |
| `Informational` | `note` |

## Conversion Rules

- Emit SARIF **2.1.0**; GitHub code scanning accepts no other version.
- One rule per ZAP plugin with the ID `ZAP-{pluginid}`; one result per alert instance.
- Take the level from the first word of `riskdesc` through the mapping above; an unknown value becomes `note`.
- DAST results have a URL, not a source file. Put the URL in `artifactLocation.uri` with `startLine: 1`.
- Write the ZAP version that ran into `tool.driver.version`.

## GitHub Security Upload

- Use `github/codeql-action/upload-sarif@v4` with `category: probe-security-scan`, and grant the job `security-events: write` only.
- Give each scanner its own `category`; a shared one overwrites the other scanner's results.

## ZAP Rule Gate Example

```tsv
# Rule ID	Action	Description
10010	IGNORE	Cookie No HttpOnly Flag (known false positive)
10020	WARN	X-Frame-Options Header Not Set
10021	FAIL	X-Content-Type-Options Header Missing
40012	FAIL	Cross Site Scripting (Reflected)
40014	FAIL	Cross Site Scripting (Persistent)
40018	FAIL	SQL Injection
90019	FAIL	Server Side Include
```

## Usage Rules

- Export only validated or clearly labeled findings.
- Keep `ZAP-{pluginid}` stable for repeatability.
- Use SARIF for integration, not as a substitute for the human-readable report.
- Store known false-positive suppressions in version-controlled rules, not in ad hoc ignore lists.
