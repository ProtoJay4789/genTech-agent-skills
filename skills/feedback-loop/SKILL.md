---
name: feedback-loop
version: 1.1.0
author: Gentech
license: MIT
description: "Use when anyone outside replies, reviews or mentions us."
---

# The feedback loop — anyone talking to us

**<the user>, 2026-12-10:** *"The same way we set up the CEO loop, we also want to set up a feedback loop, whether
that's from our GitHub or … if we start setting up our contact us or about us page. Feedback is good info."*

**The CEO loop asks whether WE are working. This asks whether anyone is TALKING TO US.** Two different questions,
and the second one has silently gone unanswered twice in one week:

- A maintainer's review of our PR sat **unread for 20 days** (2026-11-20 → 2026-12-10).
- A GenLayer maintainer's reply was found only when <the user> asked *"did you check the inbox?"* — a manual sweep.

Both were found **by luck**. That is the failure this loop exists to remove.

## When to Use

- **A stranger may have answered us** — a PR review, an issue reply, a mention, a support mail, a contact-form
  message — and nobody has read it.
- **You are about to claim "nobody replied"** — run the loop first; 'no reply' and 'no reply I looked for' are
  different claims.
- **A new surface goes live** (contact page, support address, community channel) and needs a watchdog from day one.

## Cadence is a measured number, not a habit

**Twice a day was wrong and <the user> said so.** The argument that settles it is a rate: we have **6 threads in total** that
an outsider ever commented on, i.e. roughly **one feedback event every 6–14 days**. At fourteen runs a week, the job's
expected useful output is **about one message a month** — 97% of runs are silence, which is noise with extra steps.

- **Weekly** (`0 14 * * 1`): 52 runs a year against ~30 events. Tight enough that nothing sits a month, loose enough
  that silence means something.
- **Change it when the RATE changes, not when the feeling does.** If we publish more and threads multiply, revisit; until
  then a faster schedule buys nothing but noise.
- **Review effectiveness monthly:** if the loop fires zero times *and* the manual sweep finds unanswered threads, the job
  is broken. If it fires more than ~3 times a month, fold it into the CEO walk instead of running it separately.

## The loop closes on a DEFECT CORPUS, not just a reply

**<the user>, 2026-12-10:** *"We should close the loop by also feeding this as also a line for bugs to also look out for. So we
fix ourselves and then we turn around and help others."*

| piece | where |
|---|---|
| the corpus | `10-Labs/x402-gateway/BUGS/` — one file per defect we measured, `README.md` holds the format + seed table |
| the matcher | `surface_known_bugs()` in `feedback-loop.py` — reads the corpus, tags each outside report with `known_bug: <id>` |
| the payoff | a report matching a known defect is replied to **from our own measurement**, not from a guess |

**The entry rules that make it worth reading** (full version in the corpus README): every entry needs
`look-out-for` written for a stranger in two lines, and `proof` that is a file/tx/measurement anchor — *"we fixed this in
March" is an anecdote until something checkable sits under it.*

**Measured, 2026-12-10:** the corpus's first real match was our OWN bug — a maintainer's review of a July submission
where the "settlement proof" was `sha256(sender_key:pay_to:amount:nonce)`. Every factual claim in his review checked out.
**A reviewed-and-corrected defect is the most credible thing we can hand anyone**; a reviewed-and-ignored one is a
liability that sat unanswered for 34 days.

**The match must stay conservative.** A false match sends a stranger our fix for a problem they do not have, which is
worse than admitting we do not recognise the report. Non-matches print `known_bug: none` — absence is information.

## Three rules that each cost a full cycle to learn

**1. A TEST THAT IMPORTS IS NOT A TEST THAT RUNS.** Fifteen review rounds passed on the MODULE while the FILE could
not execute at all: a rewrite dropped `if __name__ == "__main__":`, every selftest imported the module and called
`main()`, and cron — which *executes* it — got exit 0, no output, no state, twice in a row. The loop looked healthy
and was doing nothing.

- Every cron/CLI script needs a selftest that **executes the file as a subprocess** and asserts it produced output:
  no `importlib`, no calling `main()` directly.
- Add the same check for the guard itself (`"__main__" in src`, `sys.exit(main())` in src) — a one-line assertion
  that catches the exact rewrite that caused this.

**2. A WATERMARK MAY NEVER ADVANCE WITH AN EMPTY RECORD.** `last_run` was committed alongside `seen: []`, which marks
every item in the world as already handled — permanent confident silence, the worst state this class of job can
reach. Two earlier drafts of the guard both allowed it (`bool(new) or _since is not None` is true on a first run
because `_since` has a floor). The only formulation that cannot be satisfied vacuously is the invariant itself:
`_advance = complete and not blind and bool(seen_clean)`, asserted at every commit site, with a selftest that fails
on `last_run` set + `seen` empty (unless a `baseline: true` marker says the scan was complete).

**3. A MATCHER THAT SCORES ON TOPIC VENDORS A CONFIDENT WRONG ANSWER.** Two generic terms attributed **74 of 199**
threads to one defect entry — including threads about vector formats and HTTP headers. A stranger sent our fix for
a problem they did not have. The rule that held: **three distinctive terms AND the entry's own `shape:` phrase AND
an absence vocabulary** (per-entry, with a documented default). Result: 2 of 199, and the known-positive still caught.

- Require the failure SHAPE, not the topic vocabulary.
- Validate the corpus at load time: an entry with no `shape:` or fewer than three terms **can never fire**, so it is a
  corpus defect — say so out loud instead of printing `known_bug: none` on every run for months.
- Tune against a real corpus with a known positive and a known negative before trusting either number.

## Report UNADDRESSED, not unseen

**A per-run delta drops an item after one report, so a comment we never answered leaves the report forever.** "Seen" is
not "answered". The test is **did we reply after they did** — measured on 2026-12-10 that rule surfaced four threads that
had sat unanswered for 12–44 days, including a maintainer saying our entry was ON HOLD.

A first run must also **print the backlog**, not just a count: a "baseline recorded" line hides exactly the thing the
loop exists to find.

## The mechanism (built, running)

| | |
|---|---|
| script | `~/.hermes/profiles/gentech/scripts/feedback-loop.py` |
| wrapper | `feedback-loop.sh` (what cron calls) |
| job | `4944b9c370ec` · **`0 14 * * 1`** (Mondays 14:00 UTC) · delivers to origin (HQ) |
| state | `profiles/gentech/state/feedback-loop.json` — `seen[]` ids + `last_run` |
| exit | **0** reported (delivered) **or** quiet (`[SILENT]` printed) · **2** a surface or the state could not be read |

**The runner's exit contract is not a shell's — measured, 2026-12-10.** This scheduler DELIVERS stdout on exit 0 and
calls **any** non-zero exit a *"Script Error"*, printing the finding inside a failure banner. The loop originally
exited **3** for "found something" — semantically right for a shell, catastrophic here: every successful report read
as a crash, on two consecutive runs, and the 14 real findings were buried under `## Script Error`.

- report → **0** (stdout is delivered)
- nothing new → print the literal **`[SILENT]`** → **0**
- blind (surface or state unreliable) → **2**

**Never restore a shell-semantic exit code for a cron script.** Check what the runner does with non-zero before
choosing one — this cost a full verification cycle and made correct output look like a total failure.

## Five rules, each from a measured failure

1. **Watermark, not unread.** GitHub's `unread` flag is a UI concept this seat has already cleared. Measured
   2026-12-10: `notifications?all=false` returned **0** while four threads had moved. Read the **threads**, not the
   notification list.
2. **Report the delta against a stated timestamp.** "3 new" means nothing without "since <ts>".
3. **Silent when nothing is new** — same contract as every other watcher (see `silence-gated-monitors`).
4. **A blocked surface is REPORTED, never quiet.** A 401/403 that reads as "no feedback" is the false-green this
   fleet keeps fixing. Each surface carries `ok | unreadable | unauthorised`.
5. **First run prints a BASELINE line** so the watermark is visible instead of implied.

## Filter what is not feedback

Skip **our own comments** and **bot accounts** (`*[bot]`, `carsonbot402`, `vercel[bot]`). *(Careful: an automated
reviewer run by a human — `PhilBot402` — is still a human's judgement and IS feedback; it is not a `[bot]`.)*

## Verified, not asserted (2026-12-10)

| test | result |
|---|---|
| first run, fresh record | delivered **7,702 B · 14 URLs · `seen: 14`**, scheduler said `succeeded` |
| second run, nothing new | delivered **`[SILENT]`** and nothing else — job `succeeded` |
| drop one id from `seen[]` | that one reported |
| force a surface to `unauthorised` | exit 2, `⚠️ FEEDBACK SURFACE UNREADABLE — this is NOT 'no feedback'` |
| execute the file (not import it) | prints the full report; the check that caught the missing `__main__` |
| boundary second | a comment created AT the watermark second is scanned, not skipped (strict `<`) |

**A watcher that has never printed anything is untested, not quiet.** Three of the four tests above exist to force
output; without them "silent" is indistinguishable from "broken".

## Adding a surface (contact form, mail, Discord)

Add one function that returns `(items, state)`, then register it:

```python
def surface_contact_form() -> tuple[list[dict], str]:
    # each item: id (stable), when, surface, who, what, url
    return [], "ok"          # or "unauthorised" / "unreadable:<why>"

SURFACES = {"github": surface_github, "contact": surface_contact_form}
```

**The id must be stable** — the watermark is the only memory. An id that changes on re-read (a timestamp, a
rendered body) re-reports the same item forever.

## Wiring notes

- `hermes cron create '<cron>' '<prompt>' --script feedback-loop.sh --deliver origin --timezone UTC`
  — the schedule is the **first positional**, not a `--schedule` flag. `hermes cron edit <id> --schedule '<cron>'` is the
  way to change it afterwards, and **verify with `hermes cron list`** — a jobs.json edit does not change the runtime.
- **A zero-byte output file is NOT the success signal.** It means the runner wrote nothing — which is what a script
  that never executed also produces. The signals are: the findings in the file, or `[SILENT]` in the file. A 0-byte
  file on a run that had something to say is a defect, not silence (measured 2026-12-10, twice).
- **Write a review-scope file with Python, never `echo`.** Backticks inside a double-quoted `echo` are command
  substitution: an empty scope file went to the auditor and the result was meaningless. Same class of bug for any
  generated file containing shell metacharacters.
- Keep state inside the profile, never in the vault (the vault is a shared, synced tree).
- **A REBUILT OR RESTORED STATE FILE REPLAYS THE WHOLE BACKLOG.** The watermark is the only memory: delete or
  restore `state/feedback-loop.json` and the next run is a first run again, re-delivering every unanswered thread
  (measured 2026-12-10: two 14-thread baselines 25 minutes apart, because the profile was being rebuilt). Expect
  exactly one duplicate baseline after a profile restore and **do not 'fix' it by hand-editing state** — editing the
  watermark to stop a duplicate is how a real thread gets marked handled without being read.
- **A TEST THAT CLEARS THE LIVE STATE IS A DUPLICATE-BASELINE MACHINE (measured 2026-12-10).** Three baselines
  landed in 62 minutes — 18:24Z, 18:49Z, 19:26Z — one per execution of `feedback-loop.selftest4.py`, which deleted
  `state/feedback-loop.json` so the run would have something to report. The next scheduled run then read no record,
  printed a BASELINE and re-delivered all 14 threads to HQ. **The fix is isolation, not cleanup:** the test now
  copies the script into a temp tree with its own `state/` dir and runs the copy (same code, real API, zero contact
  with the live watermark), and asserts the live file's bytes are unchanged. Snapshot-and-restore in `atexit` is NOT
  enough — a killed child never reaches it, and the watermark was gone again. Verified 7/7 PASS, live file
  byte-identical, and the production run then printed `[SILENT]` with the window advanced.
- **The fold keeps the OLDEST unanswered comment per thread**, which is right for a slow thread and misleading on a
  hundred-comment one: a busy public thread surfaces a remark from months ago that was never addressed to us.
  Measured 2026-12-10: #3045 reported a 2026-09-02 comment with **75** comments by others after it and **zero**
  naming our handle. Read the item as *the thread moved on* unless the body names us or replies to something we
  asked — and when a thread keeps reappearing under one handle, record the no-reply decision instead of re-reading
  it every week.
- **Parsing a corpus: read the real file head, not an assumed format.** The bug entries use plain `key: value` lines; the
  first reader split on `---` like a skill frontmatter block, found nothing, and reported the whole surface as empty
  while the entries sat there. Print one parsed entry before trusting a parser.
- **A surface whose regex cannot match is a silent surface.** Test the matcher against a known-positive (drop one id
  from the watermark) and a known-negative in the same run.
