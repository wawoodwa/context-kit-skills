# Lesson Extraction

> How to mine the source project's accumulated wisdom into a portable
> `lessons-from-source-project.md`. Read this during Phase 7 of the workflow.
> Pair it with `strategies-catalog.md` -- the catalog is the checklist of
> hard-won strategies that must NOT be dropped just because they *sound*
> project-specific.

This is the load-bearing phase of the whole skill. The lessons file is what
actually compounds across project generations; everything else is scaffolding.

---

## Inputs to read

- Every `docs/runbooks/*-lessons.md` companion file (the densest source).
- The Gotchas / Lessons sections in `CLAUDE.md` and `status.md`.
- The Risks / edge-cases list in `architecture.md`.
- Any `docs/_reference/lessons-from-source-project.md` (inherited from a prior
  skill run -- feeds the merge in Phase 8).
- Skim `docs/history.md` and `docs/reviews/` for lessons not yet distilled into a
  `*-lessons.md` file.
- The `.claude/` tree (custom agents, project skills, settings) and `_tools/` --
  these *are* harvested strategies (#1, #4, #8, #14); their existence is evidence
  a strategy was exercised even if no lessons file names it yet.

---

## The KEEP / DROP / ANONYMIZE heuristic

> **Stack note.** The KEEP categories below name Node.js specifics (the canonical
> example). Read the runtime/async, HTTP/resilience, and logging categories as "the
> equivalent discipline in the source project's stack" -- a PowerShell stream-handling
> lesson or a Python `logging` lesson is the same KEEP, just different syntax. The
> remaining categories (test discipline, agent-testing & honesty, declaration
> correctness, documentation-as-ground-truth, workflow/orchestration, security) are
> stack-independent and port as-is.

Classify each lesson:

- **KEEP** -- a broadly-applicable engineering / agent-harness lesson (in the source
  project's stack). Port verbatim (or near).
- **ANONYMIZE** -- generic shape, project-specific naming. Rewrite to abstract,
  keep the pattern.
- **DROP** -- genuinely specific to this project's vendor API, business domain,
  or data. Doesn't port.

### KEEP if the lesson primarily concerns ANY of:

**Generic Node.js runtime / async** -- `.mjs`, `node:*` prefix, `"use strict"`,
ES Modules, `await import` deferred loading, top-level await; Promise wrapping,
async/await over callbacks, `for await` vs `Promise.all` tradeoffs, in-flight
mutex for parallel lazy-init, sequential vs fan-out.

**Generic HTTP / resilience** -- retry on 5xx/429/network only (never 4xx);
**exponential backoff with full jitter under shared-credential concurrency**;
separate larger 429 budget; honor `Retry-After`; **in-call patience bounded by
the client's hard tool-call timeout** (tune more-attempts-at-smaller-backoff, not
fewer-at-larger); **topology-independent rate handling** (no in-process limiter;
platform-native caps when scaled); structured error parsing; pagination patterns.
(Strategy #7.)

**Generic test discipline** -- pure-helper extraction; **the layered ordering**
(unit -> contract -> live smokes -> sub-agent regression -> agent-smoke); contract
tests via the real transport with **row-key locks and version-lockstep**; smoke
classification (read-only / NOOP / write / destructive); throwaway-resource
lifecycle + mutate-and-restore for destructive coverage; negative-path probes for
gates; **positive probes** (after reconciling an allowlist, probe the allowed
values are accepted live); **deterministic worker-process fan-out vs agent
fan-out** for mechanical checks. (Strategies #3, #4a, #6.)

**Agent-testing & honesty** -- **sandboxed agent-smoke** (a restricted-tool tester
+ an independent no-tool judge); **friction-is-the-deliverable**; **design for
honest failure** (errors that forbid fabrication; judges that penalize
memory-sourced answers; orchestrator ground-truthing of ambiguous results);
**session-start staleness** (connector/agents/allowlist load once; validate in a
fresh session; confirm freshness with one cheap call). These SOUND project-
specific (they mention an MCP surface) but the PATTERNS port to any agent-facing
tool -- ANONYMIZE the tool names, keep the pattern. (Strategies #4, #5, #9.)

**Declaration / config correctness** -- declare-don't-infer; **gate fields are
correctness-critical** (a declared-but-invalid value passes local then fails
live); **reconciliation against ground truth** (snapshot + live introspection,
bidirectional); **pick the oracle by defect class** (hard-error vs silent-accept);
**a silently-ignored input is worse than a rejected one**; one registry-wide
contract lock over N per-resource files; verify additions live before declaring.
(Strategy #2.)

**Documentation-as-ground-truth** -- snapshot the spec version-named into
`_reference/`; cite it, diff by sha256; the **isolated-tooling pattern** (a util
with its own package.json so its deps never ship). (Strategies #1, #14.)

**Generic logging / instrumentation** -- the `writeLog` accumulator; stderr-only
when stdout is a protocol channel; the stdout-guard interception pattern as a
contract invariant; structured JSON logs with a runId; **metadata-only
observation telemetry** (arg SHAPE not values, a signal taxonomy, async-context
plumbing so no return shape changes, a PII-no-leak unit test). (Strategy #10.)

**Generic workflow / orchestration** -- plan-subagent review before
implementation; one-question-per-prompt during triage/walkthroughs; soft-gate vs
schema-gate placement for destructive tools; audit-driven hardening flow;
**structured reviews to `docs/reviews/`** (synthesized, not transcripts;
rejected-findings-with-rationale as cross-session memory); doc-only-still-gets-a-
version-bump; the active-vs-durable history split; **the operating model**
(architect owns the mapping; sub-agent roles; model policy; gate each batch; one
voice; explicit-not-principle constraints); **stage correctness-before-expansion
and sweep-the-class**. (Strategies #12, #13, #15.)

**Agent-facing surface design** -- generic registry-driven tool surface over
one-tool-per-endpoint; **slim discovery by default + per-resource drill-in**;
size-guard large results; verbosity knobs. (Strategy #11.)

**Generic Lambda / serverless** -- handler-entry config block, IAM-over-keys,
CloudWatch as log destination, cold-start deferred imports.

**Generic security** -- validate at boundaries; no secrets in source; file-mode
0600 on token caches.

### DROP if the lesson primarily concerns:

- Specific vendor APIs (a particular Graph/Stripe/Slack/GitHub endpoint quirk),
  UNLESS it abstracts to a generic pattern -> then ANONYMIZE.
- Specific business domain (the project's customers, billing, product nouns).
- Specific tool-name prefixes / resource names / tenant IDs / UUIDs.
- Specific dependency SDKs by name, UNLESS the lesson is a generic pattern that
  happens to use the SDK (e.g., "use the SDK's stdio transport, don't hand-roll
  JSON-RPC" -> KEEP, abstract the SDK to `<MCP_SDK>`).
- A risk numbered against a specific API, UNLESS it abstracts (e.g., "PATCH on
  <vendor> relationship X requires `If-Match: <etag>`" -> ANONYMIZE to "resources
  that enforce optimistic concurrency reject PATCH without `If-Match`; check which
  ones do before assuming").

### ANONYMIZE -- mechanical substitutions

- Specific file paths: `lib/auth.mjs` -> `lib/<auth-module>.mjs`.
- Project-prefixed function/tool names: `pc_gdap_invite` -> `<feature>_create`.
- Version numbers: `v2.6.2` -> "(the version that added X)".
- Generic-pattern-with-specific-example: keep the pattern, replace the example,
  tag the domain inline if it aids understanding (e.g., "stdout discipline
  (protocol-on-stdout context)").

---

## Phase 7a -- show the extraction draft to the operator

Produce a structured table and let the operator approve/adjust before writing:

```
| Source lesson | Decision | Rationale | New phrasing (if ANONYMIZE) |
|---|---|---|---|
| Pure-helper extraction is non-negotiable... | KEEP | Generic test discipline | (unchanged) |
| A text label silently returned [] on a linked filter... | ANONYMIZE | The pattern (silent-wrong worse than error) is generic; the field is not | "An input the backend accepts but silently ignores is worse than one it rejects; make the gate reject what the backend won't honor." |
| The against family is ignored on prospects/milestones... | DROP | Vendor-resource-specific filter behavior | n/a |
```

Use `AskUserQuestion` only if there are <10 ambiguous decisions; for larger sets,
show the table and let the operator reply with edits in plain text. This 60-second
review is what stops a corrupted lessons file -- the heuristic catches the obvious
cases but project-specific lessons sometimes sound generic and vice-versa.

---

## Phase 7b -- write `lessons-from-source-project.md`

Write the KEEP + anonymized-ANONYMIZE lessons, organized by provenance section:

```markdown
# Lessons from Source Projects

> Broadly-applicable engineering and agent-harness lessons accumulated across
> project generations (the source stacks' discipline plus the stack-independent
> strategies). Lessons specific to a project's vendor APIs, tool names, or business
> domain were stripped; pattern-with-specific-example lessons were anonymized to
> keep the pattern.
>
> For new lessons learned in THIS project, accumulate them in the appropriate
> runbook companion lessons file (`docs/runbooks/*-lessons.md`); the next time
> this project is mined for a NEW starter kit, those new lessons will be
> evaluated and merged into the next generation of this file.

## Provenance

This file accumulates broadly-applicable lessons across project generations.
Each section header records which generation the lessons came from.

### From <SOURCE_PROJECT_NAME> (mined YYYY-MM-DD)

#### Architecture & async
- **<Lesson title>.** <body, anonymized where needed>

#### HTTP / resilience
...

#### Testing & agent-testing
...

#### Declaration correctness & documentation-as-ground-truth
...

#### Workflow & orchestration
...
```

Group by theme (the `####` sub-headers above mirror the KEEP categories) so a
future reader scans by concern. Keep each lesson to a titled sentence or two with
the *why* -- not a paragraph of project history.

---

## Phase 8 -- merge with inherited lessons

If `docs/_reference/lessons-from-source-project.md` already exists in the source
project (it was itself bootstrapped from an earlier kit), MERGE rather than
overwrite so wisdom compounds:

1. Read the inherited file and the newly-extracted Phase 7b lessons.
2. **Heuristic dedupe.** For each new lesson, signature = lowercase title +
   top-5 first-sentence keywords (excl. stop words). Compare against each
   inherited signature.
   - **True duplicates** (~=identical) -> keep the inherited version (older =
     more battle-tested), drop the new one.
   - **Near-duplicates** (>=~75% keyword overlap) -> show both side-by-side and ask
     the operator: merge / keep both / keep inherited / keep new. Beware
     collapsing distinct lessons with real nuance (e.g. "retry on 5xx for network
     calls" vs "...for downstream service calls").
3. Append the deduped new lessons under a fresh `### From <NEW_SOURCE> (mined
   YYYY-MM-DD)` section; preserve all prior generations' sections.

Merged structure: oldest generation first, newest last, each its own section.
