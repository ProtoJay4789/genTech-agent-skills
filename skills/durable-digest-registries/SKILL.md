---
name: durable-digest-registries
description: "Use when a digest must persist and track liveness."
version: "1.0.0"
category: ops
author: Hermes curator
license: MIT
tags: [cron, digest, registry, liveness, persistence, monitors]
metadata:
  hermes:
    tags:
      - cron
      - digest
      - registry
      - liveness
      - persistence
      - monitors
    related_skills:
      - proving-a-negative
      - record-ledger-integrity
      - cron-health-standard
---

# Durable digest registries

A recurring job that reports findings into a chat channel has two silent defects: **the findings expire
with the channel**, and **the job never tells you when a finding stopped being true**. This is the
procedure for turning such a digest into a registry that lives in the system of record and knows which of
its entries are still live.

## When to Use

- A cron job delivers a list of items (jobs, listings, prices, deals, leads) into a chat that auto-deletes,
  and the user asks to "keep track" of them.
- A monitor reports on things that can **expire, close, or sell out**, and never reports the expiry.
- Any recurring scan whose output a person acts on later, outside the window the message survives.

## 1. Put the registry in the system of record, not the channel

**Rule: the message is a notification; the file is the record.** Write a machine file plus a short human
README beside it that *defines the statuses*, so the next reader does not have to reverse-engineer them.

```
<domain>/<topic>/jobs.json     # one record per item, keyed by stable id
<domain>/<topic>/README.md     # what this is, and exactly what each status means
```

- **Stable key = hash of the identifying tuple** — `sha1(company|title|location)`, not the URL (URLs pick up
  tracking params and change) and never a row number (rows reorder).
- **Record the lifecycle, not just the current state:** `first_seen`, `last_seen_open`, `last_checked`,
  `status`, plus `closed_on` when it flips. A bare `status` cannot answer "how long was this live?"
- **Store the fields a person would need to act:** the link, the location, the score, and the one-line
  rationale that justified surfacing it. The rationale is the most expensive field to reconstruct and the
  cheapest to keep.

## 2. Three statuses, and one of them is `unknown`

| status | means | must NOT mean |
|---|---|---|
| `open` | the source answered *this run* and still lists it | that the user qualifies, or that it is a good fit |
| `closed` | a source that **answered** no longer lists it | that a source failed to answer |
| `unknown` | the source did not answer, so we did not verify | absent |

**The `unknown` state is the whole design.** Without it, a network blip is indistinguishable from an
item expiring — and the report then announces a death that did not happen.

## 3. Absence drives an action — so failure must be a distinct value at the SOURCE

**Rule: make the fetch distinguish "failed" from "empty" before any liveness logic exists.** A fetch
helper that returns `[]` on exception collapses the two cases at the only place that can still tell them
apart; everything downstream is then guessing.

```python
def fetch(...):
    try:
        ...
    except Exception:
        return None      # FAILED — not an empty source
    return None          # unrecognised shape is also unknown, never empty
```

- **Carry the answered set.** Track `ok_sources` / `failed_sources` alongside the results; a record whose
  source failed is `unknown`, never `closed`.
- **If every source fails, abort the run.** A scan that lost all its inputs and still prints "nothing new,
  and these ten are closed" is a false report with a confident shape.
- **Order the delivery by consequence:** closures first (a deadline that already passed), then new items,
  then the ranked rest. An expiry buried under a ranked list is not reported.

## 4. Ranked lists need a diversity cap

A "top ten" that is one source's pipeline repeated is not a list — it is one item in ten rows. **Cap per
source/company (two is a good default) and rank what remains.**

Also **flag the gates that silently disqualify**: student/new-grad pipelines, graduation-date requirements,
mandatory degrees, on-site-only, **and a language the user does not actually speak** — a language being
*learned* is not a language *spoken*, so a territory role requiring fluency must never ride on a course in
progress. That last one is easy to miss because the gate sits in the job title rather than the requirements
block. A gate is not a low score — it is a closed door, and scoring it low still puts it in front of the user.

## 4a. An eligibility flag must reach EVERY surface, and it means "no gate visible"

Once gates are detected, the natural next step is one computed flag — `qualify_now`, `no_gate`,
`apply_today` — so the digest can lead with what the user can act on today. Two rules make it trustworthy:

- **Write it into EVERY surface that publishes the item: the registry record, the machine-readable
  artifact, the human digest, and stdout.** These are four separate writers and they do not share a
  serializer. A flag present only in the JSON is invisible to the agent composing the digest *and* to the
  person reading the message; a flag present only in the printed line never reaches the registry the next
  run reads. **Enumerate the surfaces first, then update all of them in one change** — a flag in one place
  is a field nobody consumes, and it will look like the flag "didn't work" when the cause is placement.
- **Define it narrowly, and print the definition beside the flag every time it appears.** It means *no gate
  the scanner can SEE* — never *qualified*. Those are different claims, and conflating them is how a user
  spends a day on a role that screens them out on a line the scanner could not read. The narrow bound is
  the honest part; say it in the output, not only in the code comment.
- **Rank the flag, do not merely label it.** The gate penalties should already sort a gate-free item above a
  gated one at equal fit — verify that holds before adding a second sort on the flag, which would silently
  discard the score's other work.
- **Adding a title family to the detection is a claim about fit, so measure what it catches.** A new family
  will surface roles nobody expected, including ones carrying a different gate — that is the widening
  working, not failing. Read the flagged roles before shipping the change and report what the new family
  actually matched.

## 5. Falsify the closure path — do not assume it

**Never ship a liveness check you have not seen fire.** Inject a record that is genuinely absent **on a
source that answered**, run the job, and confirm: it is reported as closed, and its status flips with a
`closed_on` date. Then remove the test record.

- Additionally confirm an unreachable source produces `unknown` and **no** closure.
- A liveness check that has only ever returned "all open" has not been tested — it has been idle.

## 6. A counting register must be DERIVED, not accumulated

Any register that counts occurrences across runs ("times seen", "recurrence", "alerts fired") inflates the
moment the job can run more than once, because the natural implementation adds this run's count to the stored
total. Two runs in one day dress three findings up as six, and a doubled number is indistinguishable from a trend.

- **Store a dated ledger of per-run counts and recompute every total from it** — `{day: {key: n}}`, then sum.
  A total is a query, never a counter. **Prove it by running the job twice with no state change and asserting
  the printed total is identical**; that one test is the whole class.
- **`first_seen` comes from the ledger too** — the earliest day the key appears, not the day the code first wrote
  it, or a re-derived row resets its own history.
- **A manual test run writes real rows.** Point the register at a scratch path before hand-running a job whose
  output is a durable file, or the test becomes the newest evidence.

**When the registry is consumed by a SECOND job** (a classifier, trends pass, or scorer over the findings), that
consumer's contract has its own rules — an unconditional dump instead of an opt-in flag, and a fallback bucket
that must never be reported as a finding. They live in `cron-improvement-audit` § *the register of what the job
could NOT match*; read them there rather than re-deriving them here.

## Pitfalls

- **An off-schedule manual run consumes the dedup state and starves the scheduled run.** The `seen` /
  `new` file is written by *every* run, so firing the job by hand to test a change marks today's items as
  already-announced — and the next SCHEDULED run then reports fewer new items, which reads exactly like a
  quiet week. **Back up the dedup file before any manual run, and decide deliberately whether to restore
  it**; do not discover the loss in the next digest. The registry itself is safe to advance (its
  `first_seen` is preserved on re-add), so the dedup file is the one that needs the decision.
- **Editing the prompt and the script are two separate changes, and one landing is not both.** A scheduled
  job's behaviour is the script's output *plus* its prompt's instructions about that output. Adding a field
  to the script does nothing if the prompt never mentions it; updating the prompt alone invents a field that
  does not exist. After either edit, **read the job back and probe for the new section** rather than
  trusting the update call's success.
- **A computed field's absence is silent.** A registry record written before the flag existed simply has no
  key — and a consumer reading `record['qualify_now']` gets a `KeyError`, while one reading
  `record.get('qualify_now')` gets `False`, which is indistinguishable from *gated*. Use a three-state
  read (present-true / present-false / absent) or re-derive on load, and never let a missing field read as
  a negative verdict.
- **A failed fetch rendered as an empty source.** The single highest-cost defect here: it turns a transient
  outage into a permanent-looking verdict, and the user acts on it.
- **A silence gate outliving the cadence.** "Stay quiet unless something is new (or it's Monday)" is calibrated
  to a daily run; move the job to weekly and every run *is* the recap, so the gate delivers silence for a
  week at a time. Re-derive the gate from the new cadence — usually by removing it.
- **A registry keyed by URL or row index.** Both change; the same item then appears twice or reopens itself.
- **Recording only `status`.** Without `first_seen` / `last_seen_open` the registry cannot say how long
  something was live or how stale the last check was.
- **Letting an unreachable source read as "all clear".** Silence from a broken source is not good news;
  surface the failed sources explicitly in the digest.
- **Announcing `open` as if it meant qualified.** Openness is a fact about the source; fit is a separate,
  fallible judgment, and conflating them is how a user wastes an application.

## Related

- `proving-a-negative` — the general doctrine for absence claims and unreadable populations.
- `record-ledger-integrity` — keeping a long-lived list's numbering and entries honest.
- `cron-health-standard` — whether the job is *running*, as distinct from whether its findings are true.
