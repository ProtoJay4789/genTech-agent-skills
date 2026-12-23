# The OUTPUT gate — refuse to DELIVER what you cannot trace

A truth layer that verifies INPUTS is half the idea. The other half verifies the OUTPUT before it is
delivered, because every failure this fleet has shipped looked like this: the job produced a plausible
report, the report was delivered, the reader discovered it was wrong.

**Implementations:** `profiles/gentech/scripts/cron-preflight.py` (the checks) and `cron-verify.sh` (the gate:
run → capture → preflight against cited sources → deliver the output, or deliver the FAILURE and quarantine
the output).

Six checks, each one a bug we actually shipped:

| check | what it refuses |
|---|---|
| SHAPE | empty output, a missing required section, placeholder text (`TODO`, `example.com`, `lorem`) |
| PROVENANCE | a number that appears in no cited source, carries no valid `LIVE` citation, and is not marked `UNVERIFIED`; a source that IS the deliverable (self-citation); a `LIVE` read older than its own stamp claims |
| FRESHNESS | an input older than its own declared budget (`--source path@hours`) |
| IDENTITY | a future date asserted as an OBSERVATION, or an invalid date — unless the contract DECLARES `future_date_ok` |
| NO-FIXTURE | sample/demo values left in a deliverable |
| SELF-TEST | the checks themselves must be provably able to fail (`--selftest`) |

## Three rules added after the gate shipped (each found by a seat, 2026-12-23)

- **A source that is the deliverable proves nothing.** Arthur declared the job's own previous output as a
  `--source` and PROVENANCE went green on the exact number it was meant to trace. Refuse a source that
  resolves to the output path, has identical content, or contains the whole deliverable verbatim. The
  containment test needs a floor (120 chars here) because a short output legitimately appears inside a real
  ledger — a gate that cries self-citation on a two-line brief is a gate that gets switched off.
- **A live read is a citation class, with obligations.** RPC/API numbers have no file behind them, and rule
  (b) cannot be satisfied for a wallet balance. `LIVE <method>@<age> <ISO stamp>` lets the job cite the
  read — but the stamp is the evidence, and a read older than the claim allows (default grace 1h) is STALE
  and fails. A citation without a timestamp fails. Judge it at the output's own write time (or `--as-of`)
  so a stored output can be re-audited: the stamp had to be true *when the job ran*, not when you re-read it.
- **Future-date exemption must be DECLARED.** `fomc-watch` and `upcoming` exist to assert dates that have
  not happened, and a calendar stamped "updated 2027-01-27" is correct, not confused about today. The
  contract declares it — `future_date_ok: true` for the whole job, or a list of line markers — and silence
  still fails. An exemption a job does not have to claim is just a hole.

## Rules the implementation paid for, in order of how much they cost

- **A checker that cries wolf is worse than none.** The first real run flagged 23 "untraced numbers" — date
  fragments, clock fragments, digits inside filenames. Mask structural tokens (ISO timestamps, dates, clock
  times, hashes, URLs, filenames, inline code, list markers) **before** scanning for claims, or every date
  stamp becomes a finding and the reader learns to skip the line.
- **A future date is not a defect by itself.** The brief was failed for `2026-12-22` and `2026-12-24` — both
  DEADLINES. Flag a future date only when the line claims an observation on it (`measured`, `lastUpdated`,
  `as of`, `synced`, `generated`). A queue is allowed to hold items dated later than today.
- **Give every source its own freshness budget** (`path@hours`). A ledger nobody edits daily is not stale at
  35 h; one global budget either hides real rot or nags about the ledger forever.
- **Strip the budget before anything opens the file.** Passing `path@168` straight to the reader makes the
  join `path@168`, which does not exist — so every number reads untraced while the file sits right there.
- **The gate must not hide the work.** On failure print the preflight block AND the first lines of the
  quarantined output with its path. A silent refusal is indistinguishable from a job that never ran.
- **The first real run should change the PRODUCT, not just the report.** Ours did: the brief printed
  `queue rows 157…163` with no file named, so a reader could not look them up. The fix was naming the ledger
  inside the brief — that is what the gate is for, and it is a better outcome than a green check.

## Wiring shape that worked

```bash
#!/bin/bash
# <job>-verified.sh — the job, but it must pass its own preflight before delivery
exec .../cron-verify.sh <slug> \
  --sources "/path/ledger.md@168,/path/queue.json@168,/path/state.json@3" \
  -- /usr/bin/env python3 .../<job>.py
```

Then point the cron's `--script` at that wrapper, not the raw job. `no-agent` mode delivers stdout, so the
wrapper's stdout IS the product: pass output when verified, print the failure when not.

## Before trusting a gate, run `--selftest`

Every check must be shown able to FAIL on a fixture. Ours runs 35 controls, and three of them caught genuine
false-positive classes (the date fragment storm, the future-deadline case, and the short-output/self-citation
floor) before the gate shipped. When you add a rule, add the fixture that proves it can say NO — two of the
35 exist only because a rule looked right and fired on honest output.

## Annotate-only sources — a stale HUMAN input must not silence the job (bq174)

A source whose content can only change when a person does work — an exam ledger, an answer sheet — is not
evidence about the job's health, so it belongs in a softer class:

```bash
cron-verify.sh edu-now \
  --sources          "<profile>/state/measures.json@2" \
  --annotate-sources "<vault>/…/edu/state/career-progress.json@168" \
  -- <job>
```

`--annotate-source path[@hours]` (repeatable) measures the same budget, prints `✅ ANNOTATE … annotate-only`
with the age and the word STALE when it is over, and receipts it in the run log with an `annotate:` prefix.
It never enters the failing set, so it cannot make a job exit 2. Reason: **a gate that withholds the daily
instruction because nobody studied hides the very reason to study.**

Three limits keep the soft class from becoming a hole:

- declared per path at the call site — no global "trust everything" switch;
- annotate paths still join the PROVENANCE corpus, so a number may trace to them but never to nothing;
- a path named in **both** classes is softened once and its line says `(also given as --source: annotate
  wins)` — the run log shows what was softened, and a stale duplicate cannot silently win.

**Every non-human source keeps hard freshness.** A measures file the job writes itself must still be fresh,
or the job failed to measure. Corollary that bit us: a card that renders an integer must **store** that
integer (`age_hours_rendered`), because `399.6` does not contain `400` — the annotation would red its own
provenance gate. Print nothing you did not persist.
