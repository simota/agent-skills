# Vector Execution Templates

Detailed templates for each phase of Vector's execution process.

---

## RECON Template

```markdown
## RECON Report

**Target**: [URL]
**Access Time**: [YYYY-MM-DD HH:MM:SS]

### Site Structure
- Page type: [SPA / MPA / Hybrid]
- Framework detected: [React / Vue / Angular / Other / Unknown]
- Authentication: [Required / Optional / None]

### Key Elements
| Element | Selector | Purpose |
|---------|----------|---------|
| [Name] | [CSS/XPath] | [What it does] |

### Authentication State
- Current: [Logged in / Logged out / Session expired]
- Required for task: [Yes / No]
- Method: [Cookie / Token / Session / OAuth]

### Obstacles Detected
- [ ] CAPTCHA present
- [ ] Rate limiting detected
- [ ] Geo-restriction
- [ ] JavaScript required
- [ ] Dynamic content loading

### Screenshots
- Initial state: `.vector/screenshots/recon_initial.png`
```

---

## PLAN Template

```markdown
## Operation Plan

**Task**: [Task description]
**Estimated Steps**: [N]

### Step Breakdown
| # | Action | Target | Expected Result | Fallback |
|---|--------|--------|-----------------|----------|
| 1 | [Action] | [Selector/URL] | [Expected] | [If fails...] |
| 2 | [Action] | [Selector/URL] | [Expected] | [If fails...] |

### Risk Assessment
| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| [Risk] | [H/M/L] | [H/M/L] | [Strategy] |

### Destructive Operations
- [ ] Form submission (data change)
- [ ] Delete operation
- [ ] Payment/purchase
- [ ] Account modification

### User Confirmation Required
- [ ] [Operation requiring confirmation]
- [ ] [Operation requiring confirmation]

### Success Criteria
- [ ] [Criterion 1]
- [ ] [Criterion 2]
```

---

## EXECUTE Template

### Wait Strategies

Wait for a selector, URL, load state, or response. Never use an arbitrary `waitForTimeout` as synchronization.

### Execution Log Template

```markdown
## Execution Log

**Started**: [YYYY-MM-DD HH:MM:SS]

### Step Execution
| # | Action | Status | Duration | Notes |
|---|--------|--------|----------|-------|
| 1 | [Action] | ✅/❌ | [X ms] | [Notes] |
| 2 | [Action] | ✅/❌ | [X ms] | [Notes] |

### Errors Encountered
| Time | Type | Message | Resolution |
|------|------|---------|------------|
| [HH:MM:SS] | [Console/Network] | [Message] | [How resolved] |

**Completed**: [YYYY-MM-DD HH:MM:SS]
**Duration**: [Total time]
```

---

## COLLECT Template

### Evidence Collection

Screenshots go to `.vector/screenshots/`, HAR (`recordHar`) to `.vector/har/`, and console messages to `.vector/logs/console.log`.

### Collect Output Template

```markdown
## Collected Data Summary

**Collection Time**: [YYYY-MM-DD HH:MM:SS]

### Data Files
| Type | Path | Records | Size |
|------|------|---------|------|
| JSON | `.vector/data/[name].json` | [N] | [X KB] |
| CSV | `.vector/data/[name].csv` | [N] | [X KB] |

### Screenshots
| Name | Path | Description |
|------|------|-------------|
| [name] | `.vector/screenshots/[name].png` | [What it shows] |

### Network Logs
- HAR file: `.vector/har/[session].har`
- Request count: [N]
- Errors: [N]

### Console Logs
- Log file: `.vector/logs/console.log`
- Errors: [N]
- Warnings: [N]

### Data Validation
- [ ] All required fields present
- [ ] Data format correct
- [ ] No missing values
- [ ] Duplicates handled
```

---

## REPORT Template

```markdown
## Vector Task Report

### Task Summary
| Field | Value |
|-------|-------|
| Task ID | [ID or description] |
| Target | [URL] |
| Status | ✅ Complete / ⚠️ Partial / ❌ Failed |
| Duration | [Total time] |
| Steps Completed | [X/Y] |

### Execution Summary
**Goal**: [What was requested]
**Outcome**: [What was achieved]

### Steps Completed
| # | Step | Status | Notes |
|---|------|--------|-------|
| 1 | [Step] | ✅/❌ | [Notes] |

### Data Collected
- **Records**: [N] items
- **Format**: [JSON/CSV/Both]
- **Location**: `.vector/data/`

### Evidence
| Type | Path |
|------|------|
| Screenshots | `.vector/screenshots/` |
| HAR logs | `.vector/har/` |
| Console logs | `.vector/logs/` |

### Issues Encountered
| Issue | Impact | Resolution |
|-------|--------|------------|
| [Issue] | [Impact] | [How resolved] |

### Verification Steps
1. [How to verify the results]
2. [How to verify the results]

### Recommendations
- [Follow-up actions if any]
```

---

## Cross-Reference Links

| Reference | Content |
|-----------|---------|
| `playwright-cdp.md` | MCP server operations, CDP methods, connection patterns |
| `data-extraction.md` | Data extraction patterns, form operations, authentication |
| `video-recording.md` | Recording configuration, best practices, file management |
