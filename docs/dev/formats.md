# Formats

Display rules for dates, times and numbers. Single source of truth.

---

## Time

### DEV-FMT-01 — MUST: Store and transmit UTC in ISO 8601

Timestamps are stored and transmitted as UTC ISO 8601 with a `Z` suffix: `2026-10-19T08:30:00Z`.

### DEV-FMT-02 — MUST: Convert to Asia/Hong_Kong only at the UI edge

Convert to `Asia/Hong_Kong` (UTC+8, no DST) only when rendering. Never store local time.

### DEV-FMT-03 — MUST: Format through the designated helpers

Never format a date inline.

| Context | Helpers | Location |
|---|---|---|
| Frontend | `formatDate`, `formatDateTime`, `formatTime` | `frontend/src/utils/format.ts` |
| Backend (reports) | `format_date_hkt`, `format_datetime_hkt` | `backend/app/core/formats.py` (create when first needed) |

| Type | Format | Example |
|---|---|---|
| Date | `YYYY-MM-DD` | `2026-10-19` |
| Date-time | `YYYY-MM-DD HH:mm` | `2026-10-19 14:30` |
| Time | `HH:mm` (24-hour) | `14:30` |
| Relative | `N min/hr/day ago` | `3 hr ago` |

## Numbers

### DEV-FMT-04 — MUST: The API returns raw numbers; only the UI formats them

### DEV-FMT-05 — MUST: Locale `en-HK`

| Type | Decimals | Example |
|---|---|---|
| Integer | 0 | `1,234` |
| Quantity | 0–2, trailing zeros stripped | `3.5` |
| Percent | 1 | `84.2%` |
| Ratio | 2 | `0.85` |

### DEV-FMT-06 — MUST: Display null or empty as `-`

Never `null`, `undefined`, `N/A` or an empty string.

### DEV-FMT-07 — MUST: Round half-up

`0.5` rounds to `1`. No banker's rounding.

## Music values

### DEV-FMT-08 — MUST: Durations use one notation

A duration is counted in quarter notes internally (`1` is a quarter, `0.5` an eighth, `0.25` a
sixteenth — the unit the specification uses) and is rendered as a note name, never as a decimal in
the UI.

| Value | Shown as |
|---|---|
| `4` | 𝅝 (whole) |
| `2` | 𝅗𝅥 (half) |
| `1` | ♩ (quarter) |
| `0.5` | ♪ (eighth) |
| `0.25` | 𝅘𝅥𝅯 (sixteenth) |

### DEV-FMT-09 — MUST: A tempo is an integer BPM

`♩=72`, never `72.0`. A tempo change is a pair of `bpm` and the note value it refers to.

### DEV-FMT-10 — MUST: Semitone offsets are signed integers

`+2` / `-3`, and `0` is written as `0` — never `+0`. The unit is the semitone.

*No currency rules — this project handles no money.*
