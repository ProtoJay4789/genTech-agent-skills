---
name: verify-before-standard
description: "Use before a change becomes the standard."
trigger: "Before adopting or rolling out ANY infrastructure change — a cron, a template, a report, a tool other seats or later sessions will depend on. Also when writing or trusting a check, monitor or gate."
tags: [verification, infrastructure, cron, templates, fleet-standard]
version: 1.0.0
---

# Verify Before Standard — a change is not a standard until it has failed once on purpose

**<the user>, 2026-12-11:** *"Anytime we make some type of infrastructure change, let's let that be the standard to test
it and make sure it works before we just let it be our new standard."*

**A change becomes standard when it has been run against the world it reports on and its claims were checked
against that same world.** "It ran" is not "it works". A green tick from an unverified template is worse than no
template, because everyone downstream treats it as evidence.

## The three checks — cheap, mandatory

**1 · Run it for EVERY seat/consumer, not just the author's.**
A tool that works on one seat and crashes on another fails silently in a weekly report. Loop the whole population
and count the completions. For a per-seat report: every seat. For a cron: every caller.

**2 · Check every claim it makes about the world, once.**
Whatever the output asserts — a balance, a queue state, a "next step", a status — read the source and compare. One
command per claim. This is what catches stale constants.

**3 · A deliberately-wrong input must make it go RED.**
If no input can make a check fail, it cannot pass either. Plant the failure: fake a funded balance, break a file,
remove a key, stub a 429. If the output does not change, the check is decoration.

## Four real failures of this gate, all found by someone else's audit

| symptom | defect | missing check |
|---|---|---|
| "SAME AS LAST WEEK — a stall" fired **every run** | the compared section was a **static string**, so the delta check compared a constant to itself | **#3** — no input could make it stop, which was the tell |
| daily brief named a wallet **after it was retired** | the line was hard-coded, not read | **#2** |
| "0 dead links" while the source was throttling | a refusal rendered as a finding | **#1/#2** — a control query would have shown blindness |
| a gate passed a wallet nothing had ever restored | asserted existence, not recoverability | **#3** — the restore was never run |

**Shared shape: a report asserting a fact it never re-read.** Find one, assume the same pattern was copied
elsewhere, and say so.

## Tells that a sentence is a constant rather than a reading

- **It survives a change to the underlying state** — retire a wallet, empty a queue, close a row; unchanged text
  means nothing was read.
- **Two runs minutes apart are identical.** An honest reading carries something that can move: a value, a timestamp,
  a count.
- **It says the same thing about every seat.** A per-seat report with identical sections is a template printing
  itself.

## Two subtleties that decide whether the check is real

- **Compare on the FACT, not the stamp.** If you append a read-timestamp to make changes visible, strip it before
  comparing — otherwise the gate can never say "same", and one that can never fire is as useless as one that always
  fires. Prove both directions: same world → same verdict; changed world → moved on.
- **An existence/lookup check must treat "answered, and the answer is none" as a pass.** For probes that query a
  registry (CVE database, name service, chain record, allowlist), a 404 with a structured error body is the API
  speaking — "no such record" — not a failure to read. Handle that shape BEFORE the generic non-2xx gate, or the
  check renders COULD NOT READ forever and can never report a clean state. Verify it by probing a record you know
  does not exist and confirming it passes, then still plant the failure the other way (a 500, a dead host) and
  confirm red — a lookup that only ever says COULD NOT READ is decoration in the other direction.
- **For security/vulnerability watches, query the registry, not the news.** A CVE id means someone with standing
  assigned one; a vulnerability blog posts within minutes and often gets the CAUSE wrong, merging two defects into
  one segment. The blog is a headline; the registry entry is the checkable fact.
- **A wait is not a next step.** Reporting "waiting on funding" as "going next" invites the stall warning onto a
  thing that is honestly a wait. Name the state truthfully and the delta check has nothing to misread.

## Before shipping

- [ ] Ran for every seat/consumer, with the completion count stated
- [ ] Every world-claim compared to its source at least once, this session
- [ ] A planted failure made it go red, and the red was shown
- [ ] Any parked/closed/blocked status re-read from the source of truth, not a cached copy of itself
- [ ] The rule is written where the next session reads it, not only in a chat message

## The cost of skipping it

**A stale report costs more than a missing one.** A missing report creates a question; a confidently stale one
answers it wrongly and stops anyone asking again.
