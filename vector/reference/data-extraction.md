# Vector Data Extraction Rules

Local rules for extraction, validation, forms, and authentication. Locator and `evaluate` syntax is model-known.

## Extraction

- Paginated collection: extract, screenshot to `.vector/screenshots/page_<n>.png`, then advance only while the next control is visible and enabled.
- Validate before saving. Missing required fields are errors; irregular formats and duplicate keys are warnings. Report `valid`, `errors`, `warnings`, and `recordCount`.

## Forms

- Analyze the form first: name, type, required, placeholder, and options for every field.
- Before submit, capture `.vector/screenshots/form_pre_submit.png`; after, capture `form_post_submit.png`. Report HTTP status, final URL, and both paths.
- Log which fields were submitted. Mask passwords, payment data, and personal data in the log.

## Authentication

- Credentials come only from `NAVIGATOR_USER_EMAIL` and `NAVIGATOR_USER_PASSWORD`. If either is missing, stop and escalate; never prompt for or hardcode a value.
- Reuse `storageState` across runs and treat the file as a secret.
- Confirm login with a success URL or a user-menu element, not with the absence of an error. A failed login escalates to the user; do not retry with other credentials.

## Error Classification

| Error Type | Cause | Action |
|------------|-------|--------|
| ElementNotFound | Selector changed/invalid | Update selector, retry |
| Timeout | Page slow, element hidden | Increase timeout, check visibility |
| NavigationFailed | Invalid URL, blocked | Verify URL, check access |
| NetworkError | Connection issue | Retry with backoff |
| AuthenticationFailed | Credentials invalid | Escalate to user |
| RateLimited | Too many requests | Wait and retry |
| CAPTCHABlocked | CAPTCHA present | Escalate to user |

Retry transient errors up to 3 times with exponential backoff from 1000ms. Append each error with URL, step, selector, and screenshot path to `.vector/logs/errors.json`.
