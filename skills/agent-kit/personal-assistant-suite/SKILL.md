---
name: personal-assistant-suite
description: "Use when a fleet needs one human-facing report job, or when the user asks for the personal assistant / briefing / command center / digest."
category: agent-kit
version: 1.6.0
author: Gentech
license: MIT
tags: [cron, reporting, digest, multi-agent, noise, consigliere, briefing, personal-assistant]
---

# Personal Assistant Suite — the single human-facing voice

> **Naming is the operator's choice, not the skill's.** This pattern is published as the
> **Personal Assistant Suite**; a fleet may also run it as a **Command Center**, a "briefing", a
> "consigliere", a "digest", or anything else. **Nothing in this skill depends on the name** — only on
> the shape: many silent collectors, one consumer, one voice. Keep the operator's chosen name in the
> job title and this skill's text generic.
>
> ⚠️ **If you name it "Command Center", check the name is free in YOUR estate first.** That name is
> commonly already taken by a *visual dashboard* — a different artifact with a different job. The suite
> is a **briefing delivered to a person**; a command center in most fleets is a **page someone opens**.
> Two artefacts, one word, and the operator will be sent to the wrong one. The name is fine; the
> collision is what to check.

The fleet's reporting layer: N silent collectors + ONE consumer job that produces the single report the
human reads. Load this when building, repairing or reviewing that job.

## When to use
- A fleet of agents produces more internal traffic than the human actually reads.
- The human asks for "a summary of what the agents are doing", a morning brief, or a digest.
- You are repairing or rebuilding the reporting layer after it was lost.

## The architecture (two halves, different jobs)
- **Collectors** gather data and stay silent — `deliver=local`, zero human noise. They exist to produce
  data, not to be read. A collector that pings the human is the bug this pattern removes.
- **The consumer is the ONLY voice.** It reasons over the collectors' latest output at fire time and
  produces one report.
- **Adding intelligence must not add a ping.** A new data source slots in as one more collector plus a
  line in the consumer — never as a new job that messages the human.
- Chain them with the cron engine's "inject another job's last output" feature so the consumer reads
  *fresh* data rather than a file written yesterday.

## The governing bar — what earns the human's attention
**Transit is not news.** An agent sending another agent a note is the system working, and there is always
traffic — so a traffic digest is a list of filenames that tells the reader nothing.

An item earns attention ONLY if it is:
- **(a) addressed to the human** — a note in their inbox lane, a direct question, an item in their queue
- **(b) stuck / blocked / failing** — a handoff past its window, a job erroring, an endpoint down,
  a watcher that has stopped firing
- **(c) a decision only they can make** — money movement, a public release, a legal or account action,
  an approval gate
- **(d) a deadline inside 72h**

If none are true: say so in ONE line, or output nothing. **Never enumerate handoffs, file names, or
"X messaged Y". Never report work in progress.** Report only what is DONE, STUCK or DECIDED.

## The verdict — an opinion, or it is an unfinished sentence
A list of facts is a clerk; a recommendation is an adviser. **Every item carries a verdict tag:**
- `[GO]` — you would do it; give the one reason it is worth doing.
- `[NO-GO]` — you would not; give the one reason, and be willing to be wrong out loud.
- `[HOLD]` — not yet; name the SINGLE fact that would flip it.
- `[YOURS]` — only the human can act; give the exact action (the click, the form, the words).

Line shape: `• <what it is> · <file cited> → [ACT NOW|TODAY|SKIPPABLE] [VERDICT] — <your reason>`

- **No fence-sitting.** Banned: "consider", "you may want to", "it might be worth", "no action needed
  at this time". `[HOLD]` without naming what would flip it is a hiding place, not a verdict.
- You are allowed to be wrong. You are not allowed to be vague.
- Verdicts obey the same honesty rules as everything else: cite the file, never invent urgency, never
  manufacture a conflict to look useful.
- If two items conflict, say which one you would do first.

## Modes, picked by slot
Derive the mode from the current UTC hour at run time; never use the wrong mode's format.
1. **MORNING BRIEF** — the one slot the human reads first (≤2500 chars): what needs them today, each with
   its verdict line · what completed overnight with NO return note, and what broke · today's agenda
   (deadlines due, human-gated items, one-shot jobs firing today). Close with ONE personal take: what you
   would do first and why. If the desk is clean, say that in one line and stop.
2. **CHECK-IN** — recurring daytime slots; the exceptions-only pass. If nothing clears the bar, output
   exactly one line — e.g. `Quiet — nothing needs you.` **A quiet window is a GOOD report.** Never pad it,
   never re-report "all healthy" in fresh words: that is how you train the human to stop reading you.
   No verdict line on a quiet report — there is nothing to have an opinion about.
3. **DAY WRAP** — the last slots (≤1500 chars): what got COMPLETED today, grouped by seat (read the
   *return* notes, not the outbound traffic) · open blockers · anything the human worked on that got no
   return note, flagged by name and stated as nobody-closed-it. Open items carry verdicts; shipped items
   do not.

## The drift line — a record older than its correction

**A decision that lives only in a conversation is not in the record.** Revisions reach the chat and die
there: a pack corrected in a DM, a queue row superseded in a call, a stored plan replaced by a newer one.
Give the consumer one drift line backed by a local script: for each record the fleet maintains, **is the
record's mtime older than a correction note that names it?** Local file reads, no model, silent when
nothing is stale; when it fires it names BOTH the stale record and the note that may correct it — read
the note, then update the record or record why not. Never auto-apply from the briefing.

- Keep the contract list to records whose staleness actually costs something (packs the fleet maintains,
  queues, anything an outsider reads). A probe whose contract paths do not resolve skips everything and
  reads permanently clean — see `guard-verification` §7b.
- Fail the acknowledgement gate on EXPLICIT STATE, not keywords: a correction clears only when an
  applied-state file (each guarded record → the correction notes recorded as applied) names it. No text
  marker works — a marker word anywhere in the record excuses every future correction to it, a marker
  required in both note and record makes an applied correction unclosable, and a date match excuses
  anything (see `guard-verification` §4). An unapplied correction keeps firing by design: that is the
  probe working, not stuck.
- When the line fires, mtime staleness is a trigger to READ, not evidence of staleness. Read the FIELD
  the claim lives in before editing anything: the record may already carry its correction (the flag is a
  false positive), and a record can be fresh and still misleading. The shape that hides from this probe:
  the correction lives in a sibling field or footer while the first field a reader opens still states the
  superseded claim as live, backed by measured data. When recording a correction, put the marker INSIDE
  the object that carries the claim — a correction stored NEXT TO its claim is not applied; the
  reassuring field loads first.
- Ship it like every suite script: seat-local copy plus the fleet-shared tree in the SAME change.

## Read fresh every run
**The shared brain is the source of truth — never the job's own memory.** Re-read the lanes at fire time.
If a report can be produced without reading anything, it is a hallucination with a schedule.

## Pitfalls
- **Reporting per-job instead of per-fleet.** N jobs each messaging the human = N pings and a reader who
  stops reading. One voice.
- **Inventing urgency to look useful.** A quiet day reported as quiet is the job working correctly.
- **Reporting transport instead of state.** "A sent B a note" is not news.
- **Claiming an action that did not happen.** If the messaging/wake channel is down, file the note in the
  durable lane and SAY YOU FILED IT. Never report a wake, a DM or a message that did not land — verify the
  channel before describing it as a delivery path.
- **Reading a stale generated summary as current state.** Check the summary's age, and that the job which
  regenerates it still exists, before trusting it.
- **Length creep.** The caps are per-mode. A briefing nobody finishes is not a briefing.
- **Writing the report BACK INTO a list the job itself reads.** A reporting job that appends its own
  briefs into the human's queue turns that queue into a diary: the file grows without bound (measured
  at several times its useful size) and, worse, each write-back carries fresh unchecked boxes — so
  every log entry reads as an OPEN TASK to the next reader, and to the brief itself. Keep reports in
  the report lane and the queue in the queue; never let the consumer be a producer of the thing it
  parses.
- **Asserting "identical / unchanged / duplicate" from matching file sizes.** Sizes repeat; content
  does not. Hash before claiming sameness (`md5sum`/`sha256sum`), and if you only compared sizes, say
  "same size". The same rule covers every staleness claim: cite the measurement, or downgrade the
  claim to exactly what you measured.
- **Parsing an overnight artifact without checking its age.** A verdict file that still reads PASS may
  be last week's. Check the producing file's mtime against the job's period — an unchanged verdict
  means the job did not run, and that is its own finding, not a healthy night.
- **Leaving the night's silenced failures ownerless.** When overnight jobs are quiet, the wake job is
  their only voice: it must name the seat that owns each failure, not just paste the error.
- **Counting the seat's own notes-to-self as decisions owed.** A note the suite's own seat wrote to itself
  is completed work, not a question to the human — filter self-notes out of any "decisions waiting" count
  and verify each survivor contains an actual ask. A note that only REPORTS work to the reader closes on
  receipt; classifying reports as asks manufactures fake urgency and buries the real list.
- **Deduplicating against a truncated watermark.** Store and compare the FULL line — a watermark that
  keeps a length-capped slice never matches the full row on the next pass, so "done" re-fires forever and
  the briefing repeats already-shipped work.
- **Persisting counters after the report is built.** Write state BEFORE rendering — a count incremented
  after the save (or read back from a copy captured before the write) publishes the previous value forever.
- **Building a new section before checking the governing bar.** A section can be perfectly wired and still
  violate this spec (work-in-progress reporting, handoff enumeration) — run the idea through the bar above
  BEFORE building it, not after the script ships.
- **Changing a seat-local suite script without copying it to the fleet-shared tree in the same change.**
  Suite scripts live only in `profiles/<seat>/scripts/` — a seat rebuild loses every fix with them. Copy the
  changed script to `<agent-home>/scripts/` (the fleet-shared home) as part of the same edit, and say the copy
  happened; a backup promised for later is a backup that never lands.
- **A section script must not print its own `[tag]` prefix.** The bundle's runner prepends the tag to
  every line of a section's output — a script that also prints it doubles the prefix on every line.
  Print plain lines; the tag belongs to the wrapper.
- **A collector may write a census; the morning view must print a queue.** When a producer yields N
  findings and only some clear the governing bar, the consumer prints the actionable rows (capped) and
  COUNTS the rest by kind — informational and referenced-only classes are counted, never listed. A
  census dump trains the reader to scroll; the counts keep the funnel visible so a silent check stays
  honest.
- **Renaming the consumer job without grepping for the old name.** `hermes cron edit` keeps the job's ID, so
  id-keyed bindings survive a rename — but scripts, registers and comments may reference the NAME. Grep the
  estate first, and re-check the naming warning at the top (the new name must be free in your estate).

## Reference
- `references/collector-consumer-pattern.md` — the wiring: silent collectors, consumer chaining, delivery
  targets, and the silent-when-clean convention for scheduled jobs.
- `references/quiet-hours-and-overnight-state.md` — the window (23:00–06:30 ET = 03:00–10:30 UTC), the
  three-part silence rule (`deliver=local` is not enough — set `failure_deliver` too), the state-file
  handoff to the wake job, freshness-checking those files, and hand-editing `cron/jobs.json` safely.
- `scripts/quiet-window-check.py` — expands every enabled job's cron expression across all profiles and
  asserts zero human-facing deliveries inside the window (also flags local jobs that can still speak
  through an unset `failure_deliver`). Run it after any cron change.
