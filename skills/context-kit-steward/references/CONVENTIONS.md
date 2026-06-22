# Context Kit Conventions (the Charter)

**Charter-Version:** 1.0

> **Single source of truth** for the conventions every Context Kit skill must
> honor. Each kit skill carries its OWN embedded copy of the conventions it must
> honor (so it is self-contained and never depends on reading another skill's files
> at runtime); those copies are *governed* by this charter, not authored locally.
> When a convention changes, change it HERE first, bump `Charter-Version`, then run
> `context-kit-steward` to re-sync every skill's copy.
>
> ASCII-only for universal compatibility.

---

## Governance: how this charter stays in sync

This charter is the source of truth and is **owned by `context-kit-steward`**. The
embedded conventions copies inside individual skills are governed, not edited locally:

- To change a convention, edit THIS charter and bump `Charter-Version` -- never edit a
  convention inside an individual skill.
- Then run `context-kit-steward`, which re-generates each skill's governed block from
  the charter, re-stamps its version, and emits the updated skills as drop-ins.
- `context-kit-steward` is the single **writer-of-record** for conventions -- the same
  one-writer rule (Convention 3) applied to the skills themselves.

Each skill marks its embedded conventions with this provenance header, so the copy is
identifiable and its charter version is greppable:

```
> --- GOVERNED CONVENTIONS (source: context-kit-steward charter vX.Y) ---
> Do not edit here. Change the charter in context-kit-steward and re-run it to
> re-sync; local edits to this block will be overwritten on the next sync.
```

The steward detects drift by comparing each skill's stamped `vX.Y` against this
charter's `Charter-Version` -- a skill on an older version is out of sync -- exactly
as `context-kit-check` compares CLAUDE.md `Version` to the top changelog row.

---

## 0. What a "context kit" is

A context kit is a `CLAUDE.md` entry point plus a `docs/` tree that a fresh agent
loads to operate a project. Common layout (degrade gracefully when a part is
absent):

```
CLAUDE.md                 # entry point: role, standards ref, doc index, Version, Last Updated
docs/
  changelog.md            # CLAUDE.md revision table (newest first; top row = current Version)
  history.md              # durable narrative of completed work (chronological)
  status.md               # current state + open work queue (overwritten to reflect now)
  standards.md            # coding/operating standards (stack-appropriate)
  runbooks/*.md           # procedures, each paired with <name>-lessons.md
  sessions/<session-date>-<slug>/notes.md   # per-session notes, dated by conversation start
  reviews/  plans/  _reference/             # supporting trees (_ = read-only)
```

---

## 1. Dating: record the work-start date, never wall-clock "now"

Every date a kit skill writes -- session folder slugs, changelog rows, history
entries, task-file dates, `Last Updated` -- is the date the **work/conversation
STARTED**, not the moment the entry is written. A long session can cross midnight,
and a capture may run hours or days after the work.

- Resolve the date in this order: (1) the timestamp of the first message in the
  conversation; (2) an explicit date stated at the outset; (3) only as a last
  resort, the current date -- and flag it as the capture date, not a confirmed
  session-start date.
- Format every date `YYYY-MM-DD`. A date must never be in the future.
- `CLAUDE.md` and `status.md` carry a `Last Updated:` line.

*Encoded by:* capture, ingest, scaffold (seeds it into stubs). *Verified by:* check
(future-date plausibility).

## 2. Ordering: changelog newest-first, history chronological, insert in position

- `docs/changelog.md` and the `status.md` recent-changes table are **newest-first**.
- `docs/history.md` is **chronological** (oldest to newest).
- Insert each new row in its **correct date position**, not blindly at the top. A
  late capture whose work-date is older than the current top row slots into date
  order, not above a newer row.

*Encoded by:* capture, ingest. *Verified by:* check (changelog reverse-chronological
ordering).

## 3. Concurrency: safe edits when multiple sessions or agents share a kit

The collision-prone files are the shared index/durable files: `CLAUDE.md` (esp.
`Version`), `docs/changelog.md`, `docs/history.md`, `docs/status.md`. Session-owned
files (a new runbook, a dated `docs/sessions/<...>/`) are isolated and safe.

Before editing any shared index file:
1. **Re-read from disk immediately before editing** -- never write from a stale
   in-context copy.
2. **Minimal targeted insert, not a full-file rewrite** -- insert the single new
   row/line; preserve everything else byte-for-byte.
3. **Derive the new `Version` from the on-disk value + 1**, never from memory; add
   the changelog row for that number. If `Version` and the top changelog row already
   disagree, another session is mid-update -- pause and reconcile.
4. **One writer-of-record** when several sessions/agents are open: only one edits the
   shared index files; the others record work in their own `notes.md` and hand off.

*Encoded by:* capture, ingest, scaffold (seeds it). *Verified by:* check (Version vs
top changelog row).

## 4. Session folders: one per session, dated by work-start

A session's scratch assets live under `docs/sessions/<session-date>-<slug>/` with a
`notes.md` manifest. The date prefix is the work-start date (Rule 1); the slug is a
2-4 word kebab-case description. Per-session folders mean parallel sessions never
share a directory.

*Encoded by:* capture, ingest, scaffold. *Verified by:* check (each session dir has
notes.md; date prefix parses and is not future).

## 5. Entity vocabulary: discover the kit's term; never assume "tenant"

Kits organize durable work around a recurring **subject** -- the in-circle entity.
Different kits name it differently: customer, client, account, stakeholder, vendor,
project, property, or (in an MSP/M365 kit) tenant. A skill must **discover** which
term and which per-entity directory THIS kit uses (inspect `docs/` for
`customers/`, `clients/`, `accounts/`, `stakeholders/`, `tenants/`, etc., and read
`CLAUDE.md`) and mirror that exact term. Writing "tenant" into a "customer" kit
creates orphaned, confusing docs. If a kit has no per-entity directory, there is no
entity layer -- skip entity updates rather than inventing one.

*Encoded by:* ingest (Step 0). *Relevant to:* capture, scaffold.

## 6. Reference shared skills and sources; do not embed copies

A project-agnostic capability belongs installed once and **referenced**, not copied
into every kit (an embedded copy freezes and drifts). Specifically: a generated or
operating kit references the GLOBAL `context-kit-check` / `context-kit-capture` /
`context-kit-split` skills; it does not bundle them. The same DRY principle governs
this charter: conventions live here once and are cited, not restated.

*Encoded by:* scaffold. *Relevant to:* all.

## 7. Hygiene: no verbatim transcripts, no secrets, no leaked paths

- **Never store a verbatim transcript** -- distill to signal (what changed, what was
  found, what was produced, what was learned).
- **Never commit secrets** -- placeholders only; real values stay in a secret store
  or a `0600` file outside the repo. A secret seen in shared material is a rotation
  trigger.
- **No absolute mount/session paths** (e.g. `/sessions/...`, `/mnt/...`) in kit prose.
- Real domain identifiers (an M365 tenant GUID, an account number) may live in the
  entity file but never in runbooks, `CLAUDE.md`, or shared templates.

*Encoded by:* ingest, capture. *Verified by:* check (secret/hygiene scan,
mount-path leak scan).

## 8. Read-only convention: leading-underscore directories

Any directory whose name begins with `_` (e.g. `_reference/`) is read-only to
agents: read freely; never edit/rename/move/delete without explicit operator
authorization.

*Relevant to:* all. *Verified by:* check (read-only respect, by reading).

## 9. Skill-authoring constraints (for skills the suite writes or generates)

Any `SKILL.md` a kit skill produces or scaffolds must satisfy:
- The YAML `description` is **under 1024 characters** and contains **no angle
  brackets** -- a `<TOKEN>` reads as an XML tag and blocks "Save skill"/validation.
- Grep-friendly `<ANGLE_BRACKET>` placeholders are fine in body text and templates,
  but must be substituted out of any final YAML `description`.
- ASCII-only content.

*Encoded by:* scaffold (agent-smoke and other generated SKILL.md). *Relevant to:*
this skill and any skill-generating skill.

## 10. Deletion: never `rm`; move to Trash

On a Mac, move files to the Trash (e.g. via the trash tool / `osascript`), never
`rm`. On a remote host with no Trash, remove only after confirming a backup exists.

*Relevant to:* all (rollback steps especially).

---

## Conformance matrix (what the steward audits)

| Convention | capture | check | ingest | scaffold | split |
|---|---|---|---|---|---|
| 1 Work-start dating | encodes | verifies | encodes | seeds | n/a |
| 2 Ordering | encodes | verifies | encodes | seeds | preserves |
| 3 Concurrency | encodes | verifies | encodes | seeds | follows |
| 4 Session folders | encodes | verifies | encodes | seeds | n/a |
| 5 Entity vocabulary | aware | n/a | encodes | aware | n/a |
| 6 Reference-don't-embed | follows | n/a | follows | encodes | n/a |
| 7 Hygiene | encodes | verifies | encodes | follows | preserves |
| 8 Read-only `_` dirs | follows | verifies | follows | seeds | respects |
| 9 Skill-authoring limits | n/a | n/a | n/a | encodes | n/a |
| 10 No rm / Trash | follows | follows | follows | follows | follows |

"encodes" = the skill writes/teaches the rule; "verifies" = it checks it; "seeds" =
it bakes it into a generated kit; "follows/aware/respects/preserves" = it must not
violate it. The steward flags any cell where a skill's text contradicts this table.
