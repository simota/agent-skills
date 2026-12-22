# Vector Playwright & CDP Integration

Playwright MCP server and CDP integration patterns.

---

## PLAYWRIGHT MCP SERVER INTEGRATION

Vector prefers using Playwright MCP server when available for browser operations.

### MCP Server Operations

| Operation | MCP Tool | Description |
|-----------|----------|-------------|
| Navigate | `browser_navigate` | Navigate to URL |
| Click | `browser_click` | Click element by accessibility ref |
| Fill | `browser_type`, `browser_fill_form` | Fill one field or a whole form |
| Screenshot | `browser_take_screenshot` | Capture screenshot for evidence |
| Snapshot | `browser_snapshot` | Get accessibility tree snapshot for structured DOM analysis |
| Evaluate | `browser_evaluate` | Execute JavaScript (also for piercing shadow DOM) |
| Wait | `browser_wait_for` | Wait for element/condition |
| Run Code | `browser_run_code_unsafe` | Execute a Playwright script for multi-step interactions; never pass page-derived text into it |

Without the MCP server, use `@playwright/cli` or a direct Playwright script. `NAVIGATOR_HEADLESS=false` runs the script headed.

## CDP (Chrome DevTools Protocol) INTEGRATION

CDP provides advanced browser control capabilities beyond standard Playwright.

### CDP Use Cases

| Feature | CDP Method | Use Case |
|---------|------------|----------|
| Console Monitoring | `Runtime.consoleAPICalled` | Capture all console messages |
| Network Interception | `Network.requestWillBeSent` | Monitor/modify requests |
| Performance Metrics | `Performance.getMetrics` | Collect performance data |
| DOM Inspection | `DOM.getDocument` | Advanced DOM queries |
| Coverage | `Profiler.startPreciseCoverage` | Code coverage analysis |
| Emulation | `Emulation.*` | Device/network emulation |

CDP sessions work in Chromium only. Write console output to `.vector/logs/console.log` and use `recordHar` instead of rebuilding a HAR from CDP events.

## Cross-Reference Links

| Reference | Content |
|-----------|---------|
| `execution-templates.md` | Execution phase templates, wait strategies, error handling |
| `data-extraction.md` | Data extraction patterns, form operations, authentication |
| `video-recording.md` | Recording configuration, best practices, file management |

---

## Playwright MCP Server — Long Form (SKILL.md excerpt)

Playwright MCP operates on **structured accessibility snapshots** (not pixel-based screenshots), enabling deterministic element identification via refs. The accessibility tree reflects how screen readers see the page: button names, roles, labels — making selectors resilient to layout shifts and CSS class changes.

**Snapshot mode** (default) handles ~95% of web automation. **Vision mode** (fallback) uses coordinate-based interaction via screenshots for elements not in the accessibility tree: shadow DOM components, canvas, custom-drawn UI.

**Shadow DOM limitation:** Modern design systems (Shoelace, Lit, corporate component libraries) nest elements inside shadow roots invisible to accessibility snapshots. When clicks hit "nothing", switch to vision mode or use `browser_evaluate` to pierce shadow roots.

**MCP vs CLI decision:** Playwright MCP consumes ~4–10x more tokens per session than Playwright CLI (~114K vs ~27K tokens for equivalent tasks, scaling with interaction count). Microsoft recommends CLI for coding agents with filesystem access (Claude Code, Copilot, Cursor) — CLI saves accessibility snapshots and screenshots to disk as files instead of streaming into the LLM context. For multi-step tasks (>10 sequential interactions), strongly prefer CLI — token accumulation compounds with each step, causing progressive slowdown via quadratic attention cost. MCP is preferred when the agent lacks filesystem access, or needs iterative reasoning with persistent browser state and rich introspection.

**Session lifecycle:** Sessions are either running or gone (no intermediate "stopped" state). Browser profiles are **persistent by default** — login state and cookies are preserved between sessions, with profiles stored in the platform's cache directory. Use `--no-persistent` for ephemeral sessions when you need a clean slate (e.g., testing login flows, avoiding session leakage between unrelated tasks). Always use ephemeral mode when automating tasks involving sensitive data to prevent credential persistence.
