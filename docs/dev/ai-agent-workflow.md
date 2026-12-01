# AI agent workflow

The loop for every task, human or agent, and the single definition of done.

---

## The loop

| ID | Step | Rule |
|---|---|---|
| DEV-WFLOW-01 | **Read** | `AGENTS.md`, then only the `docs/dev/` and `docs/project/` files the task touches. |
| — | **Search** | Reuse before writing ([DEV-GEN-02](principles.md)). |
| DEV-WFLOW-06 | **Stop on open decisions** | If the task depends on an item in [`open-decisions.md`](../project/open-decisions.md), ask — do not settle it in code. |
| DEV-WFLOW-04 | **Change** | One small, focused change ([DEV-GIT-04](git-and-collaboration.md)). Fix stale docs you meet on the way ([DEV-DOC-02](doc-maintenance.md)). |
| — | **Verify** | Run the definition of done below. Never claim a check passed without running it. |
| DEV-WFLOW-03 | **Report** | The commit states what was reused, what was created, and why. |

## Definition of done

```bash
make check             # ruff lint + format check + compile (backend, in the container)
make test              # pytest (backend, in the container)
make frontend-check    # oxlint + tsc -b (frontend, in the container)
```

- [ ] All three commands above pass
- [ ] New behaviour has a test, seen failing once ([DEV-TEST-02](testing.md))
- [ ] No dead code ([DEV-GEN-07](principles.md))
- [ ] Contract re-exported if a DTO changed ([DEV-API-13](api-contract.md))
- [ ] A new migration applied to an empty database ([DEV-STOR-07](storage-and-persistence.md))
- [ ] Docs and `docs/CHANGELOG.md` updated if a rule or domain fact changed ([DEV-DOC-06](doc-maintenance.md))
- [ ] Commit message follows [DEV-GIT-03](git-and-collaboration.md)

## Containers

Every command in the definition of done runs inside the container stack — a host Python
install drifts from the image and has caused silent failures. `make check`, `make test` and
`make frontend-check` are the only supported entry points; the raw `uv` / `pnpm` commands they
wrap are for debugging inside a running container ([DEV-TOOL-01](tooling-and-ci.md)).
