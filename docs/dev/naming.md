# Naming

Consistent naming makes the codebase searchable. Commit and branch names are in
[git-and-collaboration.md](git-and-collaboration.md).

---

## Python

| Element | Convention | Example |
|---|---|---|
| File / module | `snake_case.py` | `omr_staff.py` |
| Class, type alias | `PascalCase` | `NumberedNote`, `MeasureId` |
| Function, variable | `snake_case` | `assemble_measures`, `note_bbox` |
| Constant | `UPPER_SNAKE` | `NUMBERED_OCTAVE_BASELINE` |
| Boolean | `is_` / `has_` / `can_` prefix | `is_rest`, `has_dot`, `can_transpose` |
| Enum | `PascalCase`, members `UPPER_SNAKE` | `JobStatus.COMPLETED` |
| Private symbol | leading `_` | `_octave_from_dot` |
| DB table / column | `snake_case`, singular | `score`, `measure_index` |
| DB code value | `^[A-Z0-9_]+$` | `PITCHED` |
| Env var | `SMC_UPPER_SNAKE` | `SMC_DATABASE_PATH` |
| Test file / function | `test_<module>.py` / `test_<thing>_<expected>` | `test_octave_dot_above_is_higher` |
| Job | same as its entrypoint module | `recognise_score` |

Type hints use native 3.12 syntax — `dict[str, str]`, `X | None`, `type[X]`. Never import `Dict`,
`List`, `Optional`, `Union`, `Type` from `typing` (ruff `UP` enforces this).

### DTO suffixes (backend)

| DTO kind | Suffix | Example |
|---|---|---|
| Create / partial update / replace body | `XxxCreate` / `XxxPatch` / `XxxPut` | `ScoreCreate`, `ScorePatch` |
| Delete body (when needed) | `XxxDelete` | `AnnotationDelete` |
| Non-CRUD operation input | `XxxRequest` | `TransposeRequest` |
| Response item | `XxxOut` | `ScoreOut` |
| Operation envelope (non-REST result) | `XxxResponse` | `ExportResponse` |

## TypeScript / React

| Element | Convention | Example |
|---|---|---|
| Component (and its file) | `PascalCase` / `.tsx` | `ScoreToolbar.tsx` |
| Hook (and its file) | `use` + `camelCase` / `.ts` | `useScore.ts` |
| Other file, function, variable | `camelCase` | `apiClient.ts`, `fetchScores` |
| Constant | `UPPER_SNAKE` | `API_BASE_URL` |
| Boolean | `is` / `has` / `can` prefix | `isLoading` |
| Event handler | `handle` prefix | `handleTranspose` |
| Type / interface | `PascalCase` | `ScoreSummary` |
| Fixed set of values | string-literal union — **no `enum`** (`erasableSyntaxOnly`) | `type JobStatus = 'QUEUED' \| 'RUNNING' \| 'DONE'` |

A prop that forwards unchanged to a MUI prop of the same name keeps MUI's name (`open`, `disabled`,
`error`, `fullWidth`); every other boolean takes the prefix (`isLoading`, `hasFixedHeight`).

## Standard verbs

The same verb for the same kind of action, in both languages.

| Verb | When | Verb | When |
|---|---|---|---|
| `get` | One record by key | `parse` | Raw input → structure |
| `list` | Collection, may paginate | `validate` | Check, no side effects |
| `fetch` | Remote call (frontend) | `resolve` | Look up / disambiguate |
| `create` / `update` | Insert / modify | `convert` | One format → another |
| `delete` | Delete | `recognise` | Image → score data |
| `transpose` | Change the key | `assemble` | Parts → one structure |

### DEV-NAME-01 — MUST NOT: Use vague names

Never name a variable, function or module `data`, `info`, `util`, `temp`, `manager`,
`handler`, `helper`, `misc` or `stuff` — name the thing, not its role (`pending_notes`,
`numbered_converter.py`, `ScoreStore`). The designated `utils/` folders are the only exception.

### DEV-NAME-02 — MUST: Name list-of-reference fields by what they hold

`note_ids`, `measure_ids`, `bbox_list` — never the bare plural (`notes`, `members`), which does
not say whether it holds ids, objects or names.

### DEV-NAME-03 — MUST: One name per music term

A term has one name in the code, the API and the docs: the glossary in
[`domain-glossary.md`](../project/domain-glossary.md) is the authority. `degree` is never also
`scale_degree`; `measure` is never also `bar`.

Prose uses the English name; identifiers and file names use its slug, as the glossary records —
*numbered musical notation* becomes `numbered` in `omr_numbered/` and `NumberedNote`. A third
form of the same term is a new name, and needs a glossary entry.

### DEV-NAME-04 — MUST: Staff notation and numbered notation never share a bare noun

Prefix the notation when a name could belong to both: `staff_measure_count` and
`numbered_measure_count`, `staff_bbox` and `numbered_bbox`. A module that handles one notation
lives in the matching package (`omr_staff/`, `omr_numbered/`) and needs no prefix.

### DEV-NAME-05 — MUST: Job names match their entrypoint module

`jobs/recognise_score.py` runs the job `recognise_score`.
