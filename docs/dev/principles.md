# Principles

Core engineering principles. Every other rule file derives from these.

---

## Rules

### DEV-GEN-01 — MUST: Keep it simple (KISS)

Write the simplest code that solves the problem.

| Good | Bad |
|---|---|
| `if not notes: return []` | `return notes if len(notes) > 0 else []` wrapped in a try/except |

### DEV-GEN-02 — MUST: Reuse before writing

Search for existing functions, components, types and helpers **before** writing new ones — by
name and by synonym, in `core/`, `utils/`, `types/`, `services/`, `adapters/` and `components/`.
Extend an existing helper rather than adding a near-duplicate.

### DEV-GEN-03 — MUST NOT: Abstract before the third use

Duplicate once; extract on the third use. Three similar lines beat a premature helper.

### DEV-GEN-05 — MUST: One responsibility per unit

One responsibility per function, file and module. Size limits are in
[file-size-and-modularity.md](file-size-and-modularity.md).

### DEV-GEN-06 — MUST: Prefer boring, explicit code

A reader should understand the code without knowing the trick.

| Good | Bad |
|---|---|
| `pitches = [n.pitch for n in notes]` | `pitches = list(map(attrgetter("pitch"), notes))` |

### DEV-GEN-07 — MUST NOT: Leave dead code

No commented-out code, unreachable branches, unused imports or placeholder modules. Git keeps
the history.

### DEV-GEN-08 — MUST NOT: Add features beyond the task

A bug fix does not need surrounding cleanup. A one-shot operation does not need a helper. Do not
design for hypothetical requirements.
