# docs

| Directory | Holds |
|---|---|
| [`dev/`](dev/) | Generic engineering rules — the rules every change obeys |
| [`project/`](project/) | Domain knowledge: glossary, music rules, decisions, overrides |
| [`specs/`](specs/) | Dated design specifications — one file per decision that needed drawing out |

At the repository root:

| File | Holds |
|---|---|
| [`PROJECT.md`](../PROJECT.md) | The specification and the phase plan — the source of the product |
| [`AGENTS.md`](../AGENTS.md) | The entry point for anyone changing the repository |
| [`docs/numbered-dsl.md`](numbered-dsl.md) | The numbered notation text format |
| [`docs/omr-evaluation.md`](omr-evaluation.md) | The OMR engine comparison and its measurements |
| [`docs/dependencies.md`](dependencies.md) | Every pinned dependency, its licence and its maintenance status |

The rules are read through the entry point: `AGENTS.md` names the file for the task at hand, and
only that file is loaded.
