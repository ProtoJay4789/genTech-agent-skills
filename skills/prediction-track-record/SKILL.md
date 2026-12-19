---
name: prediction-track-record
description: "Use when an agent states a checkable claim or forecast."
version: 1.0.0
author: gentech
license: MIT
tags: [prediction, calibration, track-record, honesty, scoring, decisions]
trigger: "When an agent makes a claim about the future, a forecast, an estimate, or a 'this will work' statement that can be verified later — and when reviewing whether past calls were right."
metadata:
  hermes:
    tags: [prediction, calibration, track-record, honesty, scoring, decisions]
    related_skills: [claim-provenance, measured-claim-check, falsifiable-tests]
---

# Prediction Track Record

## When to Use

- An agent states something that can later be checked: "demand is emerging", "this fix will hold", "that repo
  will merge it", "the file stays stale".
- A decision is made and nobody will ever learn whether it was right.
- Someone asks *are we getting better at this?* — which is unanswerable without a scoreboard.
- A claim is about to be quoted as fact and its confidence has never been written down.

## Why it matters more than it sounds

**A fleet that records what it DECIDED and never what HAPPENED cannot improve — it only accumulates confident
statements.** Wrong calls sit beside right ones, identical in the record, and the next agent inherits both as
if they were equally true.

The fix is a ledger with two verbs and two refusals.

## The tool

`<agent-home>/scripts/prediction-ledger.py` — SQLite at `<agent-home>/shared/prediction-ledger.db` (every seat reads
one file), JSON export into the vault at `10-Labs/analytics/prediction-track-record.json` so the brain carries
the record and sync stays safe. A binary DB inside a synced vault produces conflict blobs; the export is the
sync-safe half.

```bash
prediction-ledger.py record --seat gentech --domain x402 \
    --claim "A stranger will make one settled payment on a paid route" \
    --subject "/v1/gas/gas" --by 2026-11-23 --confidence 0.15 --evidence <note path>
prediction-ledger.py resolve <id> --hit|--miss|--void --note "how we checked"
prediction-ledger.py due          # past horizon, unresolved — the honesty list
prediction-ledger.py score        # per seat/domain: hit, miss, open, rate
prediction-ledger.py calibrate    # does stated confidence predict accuracy?
```

## The two refusals — non-negotiable, they are the whole design

1. **No future horizon, no claim.** `--by` must be a date in the future. A claim with no horizon can never be
   scored, so it is not a prediction — it is an opinion wearing one.
2. **No evidence, no resolution.** `--note` must say HOW the outcome was checked (a measurement, a file, a tx).
   A hit claimed from memory is how a track record becomes fiction.

**And a third, discovered by breaking it — a horizon in the future is not an outcome.** The first version let a
claim be resolved `--hit` a week before its date, which makes the tool an instrument for manufacturing a track
record. Refuse any resolution whose horizon has not arrived unless an explicit `--early` flag is passed, and
make that flag demand the reason in the same note. When the mistake happens, **reopen the record with the
correction written into `outcome_note`** — history carries the error rather than being quietly cleaned.

## A falsifier must be able to FAIL — and must be able to fail for the right reason

A falsifier is a claim too, and it can be badly specified in a way that never shows up in the ledger because it
"resolves" cleanly. **The defect is a threshold that sits inside the noise band**, so it fires on ordinary price
movement and the operator learns nothing except that the analyst is nervous.

**Measured shape:** a call said *"if price holds $162 through the print and guidance rises, the re-rating read is
wrong."* Price on the day was **$162.85** — a **0.5%** bar, on an asset whose **daily range was 4.4%**. It "fired"
on a 3.8% move that changed nothing about the thesis, and read in the record as a wrong call.

Two rules follow, and they bind before the claim is written:

1. **Express the required move as a percentage and compare it to the asset's own recent daily range.** If the
   falsifier needs less movement than the thing routinely does in a session, it is noise wearing a test's clothes.
   A usable bar is **outside the noise band and inside the thesis** — big enough that clearing it means something
   changed, tight enough that the thesis genuinely predicts it will not be cleared.
2. **A LEVEL IS NOT A TRIGGER — add a duration and a condition.** "Holds above X" is satisfied by a wick. Require
   *sustained* ("closes above X for N sessions") or pair it with the fact that would have to change alongside it
   (guidance, funding, structure). One touch resolves nothing.

**And when a falsifier fires trivially, that is a finding about the falsifier, not the thesis.** Say which. Re-specify
it in the same breath as reporting the outcome, and do not declare the original read wrong on a technicality — the
honest note reads *"the bar I set tested nothing; here is the bar that would have"*. **Score the re-specified claim
from its own date**, so the correction is visible in the record rather than absorbed into the old row.

## Wiring, so the ledger is not another drawer

- **Surface overdue claims in the daily voice.** `brain-health.py` carries a `predictions past horizon` check; a
  prediction that passes its date in silence teaches the fleet nothing.
- **Report the scoreboard per seat AND per domain.** A single fleet-wide hit rate hides that one lane has never
  been right.
- **Calibration is the real test.** Bucket resolved claims by stated confidence and print actual accuracy beside
  it. If a 0.9 bucket hits 55% of the time, the number is decoration — say so instead of quoting it.
- **Refuse to compute calibration on fewer than ~5 resolved claims.** Printing a percentage from two data points
  is the same lie as printing a KNOWN count from an absent measurement.
- **Patterns get their own table** (`pattern-add` / `patterns`) with support and contradiction counts — that is
  how "what have we learned that is reusable" stops being prose.

## Recording rules that keep the ledger honest

- **One claim per row, one subject.** "Demand is low and the free tier is the cause" is two claims; only one of
  them is checkable.
- **Record the claim at the moment it is made**, not after the outcome is known. A ledger written backwards is
  a highlight reel.
- **`void` is a real outcome** — withdrawn, made irrelevant, or overtaken. Use it instead of leaving a claim
  open forever; an unresolved ledger rots the same way an unclosed note does.
- **A confidence you would not bet on is not a confidence.** 0.15 is an honest number for "someone will pay";
  0.8 for "this file stays stale" is the kind of claim that makes calibration possible.
- **Never resolve a claim on the strength of another agent's summary.** Re-measure, and name the command in the
  note.

### An expired claim gets resolved by MEASUREMENT — and an unprovable hit is a MISS

**A claim whose horizon has passed and is still `open` is a worse defect than a wrong call**, because it makes
the scoreboard's denominator a lie: the fleet looks like it never misses while nothing is being scored at all.
**Two predictions and zero ever resolved is not a track record; it is a note of what we hoped.**

- **Measure the claim as it is worded, today, and score that.** Do not re-derive a nearby claim that happens to
  be true — "the file is stale" and "the file was written recently" are different assertions about different
  moments.
- **Where the instrument cannot prove the state AT the horizon, score MISS and say why.** Measured: a claim that
a file would still be >7 days old on a past date, checked after the file had been rewritten. `mtime` shows only
the latest write, so it cannot prove the state on that date — the claim is therefore undischarged, not
  vindicated. **Recorded `miss` with the measurement and the reason**, never a backdated `hit`; a ledger that
  guesses is worth less than one that reports a miss.
- **Backing up the DB before the first-ever resolution is part of the job** (`cp prediction-ledger.db
  <backups>/prediction-ledger-before-<date>.db`) — the first write to a long-untouched table is the one you
  cannot undo from memory.
- **Print the whole table after resolving** so the change is visible: an id, a status and a horizon per row is
  enough for the next reader to see the ledger moved.

## Why this beats prose

A note can say "we think demand is emerging" for a year. A ledger row says: this claim, by this date, at this
confidence, and here is what happened. **The second one can be wrong in public, which is the only way the fleet
learns which of its instincts to trust.**
