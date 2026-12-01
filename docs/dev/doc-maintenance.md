# Doc maintenance

How `docs/dev/` and `docs/project/` stay correct and small.

---

## Changing docs

### DEV-DOC-01 — MUST: Docs change in the same commit as the code

Any developer or agent may change docs. A code change that invalidates a rule fixes the rule in
the same commit.

### DEV-DOC-02 — MUST: Fix a doc you find broken

| Problem | Fix |
|---|---|
| Duplicated | Keep one, link from the other (DEV-DOC-04) |
| Obsolete or contradicting the code | The code wins — fix the doc, or fix the code if the doc is right |
| Over 200 lines (`docs/dev/`) | Split by topic |
| Misplaced | Domain rule → `docs/project/`; generic rule → `docs/dev/` |

### DEV-DOC-03 — MUST: No loss of value

Before deleting or merging, move any unique, still-valid content to its home and fix every link
to the moved text.

### DEV-DOC-04 — MUST: Single source of truth

Each rule lives in exactly one file. Elsewhere, link to it by ID. `PROJECT.md` holds the
specification and the phase plan; a rule that belongs to the specification lives there, not in a
second copy in `docs/`.

## Rule IDs and changelog

### DEV-DOC-05 — MUST: Stable IDs

A rule ID is never reused or renumbered. A removed or merged rule's ID is retired in
`docs/CHANGELOG.md` with where its content went; update any override that cited it.

### DEV-DOC-06 — MUST: Log rule and doc-file changes

Every created, changed, merged, split or retired rule or doc file gets a row in
`docs/CHANGELOG.md`: `| Date | File | Action | Reason |`, newest first.

### DEV-DOC-07 — SHOULD: Quarterly health check

Dead links, duplicated rules, files over the size limit, overrides citing retired IDs, rules that
contradict the code.

## Style

### DEV-DOC-08 — MUST: Markdown conventions

- Headings in sentence case: `## Daily workflow`, not `## Daily Workflow`.
- Every code fence has a language tag (`bash`, `python`, `ts`; `text` for trees, never for shell).
- A table, not bullets, when three or more items vary on the same columns.
- One H1 per file; H2 sections are the navigation anchors.
- Write rules as instructions, with the reason when it isn't obvious. No history or narrative —
  that belongs in `docs/CHANGELOG.md` or `docs/project/decisions.md`.
