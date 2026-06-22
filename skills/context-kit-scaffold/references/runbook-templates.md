# Runbook Templates

> How to generate the kit's `docs/runbooks/` procedure files from the source
> project's runbooks. Read this during Phase 5. Each runbook encodes one or more
> strategies from `strategies-catalog.md` as a step-by-step; keep the procedure,
> strip the project-specifics.

The kit ships FIVE canonical runbooks plus the proposals walkthrough. Each gets a
templated procedure file AND an empty companion `*-lessons.md` stub -- so the new
project has the active-vs-durable split (procedure vs accumulated lessons) from
day one, and never has to retrofit it.

| Source runbook | Generic template at | Strategy | Purpose |
|---|---|---|---|
| `extension-workflow.md` | `docs/runbooks/extension-workflow.md` | #3, #15 | Add a new feature: plan -> review -> snapshot -> implement -> test -> smoke -> docs |
| `audit-hardening-pass.md` | `docs/runbooks/audit-hardening-pass.md` | #13, #15 | Process an audit punch list into landed, version-locked changes |
| `sub-agent-regression.md` | `docs/runbooks/sub-agent-regression.md` | #4a, #13 | Spawn a fresh-context sub-agent for E2E cross-tool regression; author a re-runnable runner |
| `registry-reconciliation.md` | `docs/runbooks/registry-reconciliation.md` | #2 | Reconcile a declared field (fields / filters / metadata / flags) against snapshot + live introspection |
| `proposals-walkthrough.md` | `docs/runbooks/proposals-walkthrough.md` | #12 | Capture + decide on proposals one-question-at-a-time |

> `registry-reconciliation.md` is the runbook the original (pre-update) kit
> lacked. It is the procedural home of strategy #2 and recurs whenever a project
> trusts declared config against a live backend -- port it for any API-to-tool or
> registry-driven project.

---

## What to keep vs strip in EVERY runbook

**KEEP (the portable spine):**
- The Phase/Step structure and numbered checklists.
- Generic conventions stated inline: soft-gate vs schema-gate placement;
  pure-helper extraction; the negative-path-probe + positive-probe pair;
  derive-count-guards-from-`.length`; the doc-sweep order (history -> status ->
  README -> changelog -> CLAUDE -> architecture -> lessons); the version-literal
  lockstep; one-question-per-operator-prompt.
- The "where to add new lessons" pointer (to the companion `*-lessons.md`, never
  the runbook itself -- the runbook is the procedure, the lessons file is durable
  history).
- The References cross-links (repoint to the generic file names).

**STRIP / ANONYMIZE:**
- Vendor/tool/resource names -> `<tool_name>` / `<resource>` / `<EXAMPLE>`.
- Specific file paths -> `<source_file>` / `tests/<test_file>` shapes.
- Specific deployment / entity identifiers (tenant / account / customer / client)
  -> `<test_environment>` / `<ENTITY_ID>`.
- Specific version numbers in examples -> `<version>`.
- The "Gotchas / Lessons Learned" *content* -> moved to the companion stub as
  "first lesson goes here"; the runbook keeps only the pointer to it.

---

## Per-runbook notes

### extension-workflow.md
The core add-a-feature loop. Keep the two convention tables verbatim (they are
pure engineering hygiene): the **soft-gate placement** table (always-destructive ->
required `confirm`; conditionally-destructive -> optional `confirm` + handler
check; remote-state-dependent -> gate in core after the lookup) and the **derived-
fields-on-existing-read-surfaces** table (envelope vs structured-rows vs opaque-
rows vs nested-enrichment, and which are breaking). Keep the
grep-for-direct-field-reads-BEFORE-coding rule and the apply-filters-before-the-
N+1-side-call ordering.

### audit-hardening-pass.md
Keep the pre-triage-grep-every-citation rule (a large fraction of audit findings
flag already-present content -- reject inline, record under "Considered and
deferred" so the next audit self-rejects). Keep per-finding version bumps; the
negative-path probe after a new gate; Step 4b (run sub-agent regression for >5
surface changes); Step 7b (save the synthesized structured review to
`docs/reviews/`).

### sub-agent-regression.md
Keep the five test categories (A surface contract / B positive-path / C
negative-path / D cross-tool consistency / E stdout-stderr discipline); the
runner-is-the-durable-artifact framing; run-locally-first-before-respawning; the
explicit off-limits-destructive-ops list (a sub-agent told only "be careful" will
try one); the derive-count-guard-from-`.length` structural fix; trust-but-verify
counts by grepping PASS/FAIL/SKIP; the file-write-scope-must-be-explicit rule.

### registry-reconciliation.md
Keep the whole strategy #2 procedure: derive the probe work-list from the registry
(so it's the durable drift check too); the "why a gate field is correctness-
critical" framing; **pick the oracle by defect class** (hard-error vs silent-
accept -- measure result-set change, don't trust acceptance); bidirectional
reconciliation (live finds stale, snapshot finds under-declared); verify additions
live before declaring; one registry-wide contract lock; trace whether the field
also drives an enum/description before assuming a fix is internal.

### proposals-walkthrough.md
Keep one-question-per-proposal; sequencing-notes-are-non-optional-for-approvals;
reflect approvals onto Planned-enhancements in the same session (retire via
strikethrough, broaden via prepended note -- never delete original text);
doc-only-still-gets-a-version-bump.

---

## Companion `*-lessons.md` stub shape

Each runbook gets a companion stub embedding the active-vs-durable split:

```markdown
# <Runbook Title> -- Accumulated Lessons

> Companion to [<runbook>.md](<runbook>.md). The runbook proper covers the
> **procedure**; this file holds the **lessons** distilled from real runs, so the
> runbook stays focused on the step-by-step.
>
> For current state see [../status.md](../status.md); for shipped-work notes see
> [../history.md](../history.md); for broadly-applicable inherited lessons see
> [../_reference/lessons-from-source-project.md](../_reference/lessons-from-source-project.md).

---

## Gotchas / Lessons Learned

<!-- First lesson goes here. Append a "### From the <X> batch" subsection per
     batch/version; keep each lesson a titled sentence or two with the WHY. -->
```

The `sub-agent-regression-lessons.md` and `audit-hardening-pass-lessons.md` stubs
may additionally seed the cross-references to `docs/reviews/` (strategy #13).
