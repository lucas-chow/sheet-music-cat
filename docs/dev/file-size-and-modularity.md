# File size and modularity

Small, linked files protect the AI context window and human review capacity.

---

## Limits

| ID | Level | Element | Max |
|---|---|---|---|
| DEV-MOD-01 | SHOULD NOT | Any code file (Python, TS, TSX) | 800 lines |
| DEV-MOD-02 | MUST NOT | Any function | 40 lines |
| DEV-MOD-03 | MUST NOT | React component (JSX + logic) | 150 lines |
| DEV-MOD-04 | SHOULD NOT | Any doc file in `docs/dev/` | 200 lines |

## How to split

Extract functions into sibling modules, sub-components into their own files, and types into
a `types.py` / `types.ts`. A 350-line `omr_numbered/assemble.py` becomes:

```text
omr_numbered/
  assemble.py            # public interface, orchestration (~100 lines)
  assemble_geometry.py   # octave dots, duration underlines (~120 lines)
  assemble_measures.py   # barlines, measure boundaries (~130 lines)
```

### DEV-MOD-08 — SHOULD: One-line purpose header

Every module opens with a one-line docstring or comment saying what it is for:

```python
"""Assemble recognised numbered-notation symbols into measures."""
```

## Imports

### DEV-MOD-05 — MUST: Absolute imports in Python; relative imports in the frontend

```python
from app.core.config import settings        # good
from ..core.config import settings          # bad
```

```typescript
import { scores } from '../../services/api' // good
import { scores } from '@/services/api'     // bad — no path aliases
```

Path aliases must agree across Vite, `tsc` and the prod bundle; relative paths have run clean. Do
not add one to `vite.config.ts` or `tsconfig.json` without changing this rule first.

### DEV-MOD-06 — MUST: Barrel files only at package level

`__init__.py` may re-export a package's public interface. No barrel files inside feature folders —
they hide the real import path.

### DEV-MOD-07 — MUST NOT: A module mixes notations

A module works with staff notation, numbered notation or MusicXML — not two of them. The conversion between
them lives in `backend/app/convert/`. A function that reads a numbered-notation digit and writes a MusicXML
`<pitch>` belongs in two modules.

Import direction is [DEV-STRUCT-01](folder-structure.md).
