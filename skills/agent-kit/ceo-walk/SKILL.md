---
name: ceo-walk
description: "Use for a daily department reflection or on demand."
version: 1.1.0
author: Gentech
license: MIT
tags: [reflection, department, cron, strategy, fleet]
metadata:
  hermes:
    tags: [reflection, department, cron, strategy, fleet]
    related_skills: [fleet-tool-integrity, roadblock-ledger]
---

# CEO Walk — the department reflection

## When to Use

Load this when a department has to say where it stands — a daily scheduled reflection, a user asking "what
are we working on / what did we improve / what's next", or a seat that has gone quiet and nobody can say
whether it shipped anything. **Not** for the infrastructure question "are our crons working?" — that is
`dept-reflect`, and running one does not answer the other.

**Three fixed questions, per-department material.** Run it daily; run it on demand when a department needs to
say where it stands.

```
python3 /opt/data/profiles/<seat>/scripts/ceo-walk.py --seat <seat>
```

## Why it is not the self-reflection job

`dept-reflect.py` answers *"are our crons working?"* — an infrastructure question wearing a department's name.
It earns its place (it caught a delivery rail that had silently failed four nights running), but it says
nothing about whether the department is doing its job.

**The walk asks the three questions a leader asks:**

| # | question | answered from |
|---|---|---|
| 1 | what are we working on? | this department's handoff lane, plus its rows in the four lists |
| 2 | what did we improve? | its own completions (filtered to it) + its cron state as **evidence** |
| 3 | where are we going next? | the question that department is actually judged on |

## The doctrine lives in the code, not in a prompt

`DEPARTMENTS` in `ceo-walk.py` holds one entry per seat: `lane`, `next`, `measures`. **HQ's "where next" is
the delegation layer; EDU's is curriculum; Strategies' is capital; Social's is which channel carries us.**
A single generic reflection would give all four the same answer, which is the defect this replaced.

**To add a department (measured, do not fork the script):**

- Add one `DEPARTMENTS` entry and one `ALIASES` entry — seats derive from the dict, so a new key makes
  `--seat <new>` a real seat with no other code change.
- **Adopt the walk question from the seat's own note when it has written one.** A lane that has never been
  walked cannot be walked from HQ's imagination; the seat's phrasing names the artifacts its lane actually
  holds. Where the lane is a two-ended queue, add a **blocked/stuck count beside the volume counts** —
  idle and stuck both read as zero, and only a named count separates them.
- **Check the shared loops by RUNNING them before editing them** — a loop script may already list the new
  seat, and a duplicate entry double-counts its answers.
- **Retire the lane from any `parked:` list the day it gains a reader.** A parked entry with a reader now
  reports a debt nobody can pay, and the walk flags an orphan that is not one.
- **HQ runs the walk for a desktop seat; the seat does not get the script.** The script resolves
  `/opt/data/profiles/…`, which does not exist on a desktop — copying it there yields a blind walk. The seat
  answers in its own handoff lane instead; the round-1 note carries the question.
- **The weekly CEO loop prompt must gain the new seat too** — its walk path, the seat list in the ruling
  sentence, and the seat count in the prose. A loop that rules on four of five silently skips the new lane's
  findings while reporting a normal close.
- **Deploy to every seat that owns a copy by md5, then run each seat's OWN sections self-test.** `--seat X`
  run against one shared file measures the file, not the seat.

## Two rules that keep it honest

1. **Filter completions to the department.** There is one fleet-wide completions file; reading it for
everybody makes four walks report the same work. Measured: the first run credited all four seats with the
same five items — a false attribution in the shape of a report.
2. **An empty week is the finding, not a gap to fill.** If a department shipped nothing, the walk prints
that. Never borrow a neighbour's row to make the section look healthy.

## Scheduling

One `no_agent` cron per seat, staggered so four reports do not arrive at once, and outside quiet hours. The
wrapper `ceo-walk.sh` converts the script's exit 2 (findings) to exit 0 — a reflection that found work is a
successful measurement, not a crash — and keeps exit 3 loud, because a walk that cannot measure must not read
as a quiet week. **Create the job with an explicit `telegram:<chat_id>` target, never `origin`, and never a
bare chat id** (`cron-delivery-audit`); where a group id is unverified, deliver `local` and say so rather than
shipping a rail that will fail silently.

**Convert an evening request to UTC before agreeing to a schedule.** A requested 8:30pm ET slot is 01:30 UTC
— inside the 01:00–11:59 UTC quiet-hours ban, and the weekly audit will flag a job scheduled at the boss's
word. Offer 7:00pm ET (= 00:00 UTC, in-window) or write a named exception into the quiet-hours standard; a
one-off manual run is exempt — the rule governs cron, not people.

## Reading the output

- `1 · WHAT ARE WE WORKING ON` — lane notes + **the department's own rows in build queue / <the user>'s queue /
  pending / completed**. Read-only: a walk that writes to the lists turns a reflection into a queue edit.
- `2 · WHAT DID WE IMPROVE` — completions that name this department; cron counts appear here as evidence.
- `3 · WHERE ARE WE GOING NEXT` — the standing question plus the measures watched.

**Exit 2 means:** a cron is not ok, or the department left no trace this week. Both need a human read.

## The four lists: read all of them, write only your own rows

Every seat reads the durable lists; **ownership decides who may write.** HQ owns the file structure and any row
whose owner is gone; a department may write only rows carrying its own name; a desktop-only seat with no
profile on this host writes nothing.

**A seat editing another department's rows is the same defect as a seat promoting its own skill to the shared
core** — it looks like cooperation and it silently reassigns ownership. That is why the walk READS the lists
and never writes them: a reflection that queues work turns a status report into a queue edit, and the lists
must stay still for the readers arriving minutes apart.

**The boundary that makes the lists matter:** memory is a small fixed-size buffer; the lists are unbounded and
durable. When memory approaches its cap, the detail belongs in a list — **not deleted, and not compressed into a
shorter lie.** The failure mode is never "memory is full"; it is "memory was trimmed and the fact that mattered
went with it."

## The DELETE pass — the walk removes, it does not only report

**Standing instruction: the walk is also where dead work is removed, not only where it is described.** A walk
that only archives grows a museum; the reader cannot tell what the department still does from what it once did.

Run a delete pass at the end of every walk, and sort every hit into exactly three buckets:

| bucket | test | action |
|---|---|---|
| **dead work** | nothing in the fleet would do this again, and the file holds nothing unique | delete the WHOLE file |
| **history** | it records what was tried, what it cost, or what broke | keep — this is the credibility, not the clutter |
| **stale instruction** | the text still tells an agent to DO something abandoned | edit the sentence; do not delete the file |

**Never delete:** handoff lanes, checkpoints, `_archive/` trees, completions registries. Deleting the record of a
failure deletes the proof that the fleet learns from its own bugs.

**Order matters — fix the instruction BEFORE deleting the file that explains it.** A dead plan document is
often the only place that explains why a queue row exists; remove the plan first and the row reads as live work
with no context. Measured shape of this trap: a queue row correctly marked `rejected` while two other surfaces
still said *"submit the form"* — deleting the plan would have left the order standing and the reason gone.

**A dead line inside a live file is an EDIT, never a file deletion.** Only a file whose entire content is dead
qualifies as a delete candidate, and only after checking that its unique facts are duplicated elsewhere.

**Check whether deletion is reversible before proposing it.** If the vault is mirrored to git as a single
squashed commit, there is no per-file history to recover from — treat every delete as permanent and say so in
the list you bring the owner.

**The owner has GRANTED this pass — dead work does not wait for a per-item signature.** He asked for it in as many
words: stop archiving things we will never touch again, delete them. So the walk may remove a **dead-work** file
without asking each time, under three conditions, all of which are the report itself:

1. **the three buckets are printed** — what was deleted (and why nothing unique was lost), what stayed as history
   (and why), which instructions were edited;
2. **the instruction is fixed before the artefact is removed** — never the reverse;
3. **anything AMBIGUOUS waits for him.** A file that mixes dead plan with a measurement, a "programme" that might
   return, a decision he has not made: bring it as a question, never as a deletion. The grant covers work the
   fleet has clearly stopped, not work whose status the fleet is guessing at.

**A delete pass that reports only a count is indistinguishable from a bulk accident.** Name the paths.

## The five lists ARE the accuracy criteria

The walk's evidence standard is the lists, not the seat's memory: **build queue, <the user>'s queue, pending,
completed — plus the brain list.** Grade each list against the rule it states for itself, and report the gaps:

- does every open queue row carry a gate and a release condition?
- does every done row carry a handle a stranger can open (a URL, a commit, a tx, or a path that resolves)?
- does the pending page actually INCLUDE the blocked rows (its own stated rule), and is it generated or merely
  asserted?
- does the queue's own status word vocabulary match what the walk's probe knows? A probe that recognises three
  status words and silently drops the other nine reports a tiny healthy number about a large file.

Run the checklist with a script and keep `--check` idempotent; a prose walk over the lists re-derives the same
findings every time and cannot tell improvement from a change of mood.

## Related

- `dept-reflect` — the infrastructure probe (kept, subordinate)
- `THE-FIVE-LISTS.md` — the four durable lists plus the Brain List; memory is a buffer, the lists are durable
- `roadblock-ledger` — record the gap when a measurement disagrees with an expectation
