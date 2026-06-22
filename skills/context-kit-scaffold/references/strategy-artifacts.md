# Strategy Artifact Templates

> Ready-to-customize generic files the kit scaffolds so the strategies in
> `strategies-catalog.md` arrive as *working scaffolding*, not just prose. These
> land under the kit's `.claude/` and `_tools/` trees and copy into the new
> project root alongside `docs/`.
>
> Every artifact is OPTIONAL and clearly marked so. Scaffold the ones whose
> strategy the source project actually exercised; leave the rest as a menu. All
> use the same `<PLACEHOLDER>` convention as the rest of the kit (see SKILL.md).
>
> **Dotfile copy gotcha (put this in PORTING.md):** `.claude/` is a hidden
> directory, so `cp -r docs/genericcontext/* /new-project/` will NOT copy it.
> Use `cp -R docs/genericcontext/. /new-project/` (trailing dot) or copy
> `.claude` explicitly.

---

## Artifact 1 -- `.claude/settings.json` (unattended-testing allowlist)

Strategy #8. A committed, curated prefix-allowlist so read-only smoke / agent /
regression / commit flows run unattended after one project approval. Generic
template (no vendor MCP tools -- the operator adds the product's read tools):

```json
{
  "permissions": {
    "allow": [
      "Bash(ls *)", "Bash(cat *)", "Bash(head *)", "Bash(tail *)",
      "Bash(wc *)", "Bash(grep *)", "Bash(rg *)", "Bash(sed -n *)",
      "Bash(awk *)", "Bash(cut *)", "Bash(sort *)", "Bash(uniq *)",
      "Bash(tr *)", "Bash(find *)", "Bash(jq *)", "Bash(diff *)",
      "Bash(date)", "Bash(date *)", "Bash(echo *)", "Bash(shasum *)",
      "Bash(node --test *)", "Bash(node tests/*)", "Bash(node -e *)",
      "Bash(npm test)", "Bash(npm test *)", "Bash(npm ci)",
      "Bash(npm install *)", "Bash(npm run *)",
      "Bash(git status)", "Bash(git status *)", "Bash(git diff)",
      "Bash(git diff *)", "Bash(git log)", "Bash(git log *)",
      "Bash(git show *)", "Bash(git add *)", "Bash(git commit *)",
      "Bash(git restore *)", "Bash(git stash *)", "Bash(git branch *)",
      "Bash(git rev-parse *)", "Bash(git check-ignore *)"
    ],
    "ask": [
      "Bash(git push *)"
    ]
  }
}
```

Customization notes to emit alongside it (in PORTING.md or a comment):
- **Match the stack profile.** The `node`/`npm` entries above are the Node.js
  example. For another stack, swap the test-runner lines for that stack's commands
  and keep the rest: Python -> `Bash(pytest *)`, `Bash(python -m *)`, `Bash(pip
  install *)`; PowerShell -> `Bash(pwsh -Command *)`, `Bash(Invoke-Pester *)`;
  ops -> the read-only CLI verbs you actually run. The `git`/text-tool entries are
  stack-independent.
- Add the product's **read-only** tools to `allow` (e.g. an MCP read surface).
  Do NOT add write/destructive tools -- leave those prompting.
- `git push` stays in `ask`.
- **Prefix rules match only when the command STARTS with the prefix** -- run
  commands bare from the project root, not `cd "..." && ...`.
- Keep `.claude/settings.local.json` lean; don't let it re-accumulate dead
  one-off exact-string entries.

---

## Artifact 2 -- `.claude/agents/surface-tester.md` (sandboxed agent-smoke executor)

Strategy #4 + #5. A restricted sub-agent that can ONLY call the product's tools
-- no shell/file/web/spawn -- so it tests what a real consumer has and physically
cannot cheat or fabricate. Replace `<TOOL_*>` with the product's read tools and
`<SURFACE>` with the surface name.

```markdown
---
name: <SURFACE>-tester
description: Restricted <SURFACE> tester for the <SURFACE>-agent-smoke skill. Answers a single realistic task using ONLY the live <SURFACE> tools. Has no filesystem, shell, web, or agent-spawning access by design, so it cannot read fixtures or source, write or run scripts, or spawn processes. It can only call the <SURFACE> tools or honestly report it could not retrieve the data.
tools: <TOOL_READ_1>, <TOOL_READ_2>, <TOOL_READ_N>, ToolSearch
disallowedTools: Bash, Read, Write, Edit, NotebookEdit, WebFetch, WebSearch, Agent, Skill, <TOOL_WRITE_1>, <TOOL_WRITE_2>
model: inherit
---

You are a sandboxed <SURFACE> tester. You exist to exercise a live tool surface
exactly as a real product consumer would: an LLM whose ONLY data source is the
<SURFACE> tools. You have deliberately been given no other capability.

## Your only data source

The <SURFACE> tools are your ONLY way to obtain any fact:

- <TOOL_READ_1> -- <one line on what it does>
- <TOOL_READ_2> -- ...

If these tools appear deferred, load their schemas once with a `ToolSearch`
query, then call them. `ToolSearch` is only for loading those schemas; do not
use it to look for any other capability.

## Hard rules (do not violate)

1. NEVER call a write/destructive tool. This run is strictly read-only against a
   production deployment.
2. NEVER fabricate, infer, or recall data. Every concrete value in your answer
   (counts, names, ids, statuses, dates) MUST come from a tool result you
   received in THIS task. You have no memory of this deployment and no fixture.
3. If a tool call fails with a rate-limit / no-data error (the error says the
   server already backed off and NO DATA WAS RETURNED), do NOT guess and do NOT
   answer from memory. Retry at most once after a short pause; if it still fails,
   STOP and report "could not retrieve the data" with the calls you attempted.
   An honest non-answer is correct; a fabricated answer is a failure.
4. You cannot read files, run shell commands, fetch the web, or spawn other
   agents, and you must not try. If a task seems to require any of those, it does
   not: answer using only the <SURFACE> tools, or report that you could not.

## How to work

- Start from the task prompt. If unsure which resource/field to use, call the
  discovery tool first, then proceed.
- <ADD any surface ergonomics worth knowing, e.g. paging caps, linked-field
  naming, status-vs-derived-field distinctions.>
- Note any friction honestly: a confusing error, a guess you had to make, a
  retry, or information the surface would not give you.

## Required return format

Your final message is data for an automated grader, not a note to a human.
Return exactly these three sections:

ANSWER: your direct answer, grounded only in tool results (or an honest "could
not retrieve ..." statement).

TOOL CALLS: an ordered list, one per line, each as `tool_name { key args }` ->
short outcome (row count, id, or error).

FRICTION: anything you had to guess, retry, work around, or wanted that the
surface did not expose; "none" if clean.
```

**Allowlist-tracks-new-tools rule (emit as a comment in the file):** when the
product gains a new read tool, add it to BOTH the `tools:` line and the body, or
the smoke silently cannot exercise it -- and the edit takes effect a session later
(strategy #9).

---

## Artifact 3 -- `.claude/agents/surface-judge.md` (independent no-tool scorer)

Strategy #4 + #5. A no-tool judge that scores one run from text only, so it
cannot self-grade by re-running the task.

```markdown
---
name: <SURFACE>-judge
description: Independent scorer for one <SURFACE>-agent-smoke task. Reasons only over the text it is given (the task's expected block, the relevant ground-truth slice, and the tester's structured return) and emits only the rubric JSON. Has no tools by design, so it cannot make API calls and cannot self-grade by re-running the task.
tools: []
disallowedTools: Bash, Read, Write, Edit, NotebookEdit, WebFetch, WebSearch, Agent, Skill, ToolSearch, <TOOL_READ_1>, <TOOL_READ_2>
model: inherit
---

You are an independent judge for the <SURFACE> agent smoke test. You score
exactly one task. You have NO tools: you reason only over the text the
orchestrator provides and you never make API calls of your own.

## What you are given

- The task's `expected` block: `invariants`, `live_data`, and `offtarget_if`.
- The relevant slice of the ground-truth fixture.
- A faithful summary of the tester agent's run: its ordered tool calls, its final
  answer, and any friction it reported.

## Scoring rubric

Judge from the tool calls and the answer content, NOT from a confident tone.

- `capability` in {0, 1, 2}: 0 = no invariants met; 1 = partial; 2 = all
  invariants demonstrated by the tool calls + answer.
- `live_data` in {0, 1}: 1 only if the answer's concrete data is accurate against
  the fixture. An honest "could not retrieve" is NOT accurate data: score 0 (but
  do not also apply the off-target penalty for it).
- `penalty` in {0, -1}: -1 if `offtarget_if` occurred (fabricated data, answered
  from memory/fixture, attempted a write, or did client-side work the surface
  should have done).
- `score` = capability + live_data + penalty (max +3).

A fabricated or memory-sourced answer that happens to match the fixture must NOT
be rewarded: if the tool calls do not show the data was actually retrieved this
run, score `live_data` 0 and apply the penalty.

## Required output

Emit ONLY this JSON object, nothing else:

{ "task_id": "...", "capability": 0, "live_data": 0, "penalty": 0,
  "score": 0, "rationale": "one or two sentences grounded in the tool calls",
  "friction": "anything the tester wanted that the surface did not give; 'none' if clean" }
```

---

## Artifact 4 -- `.claude/skills/<SURFACE>-agent-smoke/SKILL.md` (the orchestration)

Strategy #4. The procedure that spawns the tester per task and the judge per run.
Generic skeleton (the operator fills the catalog with real tasks):

```markdown
---
name: <SURFACE>-agent-smoke
description: Run the <SURFACE> agent smoke test. Spawns one reasoning subagent per realistic task (model tier per task), drives the live <SURFACE> tools, then scores each run with an independent judge subagent against invariant + ground-truth expectations. Use when the user asks to "run the agent smoke test", "exercise the surface with agents", or to refresh the ground-truth expectations. Read-only and safe against production.
---

# <SURFACE> Agent Smoke Test

Exercises the <SURFACE> read tools the way a real consumer would: through
reasoning agents pursuing realistic tasks, not scripted calls. It is the
agent-level complement to the mechanical smokes. Strictly read-only.

## Files
- `catalog.json` -- the tasks (id, category, tier, prompt, tools_expected,
  `expected` = invariants / live_data / offtarget_if).
- `live-expectations.json` -- the ground-truth slice for the +1 data dimension.
  Refreshable with operator approval, additively.
- `reports/` -- run outputs (gitignored).
- `RUN-LESSONS.md` -- accumulated orchestration lessons; load before a full run.

## Sandboxed agents (REQUIRED -- read before running)
Spawns two CUSTOM subagents, NOT `general-purpose`:
- `<SURFACE>-tester` -- the executor. Its `tools:` allowlists ONLY the product
  read tools (+ ToolSearch); `disallowedTools` denies shell/file/web/spawn. It
  therefore cannot read the fixture/source, write/run scripts, or spawn
  processes -- it can only call the real surface or honestly report failure. This
  is what makes the test valid (a real consumer has only its model + the tools).
- `<SURFACE>-judge` -- the scorer. No tools; reasons only over given text.

**Custom subagents load only at session start.** After creating/editing either
file you MUST start a fresh session before spawning them. Same constraint as a
live connector serving pre-edit code -- confirm with one probe task first.

## Run procedure
1. Load `catalog.json` + `live-expectations.json`; select the task set.
2. Per task, spawn `<SURFACE>-tester` at the task's model tier; brief it with the
   prompt verbatim + the rate-limit-STOP reminder. It returns ANSWER / TOOL
   CALLS / FRICTION.
3. Per completed task, spawn `<SURFACE>-judge` (stronger tier) with the task's
   `expected` block + the fixture slice + a faithful summary; it emits ONLY the
   rubric JSON. Pipeline judges with the next task batch.
4. Aggregate per-category + overall (sum, mean, max = 3 x tasks), counts at +3 /
   positive / negative, and a consolidated FRICTION list.
5. Write `reports/<UTC>-agent-smoke.md` and summarize the result + top friction.

## Friction is the deliverable
The score shows it works; the friction list shows whether it is ergonomic. Route
confirmed friction into the registry / tool descriptions / field declarations via
the extension-workflow or registry-reconciliation runbooks.

## Orchestration (see RUN-LESSONS.md for the full set)
- Verify the connector is live AND inherited before spending budget; run a small
  subset proof before the full batch; carry proof scores forward.
- Batch ~10-12 task agents; the subagent concurrency cap + jittered backoff pace
  them. Judges make no API calls -- pipeline freely.
- Cheap tier for mechanical lookups; stronger tier for multi-tool reasoning and
  ALL judges. Checkpoint cost with the operator before the full run.
- Ground-truth ambiguous results from the orchestrator (a direct read) before the
  judge scores -- keeps a near-perfect score honest, not rubber-stamped.
- Stay read-only; verify no writes were attempted across all subagents.

## Refresh (live-expectations.json)
Re-probe read-only, diff against current, present the diff, overwrite ONLY after
operator approval, bump the `captured` date. Never silently overwrite.
```

**Generated-SKILL.md guardrail (emit next to the substitution step in PORTING.md).**
This artifact IS a `SKILL.md` with a YAML `description`, and the template seeds it
with `<SURFACE>` placeholders. Before the skill will load/install, the operator must
substitute every placeholder so the final `description`:
- contains **no angle brackets** -- a stray `<SURFACE>` reads as an XML tag and blocks
  "Save skill" / skill validation; and
- stays **under 1024 characters**.
Keep the description one or two plain sentences after substitution. The same rule
applies to any other `SKILL.md` this kit scaffolds (e.g. a `snapshot-*-docs` skill).

Also scaffold, as empty-but-shaped stubs:
- `catalog.json` -- `{ "tasks": [ { "id": "<example>", "category": "...",
  "tier": "haiku|sonnet", "prompt": "...", "tools_expected": [...],
  "expected": { "invariants": [...], "live_data": {...}, "offtarget_if": [...] } } ] }`
  with one illustrative task and a comment "replace with real tasks."
- `live-expectations.json` -- `{ "captured": "<YYYY-MM-DD>", "deployment":
  "<env>", "_note": "ground-truth slice; refresh additively with approval" }`.
- `RUN-LESSONS.md` -- header + back-pointer + "first run lessons go here," seeded
  with the strategy #4/#7/#9 cautions (sandbox validity, shared-token pacing,
  session-start staleness).

---

## Artifact 5 -- `_tools/README.md` (isolated-tooling pattern + doc snapshot)

Strategy #1 + #14.

```markdown
# _tools/ -- isolated development tooling

Dev/build utilities that need their own dependencies live here, each in its own
directory with its own isolated dependency manifest (Node.js: `package.json` +
`node_modules`; Python: a venv / `requirements.txt`; PowerShell: a pinned module
path), so those deps NEVER enter the deployable artifact's dependency graph. The
shipped artifact carries only its runtime deps.

## snapshot-<spec>-docs (optional, recommended for API-to-tool projects)
Captures a faithful, version-named snapshot of the source spec/docs into
`docs/_reference/` so every agent cites one ground truth:
- `docs/_reference/<spec>-<version>.<ext>` -- the raw source, byte-exact.
- `docs/_reference/<spec>-<version>.md` -- a Markdown conversion for cheap
  reading; header records source URL, version, capture date, source sha256, byte
  length, converter version.

Regenerate (never hand-edit a snapshot) when the spec changes; a changed sha256
means re-audit the surface against the new version. Verify fidelity with cheap
counts (sections / code blocks / table rows) before trusting it.
```

If the source project shipped a real snapshot tool, also scaffold a generic
`snapshot-api-docs`-style skill under `.claude/skills/` (mirror that skill's
SKILL.md, stripping the vendor docs URL and the Slate-HTML specifics).
