# Video Recording Reference

Recording patterns for browser task evidence and documentation.

---

## Playwright Video Recording

Use context-level `recordVideo` with `dir: '.vector/videos/'` and `size: 1280x720`. The file is complete only after the page and context close; rename it afterwards. For chapters or partial captures use `page.screencast` (Playwright 1.59+) instead of raw CDP `Page.startScreencast`.

---

## Best Practices

| Practice | Description |
|----------|-------------|
| **Start recording before navigation** | Capture complete flow including initial load |
| **Use 720p resolution** | Balance between clarity and file size |
| **Close page/context to finalize** | Video file is incomplete until closed |
| **Rename files meaningfully** | `task_checkout_20250127.webm` not `random-uuid.webm` |
| **Record only when necessary** | Videos consume storage; be selective |
| **Include in task report** | Reference video path in final report |
| **Clean up old videos** | Implement retention policy (e.g., 7 days) |

---

## Video File Management

```
.vector/videos/
├── task_[name]_[timestamp].webm      # Completed task videos
├── error_[name]_[timestamp].webm     # Error reproduction videos
└── evidence_[name]_[timestamp].webm  # Evidence videos
```

---

## Integration with Task Report

```markdown
## Task Report: Checkout Flow Verification

### Evidence
- **Screenshots**: `.vector/screenshots/checkout_*.png`
- **Video**: `.vector/videos/task_checkout_20250127_143022.webm`
- **HAR**: `.vector/har/checkout_20250127.har`

### Video Timestamps
- 0:00 - Page load
- 0:15 - Form filling
- 0:45 - Submit and confirmation
```

---

## Cross-Reference Links

| Reference | Content |
|-----------|---------|
| `execution-templates.md` | Execution phase templates, wait strategies, error handling |
| `playwright-cdp.md` | MCP server operations, CDP methods, connection patterns |
