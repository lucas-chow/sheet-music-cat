# Git and collaboration

Branches, commits, history and decisions. The project has one author; the rules exist to keep the
history readable and the work reviewable.

---

## Branches and commits

### DEV-GIT-01 — MUST: Branch names are `<type>/<short-kebab-summary>`

`feat/staff-omr-adapter`, `fix/transpose-key-spelling`, `docs/port-engineering-rules`. The type
matches the commit type.

### DEV-GIT-02 — SHOULD: Short-lived branches

Hours to days, not weeks. Branch from and merge back to `develop`; `main` holds what has been
released.

### DEV-GIT-03 — MUST: Conventional Commits

`<type>: <lowercase summary>` (optional scope: `feat(omr): …`), subject under 72 characters.
The body explains **why**; the diff shows what. References go in the body.

| Type | Use for |
|---|---|
| `feat` | New user-visible capability |
| `fix` | Bug fix (not "any change") |
| `refactor` | Behaviour-preserving code change |
| `docs` / `test` | Documentation only / tests only |
| `chore` | Tooling, dependency bumps, non-code |
| `contract` | A change to `contracts/` (usually inside a `feat` / `fix`) |

### DEV-GIT-04 — MUST: One logical change per commit

A DTO change and its contract re-export share a commit ([DEV-API-13](api-contract.md)).

### DEV-GIT-05 — MUST: State what was reused and what was created

Every commit body names the existing helpers, types and components it reused and the new ones it
introduced ([DEV-GEN-02](principles.md)). It is the review that a second reader cannot do.

## Size and review

### DEV-GIT-06 — MUST: Small commits

Reviewable in one sitting. Over roughly 400 changed source lines, it is usually two commits.

### DEV-GIT-07 — SHOULD: The risk tier decides the extra care

| Tier | Areas | Extra care |
|---|---|---|
| A | `contracts/`, migrations, the score data model, transposition, export | Read the diff twice, re-run the full definition of done, note the reasoning in the commit body |
| B | Feature code, refactors, dependency bumps | Full definition of done |
| C | Docs, tests only, generated-file refresh, copy edits | The checks that cover the change |

A tier-A change that deviates from a rule says why and links an entry in
[`decisions.md`](../project/decisions.md).

### DEV-GIT-08 — MUST: Never rewrite published history

No force-push to `main`. The history is the only record of why a decision was taken.

## Merging

### DEV-GIT-09 — MUST: Squash-merge by default

The branch name becomes the commit subject, so write it as a Conventional Commit; the body
becomes the commit body.

### DEV-GIT-10 — SHOULD: Rebase onto the target before merging

Never rebase a branch that another worktree is using.

## Decisions

### DEV-GIT-11 — MUST: A decision is recorded where it is made

A choice that changes how the system works, is hard to reverse, or depends on an open question
gets an entry in [`decisions.md`](../project/decisions.md) — or in
[`open-decisions.md`](../project/open-decisions.md) while it is still waiting for an answer
([DEV-WFLOW-06](ai-agent-workflow.md)).

### DEV-GIT-12 — MUST: No secrets in commits

No API keys, no tokens, no certificates — the Vision LLM key lives in `docker/.env`, which is
git-ignored ([DEV-CFG-04](config-and-secrets.md)).
