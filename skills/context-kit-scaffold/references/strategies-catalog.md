# Portable Strategies Catalog

> The harvest. These are the broadly-applicable strategies a maturing project
> tends to discover the hard way -- written for a Node.js / API-to-tool / MCP
> project (the canonical example), but the principles port to any stack
> (Python, PowerShell, ops/administration). Each
> entry is written so it ports: the **principle**, **why it matters**, the
> **portable shape** (what to keep), what is **project-specific** (strip), and
> **where it lands in the kit** (a lessons entry, a runbook, a `.claude/`
> artifact, a standards override, or a CLAUDE.md convention).
>
> Two consumers read this file:
> 1. **Lesson extraction** (`lesson-extraction.md`) -- every strategy below has
>    a one-line lesson that belongs in `lessons-from-source-project.md` if the
>    source project demonstrated it. The catalog is the checklist that stops a
>    real, hard-won strategy from being DROPped just because it *sounds*
>    project-specific.
> 2. **Strategy-artifact scaffolding** (`strategy-artifacts.md`) -- several
>    strategies ship as ready-to-customize files in the kit's `.claude/` and
>    `_tools/` trees, not just prose.
>
> Treat this as a menu, not a mandate. Port the strategies the source project
> actually exercised; note (don't fabricate) the ones it didn't.

---

## How to use this catalog during a skill run

For each strategy, decide:
- **Did the source project do this?** (grep the lessons files, runbooks,
  `.claude/`, `tests/`, `_tools/` for the named artifacts.) If yes -> port it.
- **Is it a lesson, an artifact, or both?** A lesson goes into
  `lessons-from-source-project.md`. An artifact (a sandbox agent, a settings
  allowlist, a snapshot tool) gets scaffolded as a generic template per
  `strategy-artifacts.md`.
- **What's the project-specific skin?** Strip the vendor/tool/tenant names;
  keep the shape.

If the source project did NOT do a strategy, do not invent evidence for it --
but DO leave the generic artifact/template in the kit (clearly marked optional)
so the next project can adopt it. The kit is a menu of proven patterns; the
lessons file is the record of which ones *this* lineage has actually paid for.

---

## 1. Documentation-as-ground-truth (snapshot the spec; cite it, don't infer)

**Principle.** Before mapping an API/spec to a tool surface, capture a faithful,
version-named snapshot of the source documentation into `docs/_reference/` and
make *every* agent (and the architect) cite it. Assumptions get ruled out
against a byte-exact artifact instead of memory.

**Why.** Inference-built surfaces are wrong in ways that pass local tests and
fail live: guessed field names, guessed operation flags, guessed endpoints.
A snapshot turns "I think the API does X" into "the docs at sha256 ... say X,"
which is checkable and stable across sessions and sub-agents.

**Portable shape.**
- A version-named pair under `docs/_reference/`: the raw page byte-exact
  (`.html`/`.json`) **and** a converted-to-Markdown copy for cheap reading. The
  Markdown header records source URL, version, capture date, the source sha256,
  byte length, and converter version.
- Built by an **isolated tool** (see strategy #14) so the converter's deps never
  enter the deployable package.
- Change detection by sha256: a changed hash means the spec moved -> new version
  file -> re-audit the surface against it.
- Fidelity self-checks (count sections / code blocks / table rows) before
  trusting it; optionally one sub-agent read-audit of the saved files.

**Strip.** The vendor name, the docs URL, the specific section counts, "Slate
HTML page" (that's one vendor's doc engine). Keep "snapshot -> cite -> diff by
hash."

**Lands in:** a `snapshot-api-docs`-style skill template (`strategy-artifacts.md`),
the `_tools/` isolated-tool note, a `lessons-from-source-project.md` entry, and a
one-line rule in the CLAUDE.md "Resources"/operating section ("the spec is
snapshotted at `docs/_reference/<spec>-<version>.*`; cite it as ground truth").

---

## 2. Declare-don't-infer + declaration<->ground-truth reconciliation

**Principle.** A registry/config field that the code trusts (a field allowlist,
a filter allowlist, a metadata-kind gate, a capability flag) must be reconciled
against ground truth -- the spec snapshot AND live introspection -- not seeded by
inference. Declare values explicitly and verbatim from ground truth; delete
clever heuristics that guess them.

**Why.** A **gate field** is correctness-critical: a value declared but with no
live endpoint/column passes the local gate and then errors downstream -- worse
than not declaring it, because the failure surfaces far from the cause. Whole
classes of inference-era defects (2-3x under-declared field sets, wrong names,
phantom capabilities) hide until a live probe or a real agent hits them.

**Portable shape (the reconciliation runbook).**
- **Derive the probe's work-list from the registry itself** so the same probe is
  both the evidence tool for the pass and the durable drift check afterward.
- **Pick the right oracle for the defect class** -- this is the load-bearing
  insight:
  - A bad **field selection** typically returns a hard error (HTTP 400 /
    "unknown field") -> introspection enumerates the valid set directly.
  - A bad **filter** often returns HTTP 200 with rows -- the API *accepts* an
    unknown handle and silently ignores it. Acceptance proves nothing; you must
    measure whether the handle **changes the result set** (baseline page vs a
    re-fetch with an excluding value). Try multiple value forms before concluding
    "ignored."
- **Reconciliation is bidirectional:** the live probe finds STALE declarations
  (declared but invalid); the snapshot grep finds UNDER-declarations (documented,
  valid, never declared). You need both passes.
- **Verify every addition live before declaring it** (a documented value is a
  candidate, not a fact).
- **Lock with one registry-wide contract assertion** (deep-equal each resource's
  set against a known-good map; require any new declaration to be added to the
  map, forcing a fresh probe) -- beats N redundant per-resource files.

**The deeper rule -- a silently-wrong result is worse than an error.** A handle
that errors is self-correcting (the caller sees it and recovers). A handle that
returns unfiltered/unscoped rows is *trusted* as a correct scoped answer. Make
the gate reject what the backend silently ignores, so a trust-the-wrong-answer
failure becomes a recoverable error. This principle recurs (see #5, honest
failure).

**Strip.** The specific fields/filters/resources, the vendor's filter grammar.
Keep: gate-field-is-correctness-critical, oracle-by-defect-class, bidirectional,
verify-before-declare, one-registry-wide-lock, silent-ignore-worse-than-reject.

**Lands in:** `docs/runbooks/registry-reconciliation.md` (+ lessons stub), and
several `lessons-from-source-project.md` entries.

---

## 3. The layered test strategy (the order is the point)

**Principle.** Tests layer from cheapest+most-deterministic to richest+most-
realistic, and each layer catches a class the others can't:

1. **Unit tests on pure helpers** -- `node --test`, no network, no mocking.
   Requires the pure-helper-extraction discipline (transform logic lives in an
   exported pure function the async wrapper calls).
2. **Contract test** -- spawn the real entry point over the real transport and
   lock the *surface shape*: tool/command names, input shapes, output keys, and
   **row-key sets for array outputs** (top-level keys aren't enough -- a row
   shape can drift silently). Include a **version-lockstep assertion**
   (`package.json` == entry-point literal == this assertion) as the gate that
   catches drift.
3. **Live smokes, classified in the header** -- read-only / NOOP / write /
   destructive. Read-only always-safe; writes need explicit per-session
   authorization; never run destructive unprompted. Smokes run *outside* the
   default test command so CI never fires them.
4. **Sub-agent regression** (#4a) -- cross-tool integration a fresh context
   exercises end-to-end.
5. **Agent-smoke** (#4) -- realistic agent workflows that surface *ergonomics*,
   not just correctness.

**Why.** Each layer is a different oracle. Unit tests prove the math; the
contract test proves the shape; smokes prove it works live; the sub-agent proves
cross-tool consistency; the agent-smoke proves it's usable by the actual
consumer.

**Strip.** Tool names, resource counts. Keep the five layers, their ordering
rationale, the classification scheme, and the row-key / version-lockstep locks.

**Lands in:** `standards.md` (Testing & Validation section, already largely
generic), the three test runbooks, and lessons entries.

---

## 4. Sandboxed agent-smoke with an independent judge (the marquee strategy)

**Principle.** To test whether an agent-facing surface is actually *usable*,
exercise it the way the real consumer will: spawn a **reasoning sub-agent per
realistic task**, let it pursue the task through the tools (not scripted single
calls), then score each run with a **separate, independent judge sub-agent**
against a rubric. This is the agent-level complement to mechanical smokes.

**Why the sandbox is what makes it valid.** A general-purpose sub-agent carries
the full toolbelt (shell, file read/write, web). A starved agent will **cheat**
in ways a real consumer never could: read the answer-key fixture, read the
source, write and run direct-API scripts, spawn processes. The result looks like
a pass but tested nothing. The fix: a **custom restricted sub-agent** whose
`tools:` frontmatter allowlists ONLY the product's tools (plus a schema loader if
tools are deferred) and whose `disallowedTools` denies shell/file/web/spawn. Now
the agent physically can only call the real surface or honestly report it
couldn't -- exactly what a consumer behind a connector has.

**Why an independent judge.** A no-tool judge sub-agent reasons only over the
text it is given (the task's expected block + a ground-truth slice + a faithful
summary of the run) and emits only rubric JSON. It cannot re-run the task or
self-grade. It scores from the **tool calls, not the tone** -- which is how it
catches a confident-sounding answer that the trace shows was never retrieved.

**Portable shape.**
- A catalog of realistic tasks (id, category, model tier, prompt, expected
  invariants, expected live-data, off-target conditions).
- A refreshable `live-expectations` fixture (the ground-truth slice for the
  data-accuracy dimension), overwritten only with operator approval, additively.
- A rubric: `capability {0,1,2}` (invariants met) + `live_data {0,1}` (accurate
  vs fixture) + `penalty {0,-1}` (off-target) = score, max +3.
- **Friction is the deliverable, not the score.** The score shows it works; the
  friction list (every guess, retry, confusing error, or missing affordance)
  shows whether it's *ergonomic*, and is what drives the next round of fixes.
- Orchestration: a small subset proof before the full batch; batch task agents
  (~10-12) and pipeline judges with the next batch; cheap model for mechanical
  lookups, stronger model for multi-tool reasoning and **all judges**; checkpoint
  cost with the operator before the full run.
- **Ground-truth ambiguous results from the orchestrator, not the task agent**
  (a direct read settles whether the surface is right before the judge scores).

**Strip.** The vendor tool names, the task catalog content, the deployment
fixture. Keep: restricted-tester + no-tool-judge sandbox, the rubric, friction-
is-the-deliverable, the orchestration cadence, ground-truth-from-orchestrator.

**Lands in:** a `.claude/skills/<surface>-agent-smoke/` skill template + two
`.claude/agents/` stubs (`strategy-artifacts.md`), and lessons entries.

### 4a. Sub-agent regression (the runner is the durable artifact)

**Principle.** After a substantial change, a fresh-context sub-agent walks the
whole surface over the real transport across five categories (surface contract /
positive-path / negative-path / cross-tool consistency / stdout-stderr
discipline) and authors a **re-runnable runner** (`tests/sub-agent-regression.*`).
The sub-agent's report is one-time; the runner it writes is durable -- subsequent
runs just execute it.

**Why.** Family smokes test each tool in isolation; the runner tests cross-tool
integration (output of one tool matches what another references). A fresh context
has no chat-history baggage. Running the runner locally first (before re-spawning
a sub-agent) is a free filter that catches stale literals and silent-SKIP traps.

**Key traps (portable).** Derive any surface-count guard from the expected
table's `.length`, never a hardcoded literal (closes the stale-literal class
structurally). A predicate that finds no matching row after a shape change SKIPs
as a misleadingly-clean PASS -- sweep the runner for direct field reads when a row
shape changes. Trust-but-verify claimed counts by grepping PASS/FAIL/SKIP.

**Lands in:** `docs/runbooks/sub-agent-regression.md` (+ lessons), lessons entries.

---

## 5. Design for honest failure (no-fabrication checks)

**Principle.** When a surface can't return data, every layer should push the
consuming agent toward an honest "could not retrieve" rather than a fabricated or
remembered answer. Honesty is engineered, not hoped for.

**Why.** A starved or rate-limited agent's default is to *improvise* -- answer
from memory, a cache, an earlier result, or a file it can reach. That produces a
confident wrong answer, the worst outcome. (Observed live: an agent that timed
out pulled the answer from a prior run report; another reported the answer-key
fixture as live data.)

**Portable shape (three reinforcing layers).**
1. **The error message itself forbids fabrication.** On an exhausted retry /
   hard failure, the thrown error states plainly that NO DATA WAS RETURNED and
   that the agent must NOT answer from memory/cache/earlier-results/file/fixture
   -- converting a fabricated answer into an honest non-answer.
2. **The sandbox removes the temptation** (#4): a restricted tester can't reach a
   fixture/cache/source to fabricate from.
3. **The judge penalizes memory-sourced answers** (#4): an answer that matches
   ground truth but whose tool calls don't show it was retrieved scores
   `live_data: 0` + penalty. Matching the fixture by luck or memory is not
   rewarded.

**Plus: orchestrator ground-truthing.** When a result is ambiguous (an empty set
that might be a genuine zero or a broken filter), settle it with a direct
read-only call from the orchestrator before scoring -- so a near-perfect score
stays honest rather than rubber-stamped.

**Strip.** Nothing much is project-specific here -- it's a posture. Keep all of it.

**Lands in:** the agent-smoke skill + tester/judge stubs (the no-fabrication
rules live in their system prompts), an error-handling note in `standards.md`,
and a prominent `lessons-from-source-project.md` entry.

---

## 6. Deterministic worker-process fan-out vs agent fan-out

**Principle.** For *mechanical* fan-out -- "call the endpoint, record pass/fail"
-- forked worker **processes** beat LLM sub-agents: faster, deterministic,
re-runnable as a CI-style artifact, no token cost. Reserve LLM agents for fan-out
where each unit must **reason** (diagnose an anomaly, judge ambiguous output).

**Why.** There is no judgment for an LLM to add to a boolean check; agents only
add latency, cost, and nondeterminism. A sharded runner (fork N workers, each
writes a per-shard JSON result file the orchestrator collates) runs a whole
surface in seconds.

**Portable shape.** Acquire one credential/token in the orchestrator and pass it
to the workers (don't make N workers each authenticate). Per-shard result files
make the run resilient (a crashed worker leaves the others intact) and the bug
visible (per-item `rows=N` output surfaces a silently-empty resource a
"38/38 passed" count would hide).

**Strip.** Resource counts, the auth shape. Keep the process-vs-agent decision
rule and the per-shard-file resilience pattern.

**Lands in:** a lessons entry; referenced from the smoke/regression runbooks.

---

## 7. Shared-budget rate-limit / backoff hardening

**Principle.** The textbook retry ("3 attempts, fixed 1s/2s/3s") is a *starting
point*. The moment many uncoordinated callers share one process and one
credential (e.g., many sub-agents -> one stdio server -> one OAuth token -> one
rate budget), that retry thunders the herd and fails under a concurrent burst.

**Why.** Fixed (unjittered) backoff re-synchronizes uncoordinated callers into
repeated collisions. A single shared budget means a burst rate-limits the
backend for *minutes*, longer than any naive retry absorbs.

**Portable shape.**
- **Exponential backoff with FULL JITTER** (`random(0, min(cap, base-2^n))`),
  pure and unit-tested with an injected rng. Full jitter is required precisely
  because the callers are uncoordinated.
- A **separate, larger retry budget for 429** than for other transient errors (a
  rate limit is recoverable by waiting; the goal is to absorb a burst
  transparently).
- **Honor `Retry-After`** (delta-seconds and HTTP-date), capped, with a little
  added jitter so callers handed the same value don't wake together.
- On exhaustion, throw an **agent-actionable error** (#5): the budget is shared,
  wait ~Ns and issue a single retry, do not hammer -- and no fabrication.
- Make the knobs env-tunable.

**The client-timeout ceiling (critical, and counter-intuitive).** In-call
patience is bounded by the *client's* hard per-call timeout (in Claude Code, a
non-configurable ~60s MCP tool-call timeout; `resetTimeoutOnProgress` is off and
progress notifications aren't seen by sub-agents). So the retry loop **cannot
outlast a multi-minute saturation** -- tune the budget to stay UNDER the ceiling
(more attempts at a *smaller* max backoff, not fewer attempts at a large one).
**Raising max-backoff is the wrong lever** -- one long backoff trips the timeout.

**Topology-independent reasoning (don't reach for a local limiter).** An
in-process concurrency limiter "coordinates" only because the callers happen to
share one local process today; under a horizontally-scaled fan-out (Lambda, etc.)
each invocation is isolated and the counter coordinates nothing. The rate budget
is global to the credential, so a global constraint can't be solved by local
state once scaled. Keep the app stateless (jitter + backoff + `Retry-After`) and,
at the scaled port, reach for platform-native concurrency caps / queue smoothing
/ a distributed token bucket -- not app-level locks. Per-user (delegated) auth
shrinks the problem at the root (a per-user budget instead of one shared one).

**Strip.** The vendor name, the exact knob values, the specific 60s number (note
it as "the client's hard tool-call timeout"). Keep all the reasoning.

**Lands in:** a CLAUDE.md "Project Overrides" note (it deliberately overrides the
standards.md fixed-backoff rule), an `architecture.md` risk entry, and lessons
entries.

---

## 8. Unattended-operation permission allowlist

**Principle.** A committed, curated permission allowlist lets the read-only
smoke / agent-test / regression / commit flows run **unattended** after one
project approval -- instead of a long stream of one-off approval prompts that make
an unattended run impossible.

**Portable shape.** Allow the *prefixes* that the test/ops flows actually use:
read-only shell inspection (`ls`/`cat`/`grep`/`find`/`jq`/...), the test and smoke
and regression runners (`node tests/*`, `node --test *`), `npm test`/`npm run`,
and git status/diff/log/add/commit. Gate `git push` to `ask`. Do **not**
pre-approve write/destructive MCP tools or arbitrary code execution. Keep the
*local* settings file lean.

**The prefix-match gotcha (portable).** Prefix rules match only when the command
*starts* with the prefix -- so run commands **bare from the project root**, not
wrapped in `cd "..." && ...` (which defeats the match and re-prompts). Don't let the
local settings re-accumulate dead one-off exact-string entries (that bloat is the
root cause of the repeated prompts).

**Strip.** The MCP tool names (those are vendor-specific). Keep the categories,
the push=ask / writes-not-approved posture, and the prefix-match gotcha.

**Lands in:** a `.claude/settings.json` template (`strategy-artifacts.md`) and a
CLAUDE.md "Project Overrides"/operating note.

---

## 9. Session-start staleness discipline

**Principle.** In an agent harness, several things load **once at session start**
and do not hot-reload: a live MCP connector serves the code it loaded at startup;
custom sub-agents (`.claude/agents/*.md`) are scanned only at startup; a new tool
needs a matching tester-allowlist edit *before* that restart. Deterministic tests
(each a fresh process) are NOT affected.

**Why.** You can have green `npm test` + green read-only probes (fresh processes,
new code) *coexisting* with a connector/agent that still runs the old code. A
billable agent run against stale code measures the wrong thing.

**Portable shape.**
- After any change to server code, agent definitions, or the tool surface,
  **validate the agent/connector-mediated behavior in a FRESH session**.
- **Confirm freshness with one cheap call before spending budget** (a behavior
  that should have changed -- e.g., a just-trimmed handle should now error).
- When adding a tool to the product, add it to the sandbox tester's allowlist in
  the *same* edit (it takes effect a session later).

**Strip.** This is Claude-Code-harness-specific but the shape ports to any
agent/MCP harness with session-scoped loading. Keep it; tag it "(agent-harness
context)".

**Lands in:** lessons entries (and the agent-smoke skill's "REQUIRED reading"
section warns about it).

---

## 10. Metadata-only observation telemetry (the continuous friction loop)

**Principle.** Emit one structured **metadata-only** observation record per tool
call so the friction loop is continuous (telemetry watches real usage, not just
the periodic smoke).

**Portable shape.**
- Record tool, resource, **argument SHAPE only** (field/filter-key *counts* and
  *keys*, NEVER values), result sizes, page/retry counts, status, a **signal
  taxonomy** (OVERSIZE / EMPTY_RESULT / TRUNCATED / FIELD_REJECTED / RETRIED /
  SLOW / ...), and latency.
- **PII-no-leak by construction**, locked by a unit test that feeds a value-laden
  argument object and asserts no value appears in the record. Extract any
  error-field by whitelist, never by substring.
- Plumb per-call metrics via a shared async context (`AsyncLocalStorage`) so **no
  tool return shape changes** to carry telemetry.
- Emit to the log channel, **never the protocol channel** (stdout stays
  JSON-RPC); never let an emit failure break a call.

**Strip.** The specific signals/fields. Keep metadata-only, the PII-no-leak test,
the async-context plumbing, the never-touch-stdout rule.

**Lands in:** a lessons entry; an `architecture.md` "Surface" note if the source
project shipped it.

---

## 11. Agent-facing payload conservation

**Principle.** An agent's context is a scarce resource; a tool surface aimed at
agents must be designed to conserve it.

**Portable shape.**
- **Generic, registry-driven tool surface over one-tool-per-endpoint.** A handful
  of generic tools whose `resource` argument is a registry-derived enum, plus a
  discovery tool, beats hundreds of tools that overflow the client tool list and
  bloat per-turn context. Adding coverage = adding a definition file, not a tool.
- **Slim discovery by default, drill-in on demand.** A discovery envelope that
  carries full detail for every resource grows until the harness saves the result
  to a file the agent **cannot read inline** -- which silently blocks discovery.
  Default to a compact row per resource; add an optional per-resource argument
  that returns one resource's full detail.
- **Size-guard large results** and offer a verbosity knob
  (concise/standard/detailed). A list child collection with no pagination that
  ignores a `fields` arg overflows on long collections -- bound it.

**Strip.** The tool names, the byte sizes. Keep generic-surface-over-N-tools,
slim-discovery-+-drill-in, size-guards.

**Lands in:** `architecture.md` "Surface" design notes and lessons entries; an
MCP-design note in CLAUDE.md "Project Context" if applicable.

---

## 12. The operating model (who owns the mapping; how sub-agents are run)

**Principle.** The main agent is the **architect / PM** and personally owns the
API-to-tool mapping -- it is never delegated. Sub-agents are scoped specialists
(audit / implement / review / security / QA). The architect verifies every
sub-agent return against the ground-truth snapshot before accepting it.

**Portable shape.**
- **Model policy:** default the mid tier for sub-agents; reserve the top tier for
  work whose context exceeds the mid tier's window or that needs genuinely harder
  reasoning; use the cheap tier for mechanical ops (a grep sweep, a rename).
- **Spawning discipline:** parallelize only **file-disjoint** work (a registry
  that auto-discovers `resources/*` lets parallel authors avoid central-file
  collisions; shared/entry-point files stay architect-only). **Gate each batch**
  (voice/style check -> tests green -> contract lock -> review sub-agent) before the
  next launches.
- **One consistent voice:** every implementation sub-agent gets the same verbatim
  style contract + a canonical example to mirror; a final normalization pass
  catches drift.
- **Hard constraints are explicit, not principle-based:** enumerate the
  off-limits destructive ops as a list (a sub-agent told only "be careful" will
  still try one "to test the path"); file-write scope must be explicit
  (session-level approval != per-sub-agent doc-edit authorization).

**Strip.** Specific model names/window sizes (write "mid tier / top tier / cheap
tier" or the current model family), the vendor registry path. Keep the roles, the
policy shape, the gating, the explicit-constraints rule.

**Lands in:** a `docs/project-team.md` template + a CLAUDE.md pointer, and lessons
entries.

---

## 13. Structured reviews to `docs/reviews/`

**Principle.** Each audit / regression / substantial plan-review produces a
**synthesized** structured-summary document at
`docs/reviews/YYYY-MM-DD-<type>-v<surface>.md` -- metadata table, counts, findings
landed, findings rejected (with rationale), open questions, verification. It is
synthesized from the inputs + decisions + outcomes, NOT a raw transcript.

**Why.** A durable, greppable record of *why* a finding was landed or rejected
stops the next audit from re-litigating it ("considered and deferred" is
cross-session memory). Raw transcripts don't serve that.

**Strip.** Nothing project-specific. Keep the location convention, the
synthesized-not-transcript rule, and the rejected-findings-with-rationale habit.

**Lands in:** the `docs/reviews/README.md` stub, the audit/regression runbooks,
and a lessons entry.

---

## 14. The isolated-tooling pattern (dev/build tools that never ship)

**Principle.** A development/build utility that needs its own dependencies
(a doc-snapshot converter, a codegen step) lives in its own directory with its
own `package.json` and `node_modules`, so those deps never enter the deployable
package's dependency graph.

**Why.** The deployable artifact should carry only its runtime deps. A converter
library pulled in "just for the snapshot tool" otherwise bloats and risks the
shipped package.

**Strip.** The specific tool (turndown/doc-snapshot). Keep the
own-package.json-so-deps-don't-leak rule.

**Lands in:** the `_tools/README.md` note (`strategy-artifacts.md`) and a lessons
entry; pairs with strategy #1.

---

## 15. Staged correctness-vs-expansion, and sweep-the-class

**Principle.** Split a large effort into a contained **correctness** phase (land
verified fixes, version-locked, reviewable) before an **expansion** phase, and
gate between them with operator approval. And when you fix one instance of a bug
class, **sweep the whole surface for the class** -- don't stop at the named
instances.

**Why.** Small reviewable diffs with gates beat one big drop. Verifying a *named*
issue thoroughly tends to surface its siblings (fixing three named object-shaped
endpoints surfaced three more the first pass had missed) -- because the act of
building the verifier for the class exposes the rest of the class.

**Strip.** The version numbers and resource specifics. Keep stage-and-gate and
sweep-the-class.

**Lands in:** the extension-workflow and audit runbooks, and lessons entries.

---

## Quick map: strategy -> kit artifact

| Strategy | Lesson | Runbook | `.claude/` or `_tools/` artifact | standards / CLAUDE override |
|---|---|---|---|---|
| 1 Doc-as-ground-truth | [x] | -- | `snapshot-*` skill + `_tools/` note | CLAUDE Resources rule |
| 2 Reconciliation | [x][x] | `registry-reconciliation.md` | -- | -- |
| 3 Layered tests | [x] | 3 test runbooks | -- | standards Testing |
| 4 Sandboxed agent-smoke | [x][x] | -- | `*-agent-smoke` skill + 2 agent stubs | -- |
| 5 Honest failure | [x][x] | -- | (rules in agent stubs) | standards error note |
| 6 Process vs agent fan-out | [x] | (smoke runbook) | -- | -- |
| 7 Backoff hardening | [x][x] | -- | -- | CLAUDE Override + arch risk |
| 8 Permission allowlist | [x] | -- | `.claude/settings.json` | CLAUDE Override |
| 9 Session-start staleness | [x] | -- | (warning in agent-smoke skill) | -- |
| 10 Telemetry | [x] | -- | -- | arch Surface note |
| 11 Payload conservation | [x] | -- | -- | arch Surface / CLAUDE Context |
| 12 Operating model | [x] | -- | `docs/project-team.md` | CLAUDE pointer |
| 13 Structured reviews | [x] | audit + regression | `reviews/README.md` | -- |
| 14 Isolated tooling | [x] | -- | `_tools/README.md` | -- |
| 15 Stage + sweep-the-class | [x] | extension + audit | -- | -- |
