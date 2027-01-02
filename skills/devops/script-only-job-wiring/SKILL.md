---
name: script-only-job-wiring
description: "Use when a cron job must also produce a file or audio."
version: 1.2.0
author: gentech-treasury
license: MIT
metadata:
  tags: [cron, script, wiring, delivery, no-agent]
  hermes:
    tags: [cron, script, wiring, delivery, no-agent]
    related_skills: [cron-health-standard, cron-drift-deploy-invariants, duplicate-skill-merge]
---

# Wiring a step into a script-only job

## When to Use

- A scheduled job already runs correctly and **should also** produce something it does not: a rendered
  file, an audio briefing, an attachment, a second notification.
- A job has been "healthy" for days while a human keeps doing part of its work by hand.
- You are about to change a job's wrapper script, or add a second step to one that already has `exec`.

## The governing fact

**A `no_agent: true` job has no memory.** It runs its wrapper, delivers stdout, exits. There is no agent
in that path to remember a step, so **any step that exists only in someone's habit does not happen** — and
the job still reports `last_status: ok`, because nothing it did was wrong. It was incomplete in a way no
status field describes.

**Rule: when a job "should also do X", put X inside the wrapper.** The wrapper is the only place the
sequence exists. A prompt on a job that has no prompt is not an instruction, it is a comment.

**The inverse is worth doing on purpose: a prompt on a `no_agent` job is the only place the job's SCOPE
survives** — write it even with no agent to read it. One job, one question, with the neighbouring jobs that
own the other questions named by name, so the next session adding a check reads the boundary before
duplicating it.

## The exit-code contract — `1` means BROKEN, never "I found something"

**Hermes script-only semantics:** `exit 0 + output` → delivered verbatim · `exit 0 + empty` → silent tick ·
**any non-zero → "error alert delivered."**

So the code space is:

| code | means | use for |
|---|---|---|
| **0** | the job ran | **clean OR findings.** Findings go on **stdout**, never in the exit code |
| **2** | could not read | UNKNOWN — the input was unreadable, so no verdict may be given |
| **1** | *never* | a script-only job must not exit 1; it is indistinguishable from a crash |

**Why this matters more than it looks:** a monitor that exits 1 on a red finding **pages a human as if the
script broke on every successful run** — and a guard that always goes red is not a guard. A gate that
cannot go red is equally useless. The contract is what makes red means red: **exit 0 + a printed finding**
is a working guard reporting news; **exit 2** is a guard admitting it cannot see.

**An overloaded code that defaults to healthy is worse than no code.** `2` is not yours alone: **`python3`
exits 2 for "can't open file"**, and a wrapper that maps *your* `2` (findings, or UNKNOWN) to `exit 0` thereby
maps *python's* `2` (the tool does not exist) to `exit 0` as well. The job then records a clean run every
period, forever, while the tool never executed once. Before interpreting any exit code, **assert the instrument
exists** (`[ -f "$TOOL" ]`) and exit a distinct code — 3 — when it does not, so "ran and found something", "could
not read the input", and "could not find the program" are three different numbers. Falsify it: point the wrapper
at a seat with no tool and confirm it does NOT return 0.

**Implement it in the wrapper, not only the tool.** The tool should already follow 0/2 (no 1); the wrapper
is where the silence policy lives:

```bash
out=$(python3 "$TOOL" 2>&1); rc=$?
[ "$rc" -eq 2 ] && { echo "⚠️ COULD NOT READ (UNKNOWN, not a pass)"; echo "$out"; exit 2; }
[ "$rc" -ne 0 ] && { echo "🔴 SCRIPT BROKEN (exit $rc); results unknown, not clean"; echo "$out"; exit 2; }
[ -n "$out" ] && { echo "$out"; echo "Findings are not breakage — exit 0 on purpose."; }
exit 0
```

**`deliver: local` has no alert path, so decide where the alarm lives before you pick the code.** A job that
only saves its output writes a nonzero exit into run history, where nobody reads it — so either point the job at
a **verified** channel, or accept that the artefact is the alarm: have the wrapper write ONE state file
(`<agent-home>/backups/<what>-state.txt`) on any finding and delete it when clean, and exit 0 so the run reads as a
successful report rather than a nightly failure. **Pick one deliberately and write which one in the job's comment
header** — a guard that pages nobody and a guard that cries failure every night are both muted within a week.
Do not point an alert at a transport you have not seen deliver; an unverified channel is worse than a file,
because it makes the absence of an alarm look like the absence of a problem.

**The tool must print nothing when clean** (empty output = silent tick) and print only the failing rows
when not. Printing a full PASS table every run trains the reader to ignore the message.

## Procedure

1. **Read the job record before editing the script** — `script`, `no_agent`, `prompt`, `schedule`,
   `deliver`. An empty `prompt` with `no_agent: true` means the script is the entire job.
2. **Back up the wrapper first** (`cp wrapper wrapper.bak-<what>`), then **use a targeted edit**, not a
   rewrite — an existing wrapper may carry comments and exit-code contracts you would silently drop.
3. **Decide per step whether it is BLOCKING or BEST-EFFORT, and encode that explicitly.**
   - Essential step first; check its exit code; exit non-zero **before** the optional step if it failed.
   - Optional step compares against the essential output: on failure print
     `⚠️ <step> FAILED — <essential output> above is complete` and **leave the job's exit status alone**.
   - **A cosmetic failure that turns into a failed job teaches its reader to ignore real failures.**
4. **Never leave `exec` on a step that is not last.** `exec` replaces the shell, so a second step added
   later never runs — silently, with no error, forever. Convert to a plain invocation plus an explicit
   exit-code check the first time a job gains a second step.
5. **Emit the delivery token the job's delivery layer understands** (an attachment path marker, a JSON
   field) **and also print a human line naming the file and its size**, so a run whose attachment was
   dropped is still legible in the transcript.
6. **Run the WRAPPER, not the tool it wraps.** A tool proven by hand says nothing about the entry point.
   Assert on real output: the file exists and is non-empty, the token is present, the exit code is the
   one you designed.
7. **Then confirm the SCHEDULED run**, not the manual one. Delivery-layer behaviour (whether an
   attachment marker is honoured, whether the message arrives as a file or a path string) is only proven
   by a fire the scheduler itself performed. Until that has been observed, report it as unproven — do not
   upgrade "the script emits it" to "you will receive it".
8. **Record the wiring in the job's own comment header** — what was added, why it was missing, and what
   the failure mode is if the step is dropped again.

## Pitfalls

- **A job whose script CRASHES is indistinguishable from a job with nothing to report.** When a job has
  been quiet, read `last_error`, not only `last_status`. Prefer a job that fails loudly to one that
  returns an empty success.
- **Silence is not evidence of a step running.** If a scheduled job has produced no artefact for days and
  the humans have not noticed, assume the step is not wired and check the wrapper's last line first.
- **A tool with an exit-code contract must not be piped before its status is read.** `cmd | head` reports
  the downstream command's status, so a refusing gate reads as success. Capture the code, or read the
  tool's `--json` decision field.
- **Don't add a second job to cover the missing step.** Two schedules for one artefact means two
  frequencies that can disagree; wire the existing job.
- **`--script` must resolve inside `profiles/<seat>/scripts/`, not a shared tools directory.** Job creation
  rejects a canonical tool that lives elsewhere: *"Script file not found: ~/.hermes/profiles/<seat>/scripts/<name>.py.
  Create it in … first."* Keep the canonical logic where it belongs and place a thin wrapper — or a copy — in the
  seat's own `scripts/` dir, then create the job and **read the record back** to confirm the resolved path. The
  scheduler validates against its profile root, not against your working directory.
- **Pass the script as a BARE FILENAME, and create with the right subcommand.** Two shapes the CLI rejects, and
  both fail before anything is scheduled:
  - an **absolute or `~` path** for `--script` → *"Script path must be relative to ~/.hermes/profiles/<seat>/scripts/.
    Got absolute or home-relative path"*. Pass `x402-signal.sh`, not `~/.hermes/profiles/<seat>/scripts/x402-signal.sh`.
  - **`hermes cron add --schedule "…"`** — there is no `add`/`--schedule`; the verb is **`create`** and the
    schedule is a **positional first argument**: `hermes cron create "50 15 * * *" --name … --script name.sh
    --no-agent --deliver origin`. Confirm the interface with `hermes cron create --help` rather than guessing from
    another scheduler's grammar.
  - **There is no `enable` — the verb is `resume`.** Turning a paused/disabled job back on is
    `hermes cron resume <id>`; `hermes cron enable` returns *"'enable' is not a `hermes cron` command"*. The
    subcommand list is `{list,create,add,edit,pause,resume,run,cancel,remove,rm,delete,status,runs,history,
    incidents,notepad,doctor,tick}` — note both `create`/`add` and `remove`/`rm` aliases exist, so a verb that
    "should" be there may simply be spelled differently. **Read `hermes cron --help` before assuming a verb is
    missing**, and confirm the state change by re-reading `enabled` in `jobs.json` — not by the command's own
    success line.
  After creation, **fire it once by hand** (`hermes cron run <id>`) and confirm the run row exists
  (`hermes cron runs <id>`) — a created job is a claim, a completed run is evidence.
- **If a SECOND consumer reads this job's output, write the artefact EVERY run to a default path.** An opt-in
  flag (`--json PATH`) that no scheduled invocation ever passes leaves the consumer with a stale or absent file,
  and a consumer with no input reports an ABSENCE as a finding — one such queue produced *"36 new failure modes"*
  that were in fact unreadable records. Default the dump path inside the tool, keep the flag only as an override,
  and make a failed write loud on stderr while leaving the job's exit status alone.
- **A dependency the wrapper needs must be resolvable from the wrapper's working directory.** `cd` into
  the profile dir before invoking the tool, or a config/key file read by relative path resolves against
  the scheduler's cwd and the step fails only when scheduled.
- **Never derive a profile/seat path from the script path by counting `dirname`s.** Passing the script path
  through two nested `dirname` calls is correct only when that path is absolute; invoked as `scripts/foo.sh`
  the two calls collapse to `.`, the seat becomes `.`, and the tool path becomes
  `~/.hermes/profiles/./scripts/tool.py` — a file that does not exist, while the wrapper can still exit 0
  (see the overloaded-code rule above). Resolve through the script's real directory instead — capture
  `HERE` as the absolute directory of the script, then take the seat as the basename of its parent. **Test
  both invocation styles** — relative from the profile dir *and* absolute — because the scheduled path is
  whichever the scheduler uses and the bug is invisible in the other one.

## A SILENT script still needs a log that proves it ran

**When the tool's contract is "print nothing when there is nothing to say", an empty log is
indistinguishable from a run that never happened** — and the job's silence is exactly the state you can
never audit afterwards. So the wrapper writes a **frame on every run**, to a dated log file, and only
stdout is forwarded to the delivery layer:

```bash
LOG="$LOGDIR/$(date -u +%F).log"
out=$(python3 "$TOOL" 2>"$ERRFILE"); rc=$?          # stderr SEPARATE
{ echo "=== $TOOL $(date -u +%FT%TZ) exit=$rc stdout=$(printf %s "$out" | wc -c)B ==="
  [ -n "$out" ] && printf '%s\n' "$out"
  [ -s "$ERRFILE" ] && { echo '--- stderr ---'; cat "$ERRFILE"; }
} >> "$LOG"
[ -n "$out" ] && printf '%s\n' "$out"                    # empty stays empty = silent tick
exit "$rc"
```

- **Never merge stderr into the delivered stdout** (`2>&1`): a Python warning or a proxy retry note then
  arrives in the chat as if it were the report, on a day when the measure was clean.
- **Count BYTES, not `${#var}`** — the latter counts characters, so a multi-byte `✈️` in a 784-char body
  reads as 813 bytes and the frame lies in the one field you added to make it trustworthy.
- The frame is the difference between *"the job was quiet"* and *"nobody knows"*. Write it even when the
  delivery is a chat and the log is nobody's inbox.

## Two jobs can appear in one slot while you are still wiring it

**A sibling card on the same seat can create the same job minutes before you do** — measured: two workers
spawned for one gap put two daily fare watchers live, same script, same delivery, six minutes apart. Neither
is wrong; both together are.

- **Before creating, grep the seat's `jobs.json` for the script name and the purpose, not just the job
  name.** `hermes cron list | grep -i <topic>` misses a job whose name uses different words.
- **The tiebreaker must be a measurement, not seniority.** Run the fleet's quiet-hours audit (or the
  equivalent schedule conformance check) against both expressions and keep the one that passes; a job
  that fires in the quiet window is the one that loses, whoever created it first.
- **Retire the loser by DELETE, not pause** (`hermes cron remove <id>`) — a paused job can be
  re-persisted by the running scheduler from its in-memory copy; a deleted one cannot. Then re-read
  `jobs.json` to confirm only one remains.
- **Leave the sibling's file on disk and tell their card.** Comment on the other card with the ids, the
  measured reason, and which job satisfies its acceptance — do not edit or delete a file another live
  session is still writing, and do not let a DM or a chat message be the only record.

## Related

- `cron-health-standard` — whether the job is *watched* (health, debounce, heal). This skill is about
  whether the job *does what it claims*.
- `cron-drift-deploy-invariants` — script deployment paths, copy drift, and data-file resolution.
- `duplicate-skill-merge` — promoting a changed skill from one seat to the fleet.
