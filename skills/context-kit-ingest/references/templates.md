# Templates: Prior Session Ingestion

Copy-paste templates for the steps in [SKILL.md](../SKILL.md). Fill the `<...>`
placeholders. Keep ASCII-only content for universal compatibility, matching the kit
convention.

**Adapt the entity vocabulary.** These templates use `<ENTITY>` as a stand-in for the
kit's in-circle subject. Replace it with the term Step 0 resolved for *this* kit --
customer, client, account, stakeholder, vendor, project, or tenant -- and use the kit's
actual per-entity file path. Likewise replace `<TICKET>` with the kit's reference style
(Jira/ticket ID, PR, etc.) and `<OPERATOR>` with whoever did the work.

## Table of contents

1. [Session notes.md manifest (Step 3)](#1-session-notesmd-manifest-step-3)
2. [history.md entry (Step 4)](#2-historymd-entry-step-4)
3. [Lessons entry (Step 6)](#3-lessons-entry-step-6)
4. [Read-only verification sub-agent brief (Step 7)](#4-read-only-verification-sub-agent-brief-step-7)

---

## 1. Session notes.md manifest (Step 3)

Write this to `docs/sessions/<YYYY-MM-DD>-<slug>/notes.md`. Date = when the work was
done. List every asset you copied into the directory.

```markdown
# Session: <YYYY-MM-DD> <slug>

**Date:** YYYY-MM-DD
**<Entity-term>:** <ENTITY>
**Ticket:** <TICKET>
**Operator:** <OPERATOR>
**Summary:** One sentence describing what this session produced.

## Assets

| File | Description |
|---|---|
| <filename> | <one-line description> |

## history.md reference

See docs/history.md entry: "## YYYY-MM-DD -- <title>"
```

---

## 2. history.md entry (Step 4)

**This is a fallback only.** The live `docs/history.md` is the source of truth for entry
format -- re-read it, read its "Entry shape" block, and mirror the most recent real
entry's fields. The live file's shape is often richer than the generic block below and
may have drifted from a change-management runbook; match what is actually on disk. Use
this template only when the file has no existing entry to copy. One entry per discrete
completed change. Use "none recorded" / "not recorded" where the source did not capture a
restore point or verification -- do not invent one.

Generic fallback shape:

```markdown
## YYYY-MM-DD -- <Short title>
**<Entity-term>:** <ENTITY> (<ENTITY_ID, if the kit records one>)
**Ticket:** <TICKET>
**What changed:** <one or two sentences>
**Why:** <reason>
**Restore point:** <file path, or "none recorded" if the source did not mention one>
**Verified by:** <what was checked, or "not recorded" if verification was not captured>
**Operator:** <OPERATOR>
**Ingested from:** prior session -- <source description>
```

Whatever shape you mirror, keep the **"Ingested from"** line -- it marks the entry as
backfilled rather than written live.

**Placement:** interleave by the date the work was done. `history.md` is newest-first,
so insert the entry between the entries that bracket the work date -- not at the top.
Then add a one-line summary row to the recent-changes table in `docs/status.md` in the
**same chronological position** (that table is newest-first as well, so an older
ingested session slots below the more recent rows).

---

## 3. Lessons entry (Step 6)

**Prepend** to the matching `docs/runbooks/<name>-lessons.md` (newest-first). If you
could not personally confirm the procedure, set the title to end with
"(Ingested -- unverified)".

```markdown
## YYYY-MM-DD -- <Short title of the lesson>
**Context:** <Entity, scenario, which runbook step triggered this>
**What was surprising:** <the gotcha or gap>
**Lesson and how to apply:** <the durable takeaway>
```

---

## 4. Read-only verification sub-agent brief (Step 7)

Spawn a read-only sub-agent with this brief. Fill in the kit root, entity, date, slug,
and title before sending. Review its return before marking the ingestion complete.

```
Task: read-only verification of a prior session ingestion into the context kit.
Kit root: <path to kit>
Entity (<entity-term>): <ENTITY>

Checks to run:
1. Does docs/sessions/<YYYY-MM-DD>-<slug>/notes.md exist and list the expected assets?
   (Skip if the session produced no assets -- a history.md entry alone is valid.)
2. Does docs/history.md contain the new entry for "<YYYY-MM-DD> -- <title>"?
   Confirm it includes the entity, ticket, what changed, operator, and the
   "Ingested from" fields.
3. Does the entity file (the kit's per-subject doc) reflect the state described in the
   history entry (no obviously stale section that contradicts the change)?
   (Skip if the kit has no per-entity directory.)
4. For each <name>-lessons.md updated: does the new entry appear at the top
   (newest-first)?

Constraints: READ ONLY. Make no changes. Return a pass/fail for each check with one
sentence of evidence per check.
```
