# Generated File Templates

> The shapes of the non-runbook, non-lessons files the kit generates: the
> generic `CLAUDE.md`, the `standards.md` extraction guidance, and the empty
> companion stubs. Read this during Phases 3, 4, and 6.

---

## Generic CLAUDE.md template

Generate `docs/genericcontext/CLAUDE.md` to this shape. Keep placeholders intact
(do NOT pre-fill `<PROJECT_NAME>` etc. -- the operator runs find/replace after
copying). Start `Version` at `<INITIAL_VERSION>` (default `1.0`), NOT the source
project's current version.

```markdown
# CLAUDE.md

**Version:** <INITIAL_VERSION>
**Last Updated:** <YYYY-MM-DD>

---

## Role & Identity

Claude operates as <ROLE_DESCRIPTION>: <ROLE_KEYWORDS>. <APPROACH_STATEMENT>.

---

## Standing Standards and Practices

All standing conventions live in [docs/standards.md](docs/standards.md).
Load and follow that file for every task in this project. Anything in it is
in scope unless this file overrides it explicitly.

---

## Project Context

<!-- FILL IN: One-paragraph description. What is it? What does it do? Primary
     dependencies? Which APIs/services does it interact with? Example shape:

     This project is `<PROJECT_NAME>` -- a <ONE_LINE_DESCRIPTION>, exposing
     <PRIMARY_CAPABILITY> via <DELIVERY_SHAPE>. Primary runtime dependency is
     `<PRIMARY_DEPENDENCY>`; everything else uses the stack's standard library per
     project standards (for a Node.js project, `node:*` built-ins). Backing service
     / API: <API_VENDOR>. The spec is snapshotted at
     `docs/_reference/<spec>-<version>.*`; cite it as ground truth. -->

---

## Documentation Layout

This project organizes long-form documentation under `docs/`. Resolve references
in this order:
1. **`CLAUDE.md`** (this file) -- always the entry point.
2. **`README.md`** -- user-facing quick start.
3. **`docs/`** -- everything else.

### Directory tree

```
.
|-- CLAUDE.md                # entry point: role, standards reference, doc index
|-- README.md                # user-facing quick start
|-- .claude/                 # agent harness (optional, see strategy artifacts)
|   |-- settings.json        # unattended-testing permission allowlist
|   |-- agents/              # custom sandbox subagents (surface-tester, surface-judge)
|   `-- skills/              # project skills (e.g. <surface>-agent-smoke, snapshot-api-docs)
|-- _tools/                  # isolated dev tooling (own package.json; deps never ship)
`-- docs/
    |-- architecture.md      # system design: surface, flows, risks
    |-- architecture/
    |   `-- modules.md       # per-module breakdown
    |-- changelog.md         # CLAUDE.md revision history
    |-- history.md           # full implementation notes for shipped work
    |-- standards.md         # coding standards and conventions
    |-- status.md            # current state, open work queue, test state
    |-- project-team.md      # operating model: architect owns the mapping; sub-agent roles; model policy
    |-- runbooks/            # procedural how-tos paired with companion lessons files
    |   |-- extension-workflow.md            (+ -lessons.md)
    |   |-- audit-hardening-pass.md          (+ -lessons.md)
    |   |-- sub-agent-regression.md          (+ -lessons.md)
    |   |-- registry-reconciliation.md       (+ -lessons.md)
    |   `-- proposals-walkthrough.md
    |-- plans/               # forward-looking design docs (one file per planned phase)
    |-- reviews/             # synthesized structured-summary reviews (audits, regressions)
    `-- _reference/          # READ-ONLY archived material + the spec snapshot + inherited lessons
```

### Read-only convention: leading underscore
Any directory whose name begins with `_` is read-only to agents: read freely,
never edit/rename/move/delete without explicit operator authorization. For
imported material, historical snapshots, and clear name-based signaling.

### Active vs durable history convention
Entry-point docs (CLAUDE.md, status.md, README.md) load every session, so size =
per-session cost. Keep only ACTIVE reference there; push accumulated history into
dedicated files.

| New content shape | Lands in |
|---|---|
| CLAUDE.md revision row | `docs/changelog.md` (top) + bump CLAUDE.md `Version` |
| Implementation note for a shipped change | `docs/history.md` (append `### Completed: ...`) + summary row at top of `status.md` |
| Lesson from a feature batch | `docs/runbooks/extension-workflow-lessons.md` |
| Lesson from an audit pass | `docs/runbooks/audit-hardening-pass-lessons.md` |
| Lesson from a regression run | `docs/runbooks/sub-agent-regression-lessons.md` |
| Lesson from a declaration/registry reconciliation | `docs/runbooks/registry-reconciliation-lessons.md` |
| Structured audit / regression review | `docs/reviews/YYYY-MM-DD-<type>-v<surface>.md` |

If any entry-point doc grows past ~400 lines from accumulated history, invoke
`/context-kit-split` to re-extract.

### Dating + ordering + concurrency conventions
Emit these rules into the generated CLAUDE.md so the new project starts disciplined
and passes the global `context-kit-check` skill from day one:

- **Dates** record when the work/conversation STARTED, not the wall-clock moment a
  row is written, formatted `YYYY-MM-DD`. CLAUDE.md and status.md carry a
  `Last Updated:` line. Never write a future date.
- **Ordering:** `docs/changelog.md` and the status.md recent-changes table are
  newest-first; `docs/history.md` is chronological. Insert each row in its correct
  date position, not blindly at the top.
- **Concurrency (multi-session / multi-agent):** before editing a shared index file
  (CLAUDE.md, changelog.md, history.md, status.md): re-read from disk; make a
  minimal targeted insert (never a blind full-file rewrite); derive the new
  `Version` from the on-disk value + 1; when several sessions/agents share the kit,
  use one writer-of-record and let the others hand off via their session notes.

### Verifier convention
This kit is audited by the **global** `context-kit-check` skill (run it at
session start and before each `context-kit-capture`). These shared skills are
referenced, not copied into the project. If a skill is missing, install it from
Settings > Capabilities.

---

## Resources

- See @docs/architecture.md for system design; per-module deep dive in @docs/architecture/modules.md.
- See @docs/status.md for current state, open work, and test environment state.
- See @docs/history.md for full implementation notes for shipped work.
- See @docs/standards.md for the project's coding standards (stack-appropriate).
- See @docs/changelog.md for the CLAUDE.md revision history.
- See @docs/project-team.md for the operating model (architect owns the API-to-tool mapping; sub-agent roles; model policy). Read before spawning sub-agents.
- See @docs/runbooks/extension-workflow.md for the add-a-feature procedure; lessons in @docs/runbooks/extension-workflow-lessons.md.
- See @docs/runbooks/audit-hardening-pass.md for processing an audit punch list; lessons in @docs/runbooks/audit-hardening-pass-lessons.md.
- See @docs/runbooks/sub-agent-regression.md for end-to-end cross-tool regression; lessons in @docs/runbooks/sub-agent-regression-lessons.md.
- See @docs/runbooks/registry-reconciliation.md for reconciling a declared field against snapshot + live introspection; lessons in @docs/runbooks/registry-reconciliation-lessons.md.
- See @docs/runbooks/proposals-walkthrough.md for capturing and deciding on proposals.
- See @docs/_reference/lessons-from-source-project.md for broadly-applicable lessons inherited from prior project generations.
- See @docs/_reference/ for read-only archived material and the spec snapshot.

---

## Project Task Files

<!-- FILL IN: as the project ships work, point at the task/runbook files relevant
     to operating it. Example shape:

### Project status and operations
- **[docs/status.md](docs/status.md)** -- Self-contained status, operating
  instructions, gotchas, and open work list for `<PROJECT_NAME>`. -->

---

## Project Overrides

*(Anything here overrides the corresponding rule in [docs/standards.md](docs/standards.md)
for this project only. Empty at baseline. Common first entries: a rate-limit
backoff policy that overrides the standard fixed backoff under shared-credential
concurrency; a pre-approved permission allowlist for unattended testing.)*

---

## Changelog

The full revision table lives at [docs/changelog.md](docs/changelog.md). Bump the
`Version` header here and add a row at the top of that table on every CLAUDE.md
content change.

---

*Maintained by <OPERATOR_NAME>. ASCII-only content for universal compatibility.*
```

---

## standards.md extraction guidance (Phase 4)

> **Stack profile first.** The KEEP list below is written for a **Node.js** source
> project (the canonical example). If the Phase 1 stack profile is Python,
> PowerShell, or ops/administration, keep the *equivalent* discipline for that stack
> rather than these Node.js specifics -- see the per-stack notes in SKILL.md Phase 4.
> The cross-cutting items (Standard Retry Pattern + override note, the layered
> Testing & Validation order, pure-helper extraction, the Rejected-Approaches table)
> are stack-independent: keep them whatever the stack, translating only syntax.

For a Node.js source project, the `docs/standards.md` is mostly generic Node.js
patterns already. Copy it; STRIP business-domain examples (anonymize to `(example)`
phrasing) and vendor SDK names (unless the new project shares the SDK). KEEP:
- `.mjs` / ES Modules / `"use strict"` / `node:*` prefix discipline.
- `writeLog` / `writeJsonLog` accumulator; stdout discipline for protocol-on-
  stdout surfaces (route to stderr+file; runtime guard; "no guard lines" as a
  contract invariant).
- The `httpsRequest` wrapper; async/await over callbacks; deferred conditional
  imports; single config block at handler top; in-flight mutex for parallel
  lazy-init.
- The **Standard Retry Pattern** (3 attempts, 1s/2s/3s, retry 5xx/429/network
  only, honor `Retry-After`) -- but add a forward note that under shared-
  credential concurrency a project will likely OVERRIDE this with exponential
  backoff + full jitter + a separate 429 budget (strategy #7), recorded in
  CLAUDE.md "Project Overrides". Don't pre-bake the override into standards; note
  that it's the expected first override.
- The **Testing & Validation** layers (unit on pure helpers -> contract ->
  classified live smokes) -- the spine of strategy #3.
- Pure-helper extraction (non-negotiable for testable code); function-org shape;
  the Rejected-Approaches table (generic engineering hygiene).
- AWS Lambda section and any Email/MIME section: mark "(if applicable)" so the
  operator strips them if the new project isn't that shape.

Keep illustrative function names but tag them `(example)`.

---

## Empty companion stubs (Phase 6)

**`docs/changelog.md`:**
```markdown
# CLAUDE.md Changelog

History of changes to [CLAUDE.md](../CLAUDE.md). Bump CLAUDE.md's `Version` and
add a row in date order (newest first) on every CLAUDE.md content change. Date =
when the change was made (the session/conversation start), `YYYY-MM-DD`, never a
future date. Concurrency: re-read this file before editing, insert the single new
row, and derive the new Version from the on-disk top row + 1.

| Version | Date | Changes |
|---|---|---|
<!-- first row goes here, e.g.:
| 1.0 | YYYY-MM-DD | Initial CLAUDE.md baseline from the generic starter kit. | -->

---

*Maintained by <OPERATOR_NAME>. ASCII-only content for universal compatibility.*
```

**`docs/history.md`:**
```markdown
# <PROJECT_NAME> Implementation History

Full implementation notes for shipped work. Durable per-bump record; the
[status.md](status.md) "Recently completed work" table indexes these newest-first.
New entries appended at the end (chronological). Date each entry to when the work
was done (the session/conversation start), `YYYY-MM-DD` -- not the wall-clock time
the note is written.

## Summary table (newest first)

| Version | Date | Summary |
|---|---|---|
<!-- first summary row goes here when the first change ships -->

---

## Completed work

<!-- first ### Completed: YYYY-MM-DD -- <description> subsection appended here -->
```

**`docs/reviews/README.md`, `docs/plans/README.md`, `docs/_reference/README.md`:**
one paragraph each -- what the directory is for. The `_reference/README.md`
explains the leading-underscore read-only convention AND that the spec snapshot
(strategy #1) lives here version-named.

**`docs/status.md`, `docs/architecture.md`, `docs/architecture/modules.md`,
`docs/project-team.md`:** template scaffolds with placeholder Project Context /
Surface / module-list sections and a "FILL IN" comment. For `project-team.md`,
emit the strategy-#12 operating model (architect owns the mapping; sub-agent
roles; model policy as mid/top/cheap tiers; spawning discipline; one voice) --
this is generic and worth shipping fully, not just stubbed.
