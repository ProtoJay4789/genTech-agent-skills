---
name: cron-health-standard
description: "Fleet-wide standard for cron health: every job declares its INTENT, every ring ships a self-healing sentinel that retries once before it speaks, alerts ONCE per distinct problem and re-arms on success, and a monitor that cannot read its own job list reports UNKNOWN — never healthy."
tags: [cron, health, self-healing, intent, monitoring, debounce, agent-kit, fleet-standard]
trigger: "When creating, registering or auditing ANY cron job, in ANY profile — and whenever a cron job fails, goes quiet, repeats an alert, or someone asks 'is everything still running?'."
related_skills:
  - ../cron-truth-layer/SKILL.md          # verify data before acting; this verifies the JOB
  - ../verify-after-every-action/SKILL.md # a change is not done until it is re-read
  - ../../devops/cron-delivery-audit/SKILL.md
  - ../../devops/stateful-alert-monitoring/SKILL.md   # the debounce pattern, generalized
version: 2.1.0
author: Gentech
---

# Cron Health Standard (fleet-wide)

**Every cron job in every profile declares what it is FOR, is watched by a sentinel that reads
its recorded outcome, is retried once before anyone is woken up, and is reported ONCE per
distinct problem instead of once per run.** A job that fails silently is indistinguishable from
a job that never ran — and nobody finds out by being asked afterwards.

This is the generalization of the one-profile treasury sentinel. Measured before it existed:
**130 jobs across 4 profiles, and the health sentinel lived in ONE ring.** Every other ring had
exactly the blind spot the treasury had.

---

## The rules

### 1. DECLARE INTENT — every job says what it is FOR, machine-readably

**Rule: every cron job has a one-line `intent` resolvable by machine.** A failure is triaged
against *purpose*, never reported as an opaque error string. `last_error: "exit code 1"` tells a
human nothing; `INTENT: weekly country-adoption scan for the AVAX laggard thesis` tells them
whether to care at 3am.

**Where intent is recorded — the registry.** `<your-vault>/10-Labs/agent-kit-self-tracking/cron-intents.json`
(vault canonical; a copy ships next to the sentinel in each profile's `scripts/`):

```json
{ "by_id":     { "<job id>": { "intent": "…", "profile": "…", "source": "curated" } },
  "by_name":   [ { "profile": "*", "match": "^Wake ", "intent": "…" } ],
  "lookup_order": ["job.intent", "by_id[<id>].intent", "by_name[].match regex", "derived (flagged)"] }
```

**How a job's intent is looked up — deterministic order** (implemented in
`cron_health_fleet.py::intent_for`, do not invent a second scheme):

1. the job spec's own `intent` field, if a job ever carries one;
2. `by_id["<job id>"]` in the registry;
3. the first `by_name[]` rule whose `match` regex hits the job name (`profile` `*` or the job's own);
4. otherwise **derived from the job's own prompt** (`derive_intent`) and **flagged `DERIVED`** in
   every report, with a standing instruction to curate it.

**Curation is the job author's, at authoring time.** A derived intent is a starting point, never
a substitute. When you register a job, add its `by_id` entry in the same change — an intent that
is not written down is an intent nobody can triage against.

### 2. EVERY RING SHIPS A SENTINEL THAT READS, HEALS, THEN SPEAKS

**Rule: every profile's cron ring runs a health sentinel on a ~30-minute cadence.** In order:

1. **READ** every job's recorded outcome — `last_status`, `last_error`, `last_delivery_error`,
   `failure_streak`, `enabled`. These fields already exist; **a field nobody reads is not a
   monitor, it is a diary.**
2. **CLASSIFY** — apply self-exemption, then the paused-broken rule, then the healthy-silent rule
   before any heal or speak step. (See the sub-rules below for the exact ordering.)
3. **HEAL** — re-fire a failed **SCRIPT** job **once**, immediately. Most failures are transient
   (lagging RPC, rate limit, node timeout) and the retry clears them.
4. **SPEAK** only about what healing could not fix — and only once per distinct problem (rule 3).

#### The classification rules (applied in this order)

**PAUSED IS NOT RETIRED — a disabled job with a failure record is still a finding.**

`enabled: false` ends retries, not accountability. A paused job that left a `failure_streak`
behind it is a broken thing we stopped trying to fix. Report it as `PAUSED_BROKEN` with its intent
and last error, **unless** the pause carries an explicit, machine-readable reason that says it was
deliberately retired (`archived`, `deprecated`, `migrated`, `user_paused`).

Why: a sentinel that skips every disabled job cannot distinguish "we turned this off on purpose"
from "this thing broke, we hit pause, and now it rots silently." The latter is how a money cron
disappears for three days while everyone assumes it is healthy.

**Classification order, hard:**
1. `is_self()` — sentinel/health jobs: exempt, never report on itself.
2. `enabled == false`:
   - reason in `{"archived", "deprecated", "migrated", "user_paused"}` → **silent** (legitimate retirement);
   - any other reason or no reason, and `failure_streak > 0` or `last_status == "error"` → **PAUSED_BROKEN finding**;
   - otherwise → silent.
3. `last_status == "ok"` and no error → silent.
4. `heal` branch — retry once if script exists and idempotent.
5. Remaining unhealed failures → finding.

The PAUSED_BROKEN branch must run **before** the heal branch, so a paused job can never be
re-fired. A refactor that moves the `is_self()` or pause checks below the heal call re-introduces
the exact outage this ordering prevents. Pin the ordering with a test that asserts `is_self()` and
`PAUSED_BROKEN` return before the heal call site.

**Rule: every deliberate pause must declare its reason.** A pause with no reason is a bug report
waiting to happen. Write the reason into the job's metadata (`paused_reason`) or registry entry at
the same moment you pause it; a reason added afterwards is indistinguishable from a cover-up.

**Triage an unexplained pause by its FAILURE RECORD, not by its timing.** `hermes cron pause` accepts a job id
and nothing else (rule 2d), so **every** CLI pause lands reasonless by construction — a blank reason is the
interface's defect, not evidence that something rogue paused the job. The field that settles whether it paused
*because it failed* is `failure_streak` beside `last_error`: **a streak of 0 on a job whose last run was `ok`
refutes every failure-triggered explanation**, and a theory that predicts a streak where there is none is dead.

- **A vanished instance cannot settle a hypothesis — find the surviving ones.** When the reported job no longer
exists, the same state on other jobs is the evidence, and it is stronger than the original.
- **Resolve each one to a DECISION and write it in** — *superseded by a named job*, or *waiting on a named
gate*. "Blocked" alone is not a status; the next reader cannot tell what would move it.
- **State the limit of the fix.** If the interface still cannot record a reason, say so and turn the gap into an
**audit** on `paused_reason: None` rather than promising the next pause will be documented.

**Rule: every deliberate pause must also declare its reason** is only half a rule without the second half —
the audit that finds the ones written blank.

**A PAUSE IS A REQUEST, NOT A GUARANTEE — verify it LATER, and DELETE a duplicate instead.**
`hermes cron pause <id>` rewrites `jobs.json`, but the **running scheduler holds its own copy in memory and
re-persists it** on its next state write. Measured: a duplicate job was paused, confirmed `[paused]` in
`hermes cron list` **and** `enabled: false` in `jobs.json ` — and **40 minutes later it was `enabled: true` and
delivered to HQ anyway.** A pause verified only at the moment you set it proves nothing.

- **The check is a second look after a window, not a second look immediately.** Re-read `enabled` on a later
  turn (or from the sentinel, which does run later) before believing a job is stopped.
- **For a duplicate or retired job, delete it.** A deleted job cannot be re-persisted; a paused one can. Pausing
  is for *keep it, stop firing*; deletion is for *this must never run again*.
- **Never report "I paused it" as the control.** The control is `enabled: false` observed after the scheduler
  has had a chance to write. Same class as a green check that never exercised the thing it claims to verify.

**Rule: a PAUSED_BROKEN finding uses the same debounce as any other finding.** It is not a special
class that re-alerts every tick; it alerts once, then stays silent until the condition changes or
the job is unpaused and fails again.

**Rule: HEAL BEFORE SPEAKING, and treat a silent successful retry as the ideal outcome.** The
fleet repaired itself and nobody was woken up for it. An alarm that fires on a transient blip
teaches the humans to ignore alarms.

#### A job whose PERIOD is long must carry its own retry budget

**The sentinel's heal is an IMMEDIATE single re-fire. That is the right shape for a job on a short
cadence and the wrong shape for a job on a long one.**

A failure that clears in seconds (a lagging RPC, a stale node) is fixed by an immediate retry. A failure
that clears in **minutes** — a rate limit, a throttled upstream, a cold start — is not: retrying at once
hits the same wall, and the sentinel's next tick is 30 minutes away while the job's own next run may be a
week away. **For a weekly job, one failed run is not a bad run; it is a dark feature for seven days**, and
the thing it was built to feed goes on without it.

**So the retry budget belongs to the JOB, sized to the job's period and to the failure's observed recovery
time:**

- **One bounded wait, not a burst.** `attempt → if failed, wait N minutes → attempt once more → refuse`.
  Two attempts is usually right; a third rarely changes the outcome.
- **Space it to the recovery time, not to a convenient number.** A rate limit measured to clear in minutes
  needs the wait in minutes. An immediate second attempt after a throttle is not a retry, it is the same
  request that already failed.
- **Never stack quick retries against a rate limit.** That deepens the block and turns a one-period outage
  into a multi-period one. **Waiting is the fix; retrying harder is the cause.**
- **The second attempt must be in the wrapper the job actually runs**, not in a human's memory. A retry
  described in a runbook is a retry that does not happen at 14:00 on a Friday.
- **Refusal is a real outcome — make it loud and accurate.** After the budget is spent, print `UNMEASURED`
  with the reason and **write no artifact**. A stub file produced to look complete is worse than a missing
  one, because the consumer cannot tell the difference.
- **Say what the absence means.** The downstream reader must be able to report *"no input on file"* rather
  than implying the upstream was legitimately quiet.

**Test both branches with a stub** (a script that always fails, and one that succeeds) before trusting the
retry: the failure path is the one that never gets exercised in production until the day it matters.

**Rule: a ring heals only its OWN profile's jobs.** The ring that owns a job is the one that
re-fires it, so a money script is never double-fired by two rings seeing the same failure. A
wedged ring's jobs are still detected and reported by the others.

**Rule: register it as `no_agent: true` with `--quiet-unless-bad`.** Empty stdout delivers
nothing, so a healthy fleet is literally zero notifications. Silence means *nothing changed*.

**Rule: a sentinel must not grade its own report.** Exclude every health job from its own scan
(by name / id / script). A sentinel that exits non-zero when it finds a problem records *itself*
as a failed job, and the next run sees a permanent failure it can never heal — an alarm that can
never be cleared. The report states the exemptions it made.

**Rule: an agent-prompt job has no script and CANNOT be re-fired mechanically.** Report it as
`cannot retry: no script (agent-prompt job)`. Never print a retry that did not happen.

**Rule: idempotency is the job author's call, not the monitor's.** A job that must never be
double-fired (a partially-executed money action) sets `"heal": false` in its registry entry or
`heal: false` in its spec; the sentinel then reports `retry suppressed: job is marked
non-idempotent` instead of firing it. The sentinel exports `HERMES_HEAL=1` / `STEWARD_HEAL=1` on
every retry so a money script can behave conservatively when it knows it is a heal.

### 2b. SILENCE WHEN THERE IS NOTHING TO SAY — the reporting job's default state

**<the user>, 2026-11-15:** *"Silence when there's nothing to say should also be a standard rule for the cron
jobs that have to report something."*

**Rule: a reporting job that finds nothing emits NOTHING** — not a header, not a legend, not "all clear".
Empty stdout is the success signal.

**Why it is a rule and not a preference:** a job that always says something **cannot report an anomaly**,
because its reader has no baseline of quiet. Six "13 notes still missing" messages a day make the seventh —
the one that matters — indistinguishable from the six that did not.

**Four obligations, in order:**
1. **Silent when clean.** No output at all.
2. **Speak with the NUMBER that changed** when it finds something.
3. **Say so when it CANNOT read** (`COULD NOT READ — NOT a clean result`). *Silence from a broken
   instrument is the worst outcome of all: it reads as health.*
4. **Report once, then quiet until it changes** — a STANDING condition (true and staying true) speaks once;
   only a FLAPPING one re-speaks. The test is not "is this true?" but **"have I told them since it became
   true?"**, so a reporter compares against what it last REPORTED, never against yesterday.

**Exit 0 on findings.** A non-zero exit means *the instrument could not run*, not *it found something*.
Hermes cron logs any non-zero exit as a failed run — which is how healthy checkers spent weeks showing a
warning light.

> **Scope, because rule 5 states a different set of codes and both cannot be true for one script.**
> Rule 5's `0/1/2` describes the **fleet sentinel** (`cron_health_fleet.py`), whose whole purpose is to signal a
> new problem upward — and whose `exit 1` is therefore expected and is documented in the `status: failed` table.
> **An ordinary REPORTING job is the opposite case: it must exit `0` when it has a finding**, because its
> message *is* the delivery and a non-zero exit only paints its own run row red. Use `2` for "could not read".
> If you are writing a job that reports to a human, follow rule 2b. If you are writing a sentinel that reports
> on other jobs, follow rule 5. Say which one the script is in its header.

**The one legitimate exception — DIGESTS.** A digest may speak on its cadence, because *"nothing changed" IS
the information.* The test: **"Would a week of quiet hide information the user asked for?"** Yes → digest, and
its header must say so. No → watchdog, and a watchdog is silent.

*(A second, narrower exception exists — the closing ritual the human asked for, one line, in §4. It is not a
digest: it reports no content and carries no detail. Do not let it become permission for a periodic report.)*

**This rule's depth lives in `silence-gated-monitors`** — the gate contract, the FLAPPING/STANDING table, the
`last-reported` state recipe (including the bug where state loaded as `.get("routes")` made the compared key
permanently `None`), the legend-line defect that makes a gate unreachable, and the fleet-wide audit that
separates a digest from a watchdog. **Audit silence by RUNNING a job twice and counting bytes, never by reading
its source** — static analysis of behaviour produced four false violations in one sitting. Do not restate any
of it here; load the sibling skill.

### 2c. EVERY NEW JOB ANNOUNCES ITSELF — the register and the delta

**<the user>, 2026-11-17:** *"I didn't even know I had a cron job for 11 Labs running. What is it for? Do we even
need it?"* — he learned it **from a self-reflection**, weeks after the job had done its work and **720 runs
past the point it should have stopped**.

> **A job an agent creates while the human is at work must be a message the next morning, not a discovery
> later.** Nothing in rules 1–8 catches this: the job was healthy, declared an intent, ran silently — and was
> **invisible to the person paying for it.**

**Two artifacts, both mandatory:**

1. **`00-HQ/cron-register.md`** — one line per job: **purpose · RETIRES WHEN · owner.** A job with no stated
   purpose is itself a finding, because intent cannot be inferred from a name.
2. **`cron-register-delta.py`, wired into the PA suite as the `[new]` section** — keyed by `seat+job id`,
   reporting only jobs that **appeared, changed, or vanished** since the last snapshot. **Silent when the
   fleet is unchanged** (rule 2b). Prints `PURPOSE: (none stated — ask)` for a job that has none.

**Rules that make the delta honest:**

- **The first run is not news.** It baselines and prints one line. A first run that lists 66 jobs teaches the
  reader to skip the section forever.
- **An unreadable `jobs.json` is `exit 3`, never silence.** A register that cannot read a seat reports a
  **partial** delta and says so — a baseline that silently loses a seat reports nothing for that seat forever.
- **A snapshot that could not be written must repeat the report next run**, and say so. Otherwise the baseline
  never advances and the same job is announced daily, or worse, is announced once and then never again.
- **Key on `seat + job id`, never on name.** Renaming a job is not a new job, and an id is the only stable key.

### 2d. A ONE-SHOT MUST PROVE IT CAN STOP

**Measured 2026-11-17:** the ElevenLabs lane watch existed to announce one transition and **retire itself**.
It fired **2026-10-18** and then ran **720 more times** over 30 days. Its kill switch had **two independent
fatal defects**, and `|| true` hid both:

```bash
SELF_ID="${ELEVENLABS_SELF_ID:-}"        # (1) the job's env is null, so this is ALWAYS empty
if [ -n "$SELF_ID" ]; then
  hermes cron pause "$SELF_ID" --reason "…"   # (2) `--reason` is not a flag pause accepts
fi
```

**The rule: a bounded-purpose job's retirement is a test, not a comment.** At the moment you write a job that
says *"announces once, then retires"*, prove the retire path executes at least once — point it at a throwaway
job id, run it, and confirm `hermes cron list` shows `PAUSED`. **`hermes cron pause` takes a job id and nothing
else; it has no `--reason` flag, so never pass one and never assume it was recorded.**

**Corollary — never let a kill switch depend on an env var you did not set.** Fall back to the job's own id
(`${SELF_ID:-<literal id>}`), so retirement cannot be disabled by a missing variable.

**And the tell that finds these without reading code:** a job whose **name or prompt** mentions *watch, once,
until, then goes silent* — grep the fleet for those words and check each one actually stopped.

### 2e. A FAILURE PATH THAT EXITS 0 IS A SUCCESS CLAIM

**Measured:** a backup script had **eight failure paths, every one `exit 0`** — including
`echo "🔴 PUSH FAILED — the vault is not backed up"`. Cron recorded **`succeeded`**, the health sentinel saw
`ok`, and the only surface that would have shown the alarm was the message being suppressed. The backup could
have been dead for weeks with a green row every hour.

**The rule: the exit code is the job's claim about whether it did its work. `echo "FAILED"; exit 0` is a lie
that every layer above it then repeats.**

- **Three outcomes, not two.** `0` = did the work, or legitimately had nothing to do · `1` = ran and failed ·
  `2` = could not run, or refused a precondition. **"Nothing to commit" is a real `0`** — do not turn a no-op
  into an alert, or the job cries wolf on its most common night.
- **A refusal is not a success.** A compliance gate that blocks a push (media staged, file over the size
  ceiling, repo over budget) exits non-zero: the thing the job exists to do did **not** happen. Rejecting bad
  input is an outcome worth reporting, not a quiet one.
- **Never infer severity by grepping the output.** Matching words like "error" is the same class of mistake as
  reading a sync log for its reason line and finding it empty. Codes carry severity; prose does not.
- **But do not trust the codes either.** Any wrapper that gates on severity — quiet hours, delivery,
  escalation — must ALSO honour one explicit, fleet-conventional marker (🔴) **at exit 0**. You did not write
  the script you are wrapping, and the marker costs a string comparison.
- **Auditing the class:** grep each job's script for a failure word on the same line as `exit 0`. That finds
  only single-line patterns, so the count is a **lower bound** — say so. A clean scan is not a clean fleet, and
  claiming otherwise is the same false-clean this rule exists to stop.

**The MIRROR image, and it is just as invisible: a FINDINGS path that exits non-zero is a false failure.**
Rule 2b says a reporting job exits `0` when it has something to say. Violating it is easy to write and hard to
notice, because **the run's output is completely correct** — a finished sweep, a real report, a clean exit
value that lies about a job which did its work.

Measured: a closing sweep returned `1` whenever it had findings — deliberately, using the same code it uses to
recognise a child audit's findings — so a fully successful night was delivered as
`⚠️ Cron '<job>' failed: Script exited with code 1`. It happened every night there was news, which is most
nights, so the channel's one reliable alarm became routine noise. It also broke the file's own docstring, which
advertised a `2` meaning that no code path could ever produce.

**Audit it as a question about the path, not about the code:**

```bash
grep -n 'return 1\|sys.exit(1)' <script>    # FINDINGS path, or COULD-NOT-RUN path?
```

Then prove **three** cases, because two will pass on the broken version: clean run → `0`; run with findings →
`0`; a deliberately unreadable instrument (point one audit at a nonexistent file) → `2`. **The third case is the
one that makes the fix honest** — a script whose every non-zero exit means "I found something" has no way to
distinguish itself from one that crashed, so its alarm carries no information.

- **Aggregating child exit codes needs the same care as producing them.** A wrapper that maps child `1` →
  "finding" must map its OWN exit separately; inheriting the child's code is how a reporter ends up claiming
  failure on success.
- **Convert at the WRAPPER, not inside the script — the `0/2/3` distinction is worth keeping.** A probe's
  `2 = measured, found something` is correct and useful to anything that calls it deliberately; cron is the
  only caller that misreads it. So leave the script honest and translate in the `.sh` the job actually runs:
  ```sh
  OUT=$(python3 "$SCRIPT" "$@" 2>&1); RC=$?
  printf '%s\n' "$OUT"
  [ "$RC" -eq 2 ] && exit 0     # findings are a SUCCESSFUL measurement
  exit "$RC"                     # 3 (could not measure) stays loud
  ```
  **⚠️ Because the wrapper now swallows the code, the verdict MUST be in stdout or it is lost.** Print
  `⚠️ FINDINGS: 3 probe(s) failed — <names>` before the script returns 2. **A wrapper that converts findings
  to success without a printed verdict builds a monitor that cannot go red** — the very failure this standard
  exists to prevent, arriving through its own fix. Test all three cases: clean → `0`, findings → `0` **with a
  visible verdict line**, unreadable instrument → non-zero.
- **A job that has never once reported success has not been proven to run end-to-end.** `last_status: error`
  on EVERY run while its printed output reads plausibly is the fingerprint of a contract bug (exit code, a
  swallowed exception after the print), not an intermittent fault — an intermittent fault produces *some*
  successes. Treat such a job as UNMEASURED until one successful run exists, and do not let its own output
  stand as evidence of anything.
- **A docstring that documents an exit code the code cannot emit is a defect in the docstring AND a tell.** If
  the promised code is unreachable, the promise was never tested — and the paths that were never tested are
  exactly the ones carrying the bug.

### 2f. THE MONITOR MUST NOT BE THE THING IT MONITORS — five mechanisms

**A self-reflection job is the hardest case: it grades the department that contains itself.** Every rule below
comes from that shape, and each one produced a green that was wrong in the comfortable direction.

**1. NEVER SHARE THE ONLY DELIVERY RAIL WITH WHAT YOU MONITOR.** If a monitor's single delivery path is the
channel it watches, a broken channel silences its own alarm — and the failure is *recorded loudly* in the log
while nobody is told. Prove a second, independent rail exists (a different transport, or a peer seat's inbox
that survives a chat outage) and **report the rail count**, not the rail's configuration. A transport that is
merely *available* (an importable mail library, no credentials) is not a rail: report it `NOT CONFIGURED — missing
<vars>` and refuse, rather than sending on the primary and claiming redundancy.

**2. A RUN CANNOT GRADE ITS OWN EXECUTION ROW — it does not exist yet.** The row is written *after* the script
exits, so a run that queries its own job id in `executions.db` reads the **previous** run and reports a failure
**about itself**. Exclude the in-flight row, and identify it by **age** (a latest row that started within the run
window is the row about to be written), not by a job-id env var — verify the scheduler actually exports one
before relying on it, because an unset variable makes the exemption silently inert and every run then blames
its predecessor.

**3. A BROAD `except: return None` CONVERTS AN EXCEPTION INTO A GREEN.** A read helper that swallows its error
returns *"no data"*, the caller falls back to a weaker source, and the probe prints a pass. Symptom to hunt for:
a source label in the output that is not the one you expect (`[jobs.json (no run history)]` when the DB exists and
is populated). Return the error, and have the probe print `UNMEASURED — <source> unreadable (<error>)`. **Never let
a fallback be silent: a weaker source is a different measurement, not a retry of the same one.**

**4. THREE STATES PER JOB, NOT TWO — and a completed one-shot is neither broken nor switched off.**
`ran and delivered` · `ran and delivered nowhere` (blind) · `did not run`. A one-shot that ran, delivered and
retired is **done**, not disabled; a job that has never run is **untried**, not a miss. Classifying either as a
failure creates a red that can never clear, and an unclearable red teaches the reader to ignore the channel —
the same end state as too many alerts. **Silence is not the untried job's verdict either: an ENABLED job with
zero run records is UNMEASURED.** Triage it by splitting the script from the schedule — run the script once by
hand; a clean manual pass against an empty run history convicts the scheduler/registration layer, because the
script was never the problem and no amount of script fixes will touch it.

**5. A GUARD THAT HAS NEVER BEEN SHOWN TO FAIL IS DECORATION.** Ship a two-scenario fixture as a script: a clean
profile that must come out all-green **rc 0**, and a sabotaged one (a failed last-status, a failed
`delivery_outcome`, a scheduled-but-disabled job) that must come out **red on those specific probes, rc 2**, each
naming its job. Run both on every change. Point the fixture at a throwaway root (`DEPT_PROFILE`-style env var) so
the live state is never touched, and delete it afterwards.

**Corollary — the wrapper, not the script, is where findings become success (rule 2e), so the wrapper is also
where the guard must run.** Put the falsifiability check *before* the score in the `.sh` that cron executes, and
print its verdict even when `--quiet` was passed. Silence is for "nothing changed", never for "the instrument is
damaged".

### 3. ALERT ONCE PER DISTINCT PROBLEM, RE-ARM ON SUCCESS

**Rule: a monitor that reports the same unresolved failure on every tick trains its reader to
ignore it.** At a 30-minute cadence that is 48 identical messages per day for one problem. The
sentinel is therefore **quiet by default even when something IS broken** — it speaks when the
problem is NEW, and then stops.

This is a first-class requirement of the standard, not an implementation detail:

- **DEDUP BY SIGNATURE.** The debounce state (`<state dir>/cron-health-fleet.json`, key
  `<profile>:<job id>`) records the failure signature already reported — the normalized error
  text plus the escalation bucket. Same signature next tick → **silent**, recorded, no message.
- **RE-ARM ON SUCCESS.** When a job is healthy again its entry is cleared, so the NEXT failure
  alerts again. *A problem that recurs after being fixed is news; one that never stopped is not.*
- **ESCALATION IS A CHANGE.** Re-alert when the streak crosses a threshold (3, 6, 12, 24, 48, 96),
  not on every increment.
- **THE DEBOUNCE MUST NOT BE ABLE TO HIDE A NEW PROBLEM.** Suppression is keyed per job id and
  signature: job B failing while job A is silenced alerts normally. Prove this two-directionally
  whenever you touch the logic.
- **ONE VOICE.** All four rings run the same scan and read the SAME state file, and all deliver to
  the same place (Gentech HQ). The first ring to observe a new problem claims it and speaks; the
  others find it claimed and stay silent. That is **one message per distinct problem, from a
  single destination, with four independent readers** — so one wedged scheduler cannot blind the
  fleet and cannot multiply the noise either. (If a ring ever genuinely needs its own lane, give
  it its own `--state` file and destination; do not let four rings each alert to four rooms.)
- **A RING RUNS ONE HEALTH SENTINEL, NOT TWO.** When the fleet sentinel lands in a ring that
  already had a local health job, SUPERSEDE the local one (pause it) — two sentinels for one
  problem is two voices, and the older one usually has no debounce. (Live example: the treasury's
  original 30-minute sentinel would have repeated one known failure 48 times a day; it was paused
  when this standard landed.)
- **THE DEBOUNCE STATE IS SHARED AND ATOMIC.** The state file is read-modify-written under
  `flock`; the claim is what makes "first one wins" true rather than racy.

### 3b. A COUNT IS NOT A VERDICT — a declared withdrawal is not a drop

**A monitor that counts appearances — listings, indexed endpoints, catalogue rows, tools — cannot distinguish a
deliberate removal from a broken one.** Both read as the number going down, and the alarm is identical.

Measured: a route was withheld on purpose (it could not serve), two surfaces correctly stopped listing it, and the
presence job reported two 🔴 `DROPPED` lines. **Both were true and both were noise.** The alarm was answering a
question that had already been settled by hand.

- **Keep a declarations map of `key → reason` in the script, beside the surface list.** A route or entry we removed
  on purpose is declared once, with why, at the moment it is removed.
- **Match on the surface KEY, never on a prose field.** A surface's `note` or description is written for humans and
  will not contain the identifier you are grepping for — a declaration keyed on prose matches nothing and looks
  identical to one that works, because the drop still prints.
- **A declared drop reports as a fact with its reason, on the same line as the count** — `… withdrawn by policy
  (10 → 9) — <reason>`. It stays auditable, and it stops being an alarm.
- **An undeclared drop still shouts, and the COUNT is the guard:** if more disappeared than the declarations
  explain, it is a drop. Prove both directions on a fixture — declared one gone → quiet, two gone with one
  declared → red.
- **Never declare away an unexplained drop.** The list is for decisions you made, not surprises you did not want to
  read. An entry added for something undiagnosed switches the alarm off exactly where it is needed, and the next
  real regression arrives wearing the same silence.

**Why this is a rule and not a nicety:** an alarm that fires for chosen behaviour teaches its reader to ignore the
channel, and the cost is paid later — on the night something breaks that nobody chose. The same reasoning drives
rule 2b (a reporter that always speaks cannot report an anomaly) and rule 3 (a repeated alert trains the reader);
this is that failure arriving through *accurate* readings rather than noisy ones, which is why it survives review.

### 4. QUIET HOURS APPLY TO THE SENTINEL TOO

**Rule: outside working hours, RECORD and HEAL — do not deliver.** A failure discovered at 04:00
is still read, still retried, still recorded in the state file; only the MESSAGE waits, and it is
flushed by the first run after the window (default `00:00–08:00 America/New_York`, override with
`HERMES_CRON_QUIET_HOURS` / `HERMES_CRON_QUIET_TZ`). Discipline is not an exemption from the
hours it is protecting: waking the founder at 04:00 for something the morning digest can carry is
the same noise failure as a repeated alert.

**Quiet hours are not only the sentinel's problem.** Audit every enabled job whose schedule can land inside the
window and whose `deliver` is a chat: a job on `40 * * * *` spends **nine of its twenty-four daily runs** in a
22:00–07:00 window, and every one of them announced itself. Count them before believing a window is quiet.

**THREE DISPOSITIONS PER JOB, and they are not interchangeable.** Decide per job, from a measurement, never from
its name:

| the job | disposition | why |
|---|---|---|
| **must run overnight** — backup, mirror, sync, watchdog | **GATE it** (wrap in the quiet gate) | it keeps running and stays quiet; only the message waits |
| **its message IS its product** — a morning report, a to-do list | **RESCHEDULE it** into the awake window | **gating a report deletes it**, because there is no later run to carry it |
| **already silent on success** | **leave it alone** | its speech IS the alert; gating it suppresses the one message you wanted |

**Measure before you gate:** run each candidate once on a clean state and record its **exit code and output byte
count**. Zero bytes means the job already obeys rule 2b and needs nothing. Non-zero on a clean run means it is a
report — move it, do not mute it.

**Auditing schedules needs a DST union, not an offset.** A cron expression is in UTC while the window belongs to
the human's timezone: `23:00–07:00 ET` is `04:00–11:59Z` in winter and `03:00–10:59Z` in summer, so a job at
`30 3 * * *` is silent in January and awake in July. **Flag the union of both offsets** — over-reporting by one
hour twice a year is the correct direction to be wrong.

**Implement it as a wrapper, not an edit.** Write one gate, wrap the job's script with it, and repoint the job
with `hermes cron edit <id> --script <wrapper>` — copying the quiet logic into each script means the next script
written forgets it. **The window belongs to the human's timezone and must be computed, not offset**: a hardcoded
UTC range drifts by an hour twice a year and silently moves the boundary.

**Recipe, decision table, fixtures and the fail-closed rules:** `references/quiet-hours-gate.md`.

**A JOB NAME IS NOT EVIDENCE THAT A JOB IS SILENT.** Three verdicts, and only one of them is proof:

| verdict | meaning |
|---|---|
| **GATED** | it runs through the gate — routine output cannot reach a chat |
| **SILENT-EVIDENCED** | a clean run was measured at **0 output bytes**, with the date recorded |
| **SILENT-DECLARED** | its name or description says *"silent unless…"* — **a claim, and the audit must say so** |

Keep the evidence in one file keyed by **script basename** with `clean_bytes`, `measured`, `seat` and
`disposition` — not in the audit's memory, so the next seat can add its own measurements without editing code.
The audit then reports the three states separately and exits non-zero while any job is merely *declared*.
**Why it matters:** the scripts that lied about their exit code were also the ones described in their own
names as silent. A description of intent is written by the same person who wrote the bug.

**The audit that keeps it true must recompute the DST union every run** (see above) and must be wired into a
daily consumer, or the window rots the first time someone adds a job at 02:00. Silent when the fleet is clean
(rule 2b), exit 1 when a job could speak, exit 2 when a seat's `jobs.json` cannot be read.

#### The closing ritual — a scheduled sweep BEFORE the window, not inside it

**A quiet window is only as honest as what was true when it closed.** Anything needing a human has until the
last minutes of the awake window to be said out loud, or it waits until morning and the human finds it late.

**Schedule one sweep 15 minutes before the boundary** (22:45 for a 23:00 close) on the **human's timezone, not
UTC** — `hermes cron create "45 22 * * *" … --timezone America/New_York`, otherwise DST slides it into the very
window it protects. It should **resolve first and report second**: refresh the state files and re-run the
audits it already owns, then report only what is still unresolved.

**The EXPRESSION is the contract; the name and the prompt are prose.** When a sweep fires at the wrong
hour, read the expression field and convert IT in the job's declared timezone before blaming the
scheduler — measured, a sweep named "22:45 ET" whose prompt said "before 23:00 ET" ran on `45 19`,
because it was created without `--timezone`. Audit every time-of-day job by converting its expression
in the stated zone, never by trusting the name; the human quotes the name back at you either way.

**This is the second legitimate exception to rule 2b, and it is narrow.** A clean night emits **one line** —
*"last call — nothing needs you"* — because **a ritual that speaks only when something is wrong is
indistinguishable from a job that has quietly died.** Two constraints keep it from becoming the heartbeat rule
2b forbids: it is **one line with no detail**, and the script carries a `--quiet` that restores strict silence
for any other caller. A periodic *report* is still forbidden; a *closing ritual the human asked for* is not.

**Register it like any other job, with an exit that can actually fire** (rule 2d): review at 30 days, and
**retire a sweep that has found nothing for four consecutive weeks** rather than keeping it as ceremony.

### 5. A MONITOR MUST BE ABLE TO SAY "I DO NOT KNOW"

**Rule: an unreadable job list reports UNKNOWN and exits non-zero — never healthy.** The two
states that must never look alike:

```
"nothing is wrong"   -> silence (exit 0)
"I could not tell"   -> SPEAKS, exit 2, and it speaks EVEN UNDER --quiet-unless-bad
```

This is the same trap as a failed `eth_call` reading as a real zero: a monitor blind to its own
blindness reports perfect health, which is worse than reporting nothing. **Silence doctrine
protects against noise from good news; it must never be used to hide blindness.**

Exit codes: `0` healthy, or nothing new · `1` a NEW/unresolved problem needs a human · `2` UNKNOWN.

**`status: failed` in the execution record does NOT mean "the job is broken" — and a health view that prints it
as one is lying.** This standard deliberately uses non-zero exits for *"a human should look at this"* (rule 5
above), while the execution recorder writes every non-zero exit as `status: failed`. The two meanings are
indistinguishable at the `status` column:

| What happened | `status` | What it means |
|---|---|---|
| job ran, found a real problem, exited 1 per this standard | `failed` | **working monitor** — do not "fix" it |
| job threw, could not run | `failed` | broken job — heal or report |
| job ran, exited 0 | `completed` | healthy **or unobserved**, if it never actually did work |

So when reporting fleet health from the execution history: say **"N non-zero exits"**, not "N broken jobs";
read the error text to split a structured finding from a traceback before calling anything broken; and never
propose silencing a job that exited non-zero to report a true condition. That is the same class of error as a
failed read being reported as a real zero.

**Check `delivery_outcome` on every failing job.** A failing alarm with `delivery_outcome: not_configured` is
not monitoring — it is writing a diary. The failure is real, the reader is nobody, and it will fail forever
without anyone learning. Verify the delivery destination of any job that fails before concluding the alerting
path works; "the job reports" and "someone is told" are two separate facts.

See `references/execution-history-reading.md` for the schema and read-only query recipe.

### 6. REPORT A FAILURE WITH ITS INTENT AND ITS ERROR

**Rule: every failing job is reported as `name / id / profile / INTENT / failure_streak /
last_error`** — plus one line saying what the retry did or why none was possible. Name alone is a
page with no information; intent is what makes it triageable by whoever reads it.

### 7. SAFETY — A MONITOR NEVER MOVES MONEY, AND YOU NEVER TEST ON LIVE MONEY

- A health script performs exactly one action: the read-only retry of a job's own script.
  It never reads keys, never signs, never invents a money action.
- **Never prove the heal path by re-firing a real money job.** Build a throwaway job — a script
  that exits 1 the first run and 0 afterwards, off a state file, in a scratch dir — and prove the
  heal on that.
- Registering a job in a profile's own `cron/jobs.json` is expected. Nothing else in another
  profile is in scope.

### 8. WHERE IT LIVES (paths are part of the standard)

| Thing | Path |
|---|---|
| Fleet sentinel tool (canonical) | `<your-vault>/10-Labs/agent-kit-self-tracking/cron_health_fleet.py` |
| `no_agent` wrapper registered per ring | `…/agent-kit-self-tracking/cron-health-fleet.sh` |
| INTENT registry (canonical) | `…/agent-kit-self-tracking/cron-intents.json` |
| **Debounce state (shared by all rings)** | `~/.hermes/profiles/gentech/state/cron-health-fleet.json` |
| Deployed copies (a cron `--script` must resolve inside the profile) | `~/.hermes/profiles/<profile>/scripts/` |
| Sync manifest (vault → repos + profile, md5-verified) | `…/agent-kit-self-tracking/sync-treasury-scripts.sh` |
| Per-ring sentinel job | `Fleet Cron Health Sentinel (self-healing, 30m)`, `*/30 * * * *`, `no_agent: true`, deliver → Gentech HQ |
| Nightly fleet-wide record | `~/.hermes/profiles/gentech/scripts/nightly-maintenance.py` → `00-System/nightly-reports/` |
| **HQ escalation path** | `<your-vault>/01-HANDOFFS/gentech-treasury-to-gentech/<date>.md` (append-only) + a dated line in `gentech-treasury-completions.md` |

---

## Operating it

```bash
# the cron invocation (what the registered job runs)
python3 ~/.hermes/profiles/<profile>/scripts/cron_health_fleet.py --heal --quiet-unless-bad

# right now, would it heal anything? (never delivers)
python3 …/cron_health_fleet.py --heal --dry-run

# what is failing and why it is currently quiet
python3 …/cron_health_fleet.py --show-silenced --no-quiet-hours

# the whole fleet, machine-readable
python3 …/cron_health_fleet.py --json

# one ring only
python3 …/cron_health_fleet.py --profiles gentech-treasury

# after adding jobs: seed intents for anything unrecorded (curated entries are never overwritten)
python3 …/cron_health_fleet.py --emit-intents

# make the next run speak again about a known problem (ops)
python3 …/cron_health_fleet.py --no-debounce          # once
python3 …/cron_health_fleet.py --reset-state          # forget everything
```

## Pipelines — stringing jobs together (Hermes ships four primitives we do not use)

**Measured 2026-11-22 across 84 jobs on 4 seats: `context_from` used 0 times, `monitor_script` 0 times.**
Every job was an island. The same scan also showed the suspicion was WRONG that six jobs re-derive the
same facts — only one file is read by more than one scheduled script, and it is a credential. **So wiring
jobs together is a new capability, not a cleanup. Do not go looking for mass duplication to fix.**

| Primitive | Mechanism | Use it for |
|---|---|---|
| `context_from: [job_id]` | that job's latest output is injected into the prompt (8,000-char cap) | chaining — A collects, B processes |
| `monitor_script` / `monitor_url` | cheap source runs before the agent each tick; **identical bytes suppress the run**, changed bytes inject `MONITOR CHANGE DETECTED` | gating — wake only when something moved |
| `{"wakeAgent": false}` as the last stdout line | agent skipped entirely: no LLM run, no delivery | cost — a tick that says nothing |
| `continuity: true` | the job's own previous output in its own prompt | dedupe — don't report it twice |

**`monitor_script` is incompatible with `no_agent`** — a gate can only guard an agent run. The CLI
(`hermes cron create`) has no `--context-from`; use the `cronjob_manage` tool, whose `context_from` and
`monitor` parameters are the only way in.

**Call it a PIPELINE, not an "intelligent cron".** A pipeline is dumb and ordered — producer emits data,
consumer has one fixed job, gate decides if the consumer runs at all. "Intelligent" invites the belief
that the job decides things, which is precisely the property you cannot audit.

### The rules

1. **The producer must not know who reads it.** A job that writes *for* a consumer becomes two jobs that
   must change together.
2. **The gate must be byte-stable.** One timestamp in the output turns the gate into a job that always runs.
   Prove stability by running it twice and comparing `md5sum`, not by reading it.
3. **The consumer must be able to refuse.** A pipeline with no refusal path is an autopilot.
4. **A deterministic step writes; a model only proposes.** If a model's output is applied unverified, the
   pipeline is a coin flip with a receipt. Require a machine-checkable contract — see the coverage map below.
5. **If both jobs read the same file, do not chain them.** Two readers of one number will eventually
   disagree about it; that is worse than duplication.
6. **Name the contract in the consumer's prompt.** The producer's output shape is an API — if it changes,
   the consumer breaks silently.

### The one working example (2026-11-22)

```
e51346809d3b  Memory Dietician      15 12,17 * * *  no_agent   producer: measures, proposes, writes nothing
0be4588b6090  Memory Consolidator   45 12,17 * * *  AGENT      consumer: monitor gate + context_from
```

**Why a model is correct here and wrong almost everywhere else:** `USER.md` holds facts about the user, and
"facts about the user are not a size decision" — no regex can merge them. `MEMORY.md` already had a
deterministic hand (`memory-relieve.py`); `USER.md` had none and sat at 96% of cap.

**The guard is a COVERAGE MAP, and it is arithmetic, not trust.** The model returns which input entry
indices merged into which output entry; every index 1..N must appear in exactly one entry.

```
{"target": ".../USER.md",
 "entries": [{"from": [1,2], "text": "merged..."}, {"from": [3], "text": "kept..."}]}
```

`<agent-home>/scripts/memory-merge-apply.py` refuses a gap (`indices [3] appear in NO output entry`) and
refuses a duplicate (`index 1 appears in entry 0 AND entry 1`). **A silent deletion cannot pass, because
the indices stop adding up before anything is written.** It then backs up, archives the pre-merge text,
ledgers before/after hashes, and rolls back if the post-write re-read disagrees.

### Anti-patterns for pipelines

- **Chaining two jobs that read the same source.** Coupling without a removed problem.
- **A gate whose output includes a timestamp or a duration.** It fires every tick and the gate is decorative.
- **Applying a model's merge without a coverage contract.** You get a shorter file and a silent fact loss.
- **Reading the producer's prose as if it were data.** Ask for JSON with a fixed shape, or the consumer
  parses a paragraph.

## Anti-patterns (each one cost real time)

- **Counting `status: failed` as "broken jobs".** The recorder writes an alerting non-zero exit and a real
  crash to the same column, so a dashboard built on `status` alone reports a working monitor as infrastructure
  failure — and the reader then learns the dashboard is noise. Split them by reading the error text.
- **Assuming a failing job has a listener.** `delivery_outcome: not_configured` on a failing job means the
  alarm has been failing into a void, possibly for days. Check delivery on the job, every time.
- **Repeating an unresolved failure on every tick** — 48 messages a day for one problem, and the
  founder learns to ignore the channel. Alert once per distinct problem; re-arm on success.
- **Trusting the sentinel's immediate re-fire for a weekly job.** An immediate retry clears a lagging
  RPC; it does not clear a rate limit. A weekly job that fails is dark for a week — give the wrapper its
  own bounded wait sized to the recovery time, then refuse loudly.
- **A monitor whose output nobody reads** is a diary. Read `last_status`/`last_error` or do not
  claim to monitor.
- **Exiting non-zero on an alert without self-exemption** → the sentinel becomes the permanent
  failure it can never heal (live example: the treasury sentinel flagged an agent-prompt job,
  exited 1, and was itself the next failing job with `failure_streak=1`).
- **Reporting a retry that could not happen** on an agent-prompt job — say `no script`.
- **Treating "I could not read the list" as healthy** — the blindness failure this standard exists
  to prevent.
- **Letting the debounce state be per-ring while four rings alert** — you get 4 different rooms
  reporting the same problem, each of which then goes quiet on its own. One state, one voice.
- **A new file not in the sync manifest** never reaches the executed copy; it looks written and
  does nothing. Enrol the tool, the wrapper and the registry together, then verify md5.
- **Skipping disabled jobs blindly** — `enabled: false` hides both deliberate retirement AND a
  broken job we paused in panic. Distinguish them by `paused_reason`; report the latter as
  `PAUSED_BROKEN`.
- **Moving the classification checks below the heal call** — a refactor that reorders `is_self()`
  or `PAUSED_BROKEN` after `heal()` can re-fire a paused or non-idempotent money job. Pin the
  ordering with a test that targets the heal **call site**, not the function definition.
- **Reading a vestigial status field as run history.** `last_run: None` on 89 of 93 jobs read as a
  fleet-wide outage; the field is simply never written in this version — **a status field nobody
  writes is not evidence of anything, in either direction.** Before declaring a defect from a
  config field, find where the system ACTUALLY records the event (the execution history, or the
  scheduler's last-tick age — a tick seconds ago is the direct answer to "is anything firing at
  all"). And check the UNIT of any datetime column before interpreting it: values clustering near
  1970/1980 are a DURATION read as an epoch.
- **Merging two jobs because they share a source.** Same SOURCE ≠ same job: run both side by side and
  diff their actual OUTPUT before consolidating — one may be the producer whose dump file the other
  consumes (a pipeline, not a duplicate), and the merge deletes half of it. And check whether the
  consolidated capability already exists under a different name before building it — the report you
  are about to propose may already run.
