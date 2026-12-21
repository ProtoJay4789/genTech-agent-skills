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
| PROVENANCE | a number that appears in no cited source and is not marked `UNVERIFIED` |
| FRESHNESS | an input older than its own declared budget (`--source path@hours`) |
| IDENTITY | a future date asserted as an OBSERVATION, or an invalid date |
| NO-FIXTURE | sample/demo values left in a deliverable |
| SELF-TEST | the checks themselves must be provably able to fail (`--selftest`) |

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

Every check must be shown able to FAIL on a fixture. Ours runs 11 controls, and two of them caught genuine
false-positive classes (the date fragment storm, the future-deadline case) before the gate shipped.

## Field defects found by the seats within an hour of shipping (2026-12-21)

Three seats ran the gate against their own live jobs and returned four defects. All four were real, and each
one is now a rule rather than a fix:

- **`@6h` crashed the gate.** The usage string documented `path@hours`; the parser did `float("6h")`. **A format
  documented in your own help text is a promise — parse the thing you told people to type**, or every obedient
  user gets a false failure with a traceback in it. (strip a trailing `h`/`H`.)
- **A silent job could never pass.** A watch that is quiet until something happens is *correct behaviour*, and a
  gate that reds it converts the quietest job in the fleet into the noisiest. Silence is valid only when the job
  declares it (`"allow_silent": true`); without the declaration an empty output is still a failure.
- **Freshness was measured against wall clock, not the output's own time**, so replaying a week-old output
  reported its inputs as "162h old" when they were fresh when the job ran. **A gate that cannot be back-tested
  on a stored output cannot be audited.** Add `--as-of <ISO>`; judge a stored output at its own mtime.
- **Live reads (RPC/API) have no file behind the number, so provenance reds them — correctly.** Do not add an
  exemption: **make the job record its measurements to a file and cite that file.** "It came from the chain" is
  not a citation.

- **A masking rule that reaches across lines is a data-loss bug wearing a cleanup costume.** `[^`]*` matches
  newlines, so ONE stray backtick in a cited source swallowed everything to the next backtick — a 20k-char ledger
  collapsed to 5k and the number we were asked to trace vanished from the evidence, which then reddened the job
  for a number sitting verbatim in the file it cited. **Mask single-line spans only**, and add a control that
  plants a stray backtick and requires a later-line number to still trace.

- **The gate needs its own receipt.** The preflight report lived only on stdout, and a cron's stdout may be
  trimmed to a preview — so the evidence that a job WAS gated lived outside the gate, and the only receipt a
  reader could get was a hand-run second preflight. `cron-verify.sh` now appends one JSON line per invocation
  (`<backups>/cron-verify-runs.jsonl`: slug, exit, sources, output path, passed[], failed[]) **and** echoes the
  report to stderr. Same rule as any write path: **the receipt has to outlive the thing that printed it.**
