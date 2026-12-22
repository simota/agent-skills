# Business Calendar — Holidays, Banking Days, Fiscal Years, Business Hours

Reference for business-calendar logic. Read when implementing holiday-aware scheduling, banking-day arithmetic, or business-hour gating.

---

## Japan Public Holidays (祝日)

### Source of truth

- **内閣府 (Cabinet Office)**: https://www.cao.go.jp/chosei/shukujitsu/
- CSV download: `syukujitsu.csv` (encoding: Shift_JIS historically; UTF-8 also available).
- Announced typically 1-2 years in advance; special holidays (e.g., imperial events) can be announced with shorter notice.
- **Hot-reload is mandatory** — do NOT compile-time bake holiday data into binaries; mid-year announcements (e.g., 2019 Emperor enthronement, 2020 Olympics shifts) have broken hardcoded calendars.

### Moving holidays

春分の日 and 秋分の日 are announced by 国立天文台 the previous February. Never compute them from ephemeris in production; use the official announcement. Happy Monday holidays (成人の日, 海の日, 敬老の日, スポーツの日) also move every year.

### 振替休日 (Substitute Holiday) Rule

**Rule (since 2007 revision):** If a 祝日 falls on a Sunday, the **next non-holiday weekday** becomes a holiday.

Examples:
- Sunday, May 3, 2026 (Constitution Day) → Monday, May 4 is already a holiday (Greenery Day) → Tuesday, May 5 is already a holiday (Children's Day) → **Wednesday, May 6 is 振替休日**.
- If Sunday falls between holidays, walk forward until a non-holiday weekday is found.

Pre-2007 rule was simpler (only the Monday), so historical calendars differ.

### 国民の休日 (Sandwich Holiday) Rule

**Rule:** A non-祝日 weekday that is **sandwiched by two 祝日s on both sides** becomes a holiday.

Classic example: May 4 (before it was made Greenery Day) was sandwiched between May 3 (Constitution Day) and May 5 (Children's Day) → 国民の休日.

Post-2007, the May 4 gap was closed by making Greenery Day May 4. Sandwich holidays now occur in rare configurations (e.g., September "Silver Week" years when 敬老の日 + 秋分の日 align).

## Banking Days (銀行営業日)

### Definition

Days banks process transactions. Excludes:
- **土日 (Saturday, Sunday)** — since 1989, all major banks close Saturdays.
- **祝日** — all public holidays.
- **12/31, 1/2, 1/3** — 年末年始 (banking calendar closure), regulated by **銀行法施行令 第5条** (Banking Act Enforcement Order Art. 5).

Note: **1/1 is 元日 (祝日)**, already excluded. 1/2 and 1/3 are NOT 祝日 but are bank holidays.

### Business-day arithmetic

Common operations:
- `isBankingDay(date)`: not weekend, not 祝日, not year-end banking holiday.
- `nextBankingDay(date)`: walk forward, skipping non-banking days.
- `addBankingDays(date, N)`: walk forward N banking days (for settlement date calculation).
- `previousBankingDay(date)`: walk backward.
- `bankingDaysBetween(from, to)`: inclusive/exclusive rules must be documented.

## Fiscal Year (会計年度)

### Japan corporate

- **Default**: Apr 1 – Mar 31 (most public companies, government, education).
- **Also common**: Jan 1 – Dec 31 (matches calendar year, used by foreign subsidiaries, some tech firms).
- Choice is documented in articles of incorporation; hardcoding assumes Apr-Mar.

### Month-end close

Cutoffs vary (月末締め, 20日締め, 15日締め月末払い), so take the rule as input. "Last banking day of the month" walks back from the last calendar day, skipping non-banking days.

---

## Business-Hours Gate

1. At scheduled fire time, check the gate with an IANA timezone parameter.
2. If outside: enqueue to a "deferred" queue with a target time = next business-hour start.
3. At target time, re-check (DST, holiday additions) before executing.

Multi-region products resolve the calendar per region from user location or tenant config. Lunar calendars (春節, Ramadan, Eid) and mainland China's makeup workdays need an official or maintained source, never a computed date.

---

## Hot-Reload of Calendar Data

Calendar data MUST be dynamic, not baked:

1. Store holidays in a DB table or external KV (`calendar:jp:2026` → JSON).
2. Fetch from 内閣府 CSV (or similar source per region) on a **monthly** Weave `schedule`-designed cron.
3. Cache in-process with TTL (1h-24h).
4. On fetch failure: keep serving stale cache; alert if cache age > 7 days.
5. Unit test: synthetic holiday injection to verify gate logic.

---

## Checklist: business-calendar implementation

- [ ] Holidays loaded from DYNAMIC source (CSV, API, DB), not hardcoded.
- [ ] 振替休日 and 国民の休日 rules implemented (JP only).
- [ ] Banking days exclude 12/31, 1/2, 1/3 in addition to 祝日 and weekends.
- [ ] Fiscal year boundary documented (Apr-Mar vs Jan-Dec).
- [ ] Business-hours gate accepts an IANA TZ parameter.
- [ ] Deferred-queue pattern implemented for business-hour-only tasks.
- [ ] Monthly calendar refresh scheduled (Weave cron spec).
- [ ] Stale-cache alert wired up.
- [ ] Tests cover Happy Monday dates (vary by year).
- [ ] Tests cover equinox edge cases (20 vs 21, 22 vs 23).
- [ ] Multi-region product: per-region calendar resolution (user location / tenant config).
