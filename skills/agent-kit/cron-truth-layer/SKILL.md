---
name: cron-truth-layer
description: "Universal data verification pattern for cron jobs — every job verifies truth before acting. Catches stale data, config drift, and API failures before they cause wrong decisions."
tags: [cron, preflight, verification, truth, data-freshness, agent-kit]
trigger: "When creating or updating any cron job that reads data files, API responses, or config. Also when debugging stale data issues in existing cron jobs."
related_skills:
  - ../stateful-alert-monitoring/SKILL.md  # uses preflight for alert gating
  - ../dca-rebalance-handler/SKILL.md  # needs fresh price data
version: 1.6.0
author: Gentech
---

# Cron Truth Layer — Universal Data Verification

## Probe and counter false-negatives

- **Name probe artifacts WITHOUT a leading dot.** Sync and scan tools skip dotfiles by convention, so a
  `.probe` file that never arrives proves nothing about the pipeline — the tool ignored it on purpose, and
  the false negative reads exactly like a broken sync. Probe with a visible filename and clean it up in
  the same run.
- **Verify a counter's INPUT POPULATION before trusting its verdict.** An idle/quiet verdict derived from
  an empty `items` list counts a run that moved real files as silence — the parser returned nothing and the
  counter read that as "nothing happened". Compare the counter's raw inputs against an independent signal
  (the mover's own log lines, the destination's mtime) before declaring a system idle. An empty input list
  is a parse failure wearing an idle verdict.
- **Check for a SECOND INSTANCE of the same job before diagnosing the job's logic.** Two syncs racing the
  same destination defeat each other's locks and produce symptoms (partial moves, stale counters) that
  look like bugs in one instance.
- **Identify a report by a CONTENT marker only the real report carries — never by "newest file in the
  folder".** Any shared report folder can gain a co-tenant writer (a small router/notice file lands beside
  the real report); the newest-file rule then reads that every run, so the check prints UNKNOWN forever
  while the actual report sits one file over. Match on a marker blind to filename and extension.
- **Do not collapse whitespace before a malformed-text regex.** Two identical adjacent words in a TABLE
  are two cells (columns), not a typo — collapsing spacing erased the only evidence of which it was.
  Run prose-defect checks on an uncollapsed copy and skip duplicate words separated by 2+ spaces.
- **Count by the unit that CARRIES the ID, not the unit you assumed.** A record may be a `##` heading with
  the ID in a trailing comment while the `- ` bullets under it are only sub-notes; splitting on bullets
  counted sub-notes as records and reported an absurd "unidentified" figure for weeks. Before counting
  stamps, locate where the stamp lives in the file's grammar and make the block grammar follow it.

## Core Principle

**Every cron job must verify data freshness before acting on it.** Stale data causes wrong decisions. The truth layer catches this before it happens.

## Scope first: which jobs need this at all — the three-tier triage

**Do not apply the truth layer to every job. Triage by what a job READS, and say which tier each is in.**
Applying a User-Agent and a throttle handler to a script whose only input is a local file is decoration —
words that look like safety and change nothing — and a standard that pads itself with theatre stops being
trusted where it matters.

| tier | who | what it needs |
|---|---|---|
| **A — network / shared quota** | reads an API, another service, or a quota shared with other jobs | identifying User-Agent · throttle treated as a **boundary, not a transient** · says `INCOMPLETE` when it could not look |
| **B — local input, human-facing output** | reads only local files/state but prints numbers or advice a person acts on | one rule: a missing input prints `UNKNOWN` / `NOT RUN`, never `0`; add a prose fact-check where it recommends an action |
| **C — local, mechanical, self-verifying** | backups, syncs, sweeps, restores | **nothing.** Its failure is visible on its own face. Listed so nobody "fixes" it |

**The graduation rule makes it durable:** a tier-C job becomes A or B the moment it grows a network call or a
human-facing recommendation. That is the trigger — not a schedule, not a rewrite.

### Measure the job, not the file that launches it

**Half of a mature cron fleet is two-line wrappers.** A grep of the wrapper reports "no network, no UNKNOWN" —
true of the wrapper, false of the job. Measured: a naive pass found **8** network jobs; resolving each job to the
file it actually invokes found **14**. **Resolve a job to the executable before judging it** (follow the `.py`
path in the wrapper), and follow shared-transport imports the same way: a job that calls `gh_get()` from a guard
module inherits that module's User-Agent, and a per-file grep will call it a gap that does not exist.

### The checker's vocabulary is part of the checker

A job that prints **`ABSTAIN`**, **`UNMEASURED`**, or "could not reach" has done the right thing even if it never
types `UNKNOWN`. Measured: a conformance checker flagged a well-written monitor as a gap purely because of the
word it chose — the monitor's wording was better than the checker's. **Match a vocabulary, not one blessed token**,
and print the matched word so the reason is auditable. The same rule applies to the job's exit codes (see the
0/1/2/3 convention below): the meaning lives in the code and the message, not in a display layer.

**And run the conformance check itself as a job**, silent when tier A has zero gaps, speaking only on a gap —
never on a clean night. A checker that reports the same clean banner daily trains its reader to skip it.

### A finding must be CLOSEABLE — an unclosable count trains the reader as hard as a clean banner

The mirror of "silent when clean": **every state a monitor can report needs a recorded exit**, or its
number becomes wallpaper. Two measured shapes: a proof checker reported "N rows carry no handle" forever
because "checked — no public handle can exist" and "nobody has looked yet" were folded into one number
(the first is a COMPLETED audit, the second is the only actionable state); and a handoff SLA treated
`## Receipt` as an acknowledgement but never as a close, so answered-and-closed notes counted open
forever. **Give every reported state an exit** — at minimum: clean · CLOSED with evidence · RECORDED
unverifiable (checked; state WHY no handle can exist) · MISSING (nobody has looked — act on these).

**Closing must read STRUCTURED state, never a keyword guess.** Before inventing a heuristic ("does the
file mention REVISED / CORRECTED / a date?"), grep the corpus for the convention that already exists —
measured, 39 notes already carried structured `## Receipt` blocks the heuristic never looked at. Keyword
heuristics fail OPEN in two measured ways: any date anywhere in a body counts as acknowledgement (the
record mentioned the current date for an unrelated reason, so every correction was auto-excused), and
one unrelated "CORRECTED" anywhere in a file excuses all future corrections to it forever.

**Prove the monitor in BOTH directions before trusting it.** Plant the defect and assert it FIRES; record
the close and assert it goes SILENT. Every silence in the planted-defect test was a real bug (an early
`break` that skipped the remaining candidates, a marker outside the search window, the fail-open date
rule above) — none of which a clean-run test can reveal. A monitor tested only on clean data has never
been shown to work; one tested only on defects has never been shown to go quiet.

**Confirm the checker's VANTAGE before citing its clean.** A drift checker reported zero drift while
several seats' file hashes differed — it compared different directories than the ones measured. Verify
the paths the checker reads against the paths you measured before quoting its clean report as evidence.

### Verifying the verifier — aggregators, and faults classified vendor-side

**An aggregator must verify its producers still exist and are producing BEFORE it rules on their
output, and a fault must be proven vendor-side (second route on the same host) before the wrapper's
exit code records it.** Full rules — measured failure shapes, the supersession ordering, and the
exit-code treatment of a classified vendor outage — live in `references/aggregator-and-vendor-faults.md`.

## How It Works

### The Preflight Script (`~/.hermes/profiles/gentech-treasury/tools/preflight.py`)

Every cron job should call this before doing real work:

```python
import subprocess
subprocess.run(["python3", "~/.hermes/profiles/gentech-treasury/tools/preflight.py"], 
               capture_output=True, timeout=15)
```

Or for job-specific filtering:
```python
subprocess.run(["python3", "~/.hermes/profiles/gentech-treasury/tools/preflight.py", "--job", "data-freshness"], 
               capture_output=True, timeout=15)
```

### Built-in Validators

| Validator | What It Checks | Threshold |
|-----------|---------------|-----------|
| `data-freshness` | Key data files aren't stale | defi-data.json: 2h, position tracker: 24h |
| `position-sync` | Config files match position tracker | Auto-corrects drift |
| `git-state` | No stuck rebases or detached HEAD | Auto-fixes |
| `vault-sync` | Vault has no uncommitted changes | Warns only |
| `api-health` | Critical APIs are responding | DexScreener, AgentScan |

### Output Format

- ✅ Silent = all checks passed
- 🔍 Header = issues found (printed to stdout)
- `[validator-name] message` = specific issue

## Reference: Handoff Truth Check (LIVE — built Aug 29, 2026)

**Where:** embedded in `${PROFILE_DIR}/scripts/handoff-watcher.py` (`verify_truth()` + helpers).

**What it does:** every watcher run cross-checks OPEN handoff claims against the vault brain and reports drift as a stateful `🔍 TRUTH CHECK` block. Two validator classes:

1. **Memory-posture claims** — a `*memory-posture*` handoff naming a lane is re-measured against that lane's actual profile MEMORY.md (lane→profile map: labs→gizmo, treasury→Treasury, pixel→pixel, gentech/hq→gentech). Below 85% = "claim stale, safe to resolve."
2. **Queue-reference claims** — `#N` refs in handoff text are checked against `scripts/build_queue.json`:
   - *Stale claim* (any age): handoff says waiting/blocked/needs-<the user> on #N while brain shows shipped/done/cancelled/dropped. This direction is HIGH-VALUE and low-FP — it caught DataHub #30 + Keeperhub #1 listed open in the Aug 26 nightly-build report after both had shipped.
   - *Hallucination claim* (≤2-day-old files, ≤2 refs per line only): handoff claims #N shipped/completed while brain says pending.

**False-positive guards (paid for with real FPs — do not remove):**
- Multi-ref digest lines (`#50, #8, #9, #73 shipped`) are ambiguous — hallucination-direction skipped when >2 refs on a line, because "shipped" may grammatically attach to only some refs.
- The queue RENUMBERS as items ship. Historical handoffs cite dead numbers (Aug 13 `#71` was FrameForge; `#71` today is Sovereign Model Router) — hallucination-direction restricted to ≤2-day-old files.
- First sweep found 19 findings; 1 was a real FP pair from exactly these two traps.

**Key principles (<the user>'s architecture, his words):** handoffs are quick work messages; the vault is the source of truth — the brain holds the extended context (Mess Hall considerations, Green Room ideas/specs, per-group folders). The watcher reports drift only; the receiving agent resolves against the brain. Read-only flagging, no auto-edits from the checker.

**Silent-failure lesson from the build itself:** the truth pass was initially wrapped in a bare `try/except: []` that swallowed a tuple-unpacking crash (find_open yields 3-tuples, not 2) — the layer silently did nothing while appearing green. Rule: verification layers must print their own failures to stderr. A verifier that fails silently is worse than no verifier.

## Reference: Operational Monitor Pattern

A health-check-first, multichain-aware operational monitor is documented in `references/multichain-operational-monitor-pattern.md` with the live example at `${PROFILE_DIR}/scripts/revenue-monitor.py`.

This extends the preflight principle: verify ALL deployed services are up before trusting wallet or payment data, scan across multiple chains, then report infrastructure readiness alongside financial metrics.

## Pattern for New Cron Jobs

When creating a new cron job that reads data:

1. **Call preflight first** — catch stale data before it matters
2. **Check data age** — if file > threshold, flag it
3. **Compare sources** — if config ≠ on-chain, auto-correct
4. **Banner stale data** — make it impossible to miss in output

### Example: Stale Data Banner

```python
import os, time

DASHBOARD_PATH = "(GitHub repo, not on this host: gentechlabs.github.io/)DeFi/defi-data.json"

def check_data_age():
    """Returns age in hours, or 999 if missing."""
    try:
        mtime = os.path.getmtime(DASHBOARD_PATH)
        return (time.time() - mtime) / 3600
    except Exception:
        return 999

# In your report:
age = check_data_age()
if age > 2:
    print("🚨 **STALE DATA** — report may be inaccurate")
elif age > 1:
    print(f"⚠️ Data age: {age:.1f}h")
```

### Example: Config vs On-Chain Verification

```python
def verify_range(on_chain_range, config_range, tolerance=0.02):
    """Auto-correct if drift exceeds tolerance."""
    drift = abs(on_chain_range[0] - config_range[0]) + abs(on_chain_range[1] - config_range[1])
    if drift > tolerance:
        print(f"⚠️ RANGE MISMATCH: on-chain [{on_chain_range}] vs config [{config_range}]")
        # Auto-correct config
        return on_chain_range  # use on-chain as truth
    return config_range
```

## Data Source Hierarchy

When multiple sources disagree, use this order:

1. **On-chain data** (blockchain is always truth)
2. **Position tracker** (<the user> updates on rebalance)
3. **AAE config** (fallback)
4. **Dashboard JSON** (reader output)

## Adding Custom Validators

Create a Python file in `~/.hermes/profiles/gentech/scripts/validators/`:

```python
# ~/.hermes/profiles/gentech/scripts/validators/my_check_validator.py   <!-- ⚠️ EXAMPLE (verified 2026-11-17): this tool is not present on this host. Do not assume it runs. See build-queue #108. -->
def validate():
    """Return issue string if problem found, empty string if OK."""
    # Your check logic here
    return ""  # empty = all good
```

The preflight auto-discovers all `*_validator.py` files in that directory.

## Auto-Fix Layer

The preflight now auto-fixes safe issues (see `auto-fix-preflight` skill):

| Issue | Auto-Fix? | How |
|-------|-----------|-----|
| Uncommitted vault changes | ✅ | `git add -A && git commit && git push` |
| Stuck git rebase | ✅ | `git rebase --abort` |
| Detached HEAD | ✅ | `git checkout main` |
| Config drift | ✅ | Auto-correct from on-chain data |
| Stale data | ⚠️ | Flag with banner, don't delete |
| API key expired | ❌ | Needs human decision |

**Pattern:** Detect → Fix → Verify → Report

## Common Anti-Patterns in Cron Scripts

These bugs recur across script fleets. Check for them in every audit.

### Anti-Pattern 0a: A masking rule that reaches across lines eats the evidence

**Bug:** A regex that strips inline code (e.g. `` `[^`]*` ``) also matches NEWLINES, so one stray backtick in a
cited source swallows everything up to the next backtick. A 20k-char ledger collapses to 5k, and a number that
sits verbatim in the cited file vanishes from the evidence — the gate then reddens a job for a number the file
actually contains. A masking rule that reaches across lines is a **data-loss bug wearing a cleanup costume**.

**Fix:** Mask single-line spans only (`[^\n`]*`), and keep a self-test control that plants a stray backtick in a
source and requires a number on a LATER line to still trace.

### Anti-Pattern 0b: The gate keeps no receipt of its own

**Bug:** A validator's report exists only on the path that prints it (stdout), and a cron's stdout may be
trimmed to a preview — so the evidence a job WAS gated cannot be read back from the gate, and every "verified"
claim needs a hand-run second pass. The receipt lives outside the thing it receipts.

**Fix:** The wrapper that runs the gate appends one machine-readable line per invocation (slug, exit code,
sources, output path, passed/failed lists) to a run log, AND echoes the full report to stderr so it rides the
cron log. Same rule as any durable write: the receipt has to outlive the thing that printed it.

### Anti-Pattern 1: `[SILENT]` Leak to User

**Bug:** Scripts with `no_agent: true` print `[SILENT]` to stdout when suppressing output. Since stdout goes directly to Telegram, the user sees `[SILENT]` as a message.

**Fix:** Empty stdout — just `return` or `sys.exit(0)` without printing anything.

```python
# ❌ WRONG — leaks "[SILENT]" to Telegram
if nothing_changed:
    print("[SILENT]")
    return

# ✅ CORRECT — empty stdout = nothing delivered
if nothing_changed:
    return  # or sys.exit(0)
```

**Where to look:** Any script using `no_agent: true` that has debounce/suppression logic. Search for `print.*SILENT` or `print.*suppress`.

### Anti-Pattern 2: Hardcoded Config Drift

**Bug:** Scripts embed position data (range, shape, position_usd, milestones) as hardcoded dicts. When the position tracker config gets updated (rebalance, shape change), these scripts keep using stale values.

**Fix:** Load from the config file at runtime with fallback defaults.

```python
# ❌ WRONG — stale after first rebalance
POOL = {
    "range_low": 6.30,
    "range_high": 6.55,
    "shape": "bidirectional",
    "position_usd": 44.74,
}

# ✅ CORRECT — reads live config, falls back to defaults
CONFIG_FILE = "~/.hermes/profiles/gentech/state/lfj-aae-config.json"

def load_pool_config():
    defaults = {"range_low": 6.04, "range_high": 6.196, "shape": "curve", ...}
    try:
        with open(CONFIG_FILE) as f:
            cfg = json.load(f)
        pos = cfg.get("position", {})
        return {
            "range_low": pos.get("range", {}).get("low", defaults["range_low"]),
            "range_high": pos.get("range", {}).get("high", defaults["range_high"]),
            "shape": pos.get("shape", defaults["shape"]),
            "position_usd": pos.get("total_usd", defaults["position_usd"]),
        }
    except Exception:
        return defaults

POOL = load_pool_config()
```

**Where to look:** Any script with a `POOL = {...}` or `POSITION = {...}` hardcoded dict. Also check milestone tiers — they evolve (Scout → Raider → Warlord → Fisher → Sovereign).

### Anti-Pattern 3: Path Resolution Under Non-Standard HOME

**Bug:** `os.path.expanduser("~")` uses the `HOME` environment variable. Under Hermes profiles, HOME is set to the profile's `home/` subdirectory (`${PROFILE_DIR}/home`), NOT `/root` and NOT the profile root directory. This causes `~/.hermes/scripts/` to resolve to `${PROFILE_DIR}/home/.hermes/scripts/` — a three-level-deep nested path that doesn't exist.

Two common patterns that fail:

| Pattern | Resolves To (bogus) | Actual Path |
|---------|---------------------|-------------|
| `expanduser("~/.hermes/scripts/config.json")` | `${PROFILE_DIR}/home/.hermes/scripts/config.json` | `~/.hermes/profiles/gentech/scripts/config.json` |   <!-- ⚠️ NOT PRESENT (checked 2026-11-17): this file does not exist on this seat. Do not assume it; verify before relying on it. -->
| `expanduser("~/.hermes/profiles/gentech/secrets/token")` | `${PROFILE_DIR}/home/.hermes/profiles/gentech/secrets/token` | `${PROFILE_DIR}/secrets/token` |

The second pattern is especially insidious — the path already contains `.hermes/profiles/gentech/` which makes the expanded path doubly nested and the error message harder to correlate with the source.

**Fix:** Use absolute paths for scripts that run under Hermes profiles. Never use `os.path.expanduser()` in a script that runs as a cron job under a profile.

```python
# ❌ WRONG — resolves to wrong path when HOME=${PROFILE_DIR}/home
CONFIG = os.path.expanduser("~/.hermes/scripts/config.json")
TOKEN = os.path.expanduser("~/.hermes/profiles/gentech/secrets/github-token")  # doubly nested!

# ✅ CORRECT — absolute path works regardless of HOME
CONFIG = "~/.hermes/profiles/gentech/scripts/config.json"
TOKEN = "${PROFILE_DIR}/secrets/github-token"
```

**Where to look:** Any script using `os.path.expanduser()` that references `.hermes/`. Also check for `~` in shell commands (`cd ~/.hermes/...`) within `subprocess.run()` or `run_cmd()` — those use `HOME` too. Test by running the script under the profile environment (`echo $HOME` first).

### Anti-Pattern 4: State Flag Exists But Never Checked

**Bug:** A script writes a flag to state (e.g. `force_send`, `force_report`, `alert_override`) but the main logic never reads it. The flag accumulates in state, giving the illusion of control, but has zero effect. <the user> sets `force_send = true` expecting a report — the script ignores it.

**Fix:** After adding any state flag, grep the main logic path to verify it's actually consumed.

```python
# ❌ WRONG — flag is set but never read
def save_state(state):
    state["force_send"] = True
    # ... later, in main():
    # (no code ever checks state["force_send"])

# ✅ CORRECT — flag is consumed in the decision path
def should_send_report(state, ...):
    if state.get("force_send"):
        state["force_send"] = False
        return True, "force_send triggered"
    # ... normal debounce logic
```

**Where to look:** Any script with debounce/suppression logic. Check all `state.set()` or `state[key] =` writes against the reads in the main decision function. The `defi-lp-consolidated.py` had exactly this bug — `force_send` was written by the cron run command but `should_send_report()` never checked it.

### Anti-Pattern 5: Inference Config Drift

**Bug:** Cron jobs fail when the global inference config changes. Two scenarios:

**Scenario A: Pinned Job Drift**
- Job has explicit model/provider (pinned)
- Global config changes to different model/provider
- Hermes blocks execution to prevent running on unintended model

**Scenario B: Unpinned Job Drift**
- Job was created with a specific model (e.g., `glm-4.7`)
- Job has NO explicit model/provider saved (unpinned)
- Global config changes (e.g., new default: `stepfun/step-3.7-flash:free`)
- Hermes detects drift between "created with" and "current global" and blocks execution

**Error message:** "Skipped to prevent unintended spend: global inference config drifted since this job was created (model 'X' -> 'Y'), and this job is unpinned. To run on the new config, pin it explicitly..."

**Fix Pattern:**

```python
# 1. Check the job
cronjob(action='list')  # Look for the failing job_id

# 2. Identify current state
# - If model is null: job is unpinned
# - If model is set: job is pinned (Scenario A)

# 3. Fix Scenario A (pinned job drifted):
cronjob(action='update', job_id='xxx', 
        model={'provider': 'zai', 'model': 'glm-4.7'})

# 4. Fix Scenario B (unpinned job drifted):
cronjob(action='update', job_id='xxx', 
        model={'provider': 'zai', 'model': 'glm-5.2'})

# 5. Verify the fix
cronjob(action='run', job_id='xxx')
```

**Verification:** After fixing, check that:
```python
# Should show:
# model: glm-5.2  (or your chosen model)
# provider: zai
# base_url: null  # null means pinned, not inheriting global config
```

**Where to look:** Any cron job that failed with "config drifted" error. Check the current global config in `~/.hermes/profiles/gentech/config.yaml` under `inference:` section.

**Prevention:**
- Always pin models explicitly when creating cron jobs
- When updating global inference config, immediately list and update all active cron jobs
- For complex jobs (GLM-5.2), pinning is mandatory to ensure consistent quality
- For cost-sensitive jobs, pinning prevents accidental upgrades

**Real-world example (Jul 5, 2026):**
- Job: `5-Star Opportunity Scanner` (job_id: `71d5c3e3b245`)
- Created with: `glm-4.7` (but unpinned — not saved)
- Global config changed to: `stepfun/step-3.7-flash:free`
- Error: "Skipped to prevent unintended spend: global inference config drifted since this job was created (model 'glm-4.7' -> 'stepfun/step-3.7-flash:free'), and this job is unpinned"
- Fix: Pinned to `provider: zai, model: glm-5.2`
- Result: Job runs successfully

### Anti-Pattern 6: Partial Audit ("fix the one that's broken")

**Bug:** When one cron job has a bug, only that job gets fixed. The same bug class exists in 2–5 other scripts.

**Fix:** When you find a bug in one script, immediately grep ALL scripts for the same pattern. The audit from this session found:
- `force_send` flag set but never checked → 1 script (fixed)
- `[SILENT]` leak → 2 scripts (fixed)
- Hardcoded config → 1 script (fixed)

**Workflow:** `search_files` for the anti-pattern across the entire scripts directory. Patch all instances in one pass.

### Anti-Pattern 7: Skipping Proper Develop → Test → Verify → Troubleshoot Workflow

**Bug:** Agent makes multiple changes to scripts/configs/data sources in rapid succession without testing each change individually. When the cron job runs, it's unclear which specific change caused the issue (or if all changes together caused it).

**Fix:** Follow <the user>'s explicit workflow for cron job changes:

```
1. DEVELOP → Make one specific change
2. TEST → Run the cron job manually and capture output
3. VERIFY → Check if output is correct
4. TROUBLESHOOT → If wrong, diagnose and fix
5. RUN AGAIN → Re-test after each fix
6. AUDIT → Use stronger model if needed (GLM-5.2)
7. FIX → Apply the fix
8. PRESENT → Show working solution with real output
```

**<the user>'s requirement:** "You do all these changes and the cron job, you do a test run of the cron job, right? And you check to see if everything's right. All the things we talked about, if it's not you wanna troubleshoot, you know, run it again, audit fix, present. See what happens."

**Pitfalls to avoid:**
- ❌ Making 3+ changes before testing
- ❌ Assuming fixes will work without verification
- ❌ Skipping manual test runs when quiet hours prevent output
- ❌ Moving to next solution when current one wasn't verified
- ❌ Presenting plans instead of working artifacts
- ❌ **Testing a cron script with the interpreter and calling it verified.** `python3 script.py` and
  `hermes cron run <job>` fail *differently* — only the second exercises the job's env, arguments, model pin and
  delivery path, and only the second is what the fleet actually experiences. A script that compiles and runs
  clean under `python3` can still fail as a job (and vice versa). After editing any cron script, run it through
  **`hermes cron run`** before reporting it fixed.

**Practical application (session example):**
- Bug: Dashboard showed wrong shape (curve vs bid-ask), wrong entry price, wrong position amounts
- Problem: Multiple scripts writing to same dashboard file (race condition)
- Wrong approach: Made file read-only + updated multiple scripts + changed data sources all at once
- Correct approach: Test each change, verify output, fix only what breaks

**Test technique when quiet hours block output:**
Temporarily disable quiet hours in the script, force a test run, verify output, re-enable quiet hours:

```python
# In the script:
QUIET_START = 25  # Disabled for testing
QUIET_END = 25

# Run test:
python3 ${PROFILE_DIR}/scripts/defi-lp-consolidated.py

# Revert after test:
QUIET_START = 23
QUIET_END = 6
```

**Verification checklist for cron changes:**
- [ ] Manual test run completed
- [ ] Output shows correct data (shape, entry price, position amounts)
- [ ] Exit code is 0 (no errors)
- [ ] Any errors in stderr were addressed
- [ ] Test reproduced the issue before fix
- [ ] Test confirmed fix after change
- [ ] Next scheduled cron run will be monitored for confirmation

### Anti-Pattern 9: Corrupted JSON from Git Merge Conflicts

**Bug:** JSON data files (`defi-data.json`, config files, state files) accumulate merge conflict artifacts (`<<<<<<< Updated upstream`, `=======`, `>>>>>>> Stashed changes`) when multiple agents or humans push/pull from the same repo. The `git pull --rebase` encounters conflicts, and `git add -u` stages the conflicted file. Next cron run tries `json.load()` → fails with `JSONDecodeError`.

**Real-world example (Jul 8, 2026):**
- `defi-data.json` on GitHub had `<<<<<<< Updated upstream` repeated 7+ times
- Hub Nightly Sync cron failed: "Invalid JSON in defi-data.json"
- Root cause: prior process committed a file with unresolved conflict artifacts

**Crucial pitfall (Jul 13, 2026):** `=======` with trailing characters (e.g. `=======,`) bypasses `stripped == '======='` checks. The `=======,` pattern occurs when a conflict ends right before a JSON structural character like `,` or `}`. Use regex (`re.match(r'^={7}', stripped)`) instead of strict equality for detection.

**Fix: Three-layer defense in every JSON-reading script:**

```
Layer 1: sanitize_json_text()  — strip markers before parse
Layer 2: load_json_safe()      — auto-repair + write clean copy
Layer 3: pre-commit scan       — catch before push
```

**Layer 1 — Sanitize function:**

```python
def sanitize_json_text(text):
    """Strip merge conflict markers and common JSON corruption from raw text."""
    import re
    # First pass: regex strip any line starting with conflict markers
    lines_raw = text.splitlines(keepends=True)
    pre_cleaned = []
    for line in lines_raw:
        stripped = line.strip()
        if re.match(r'^<{7}', stripped):
            continue
        if re.match(r'^={7}', stripped):
            continue
        if re.match(r'^>{7}', stripped):
            continue
        pre_cleaned.append(line)

    # Second pass: handle well-formed conflict blocks
    lines = pre_cleaned
    clean = []
    in_conflict = False
    keep_side = False  # True when past ======= (keeps "theirs")
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('<<<<<<< '):
            in_conflict = True
            keep_side = False
            continue
        if stripped == '=======' and in_conflict:
            keep_side = True
            continue
        if stripped.startswith('>>>>>>> ') and in_conflict:
            in_conflict = False
            keep_side = False
            continue
        if not in_conflict:
            clean.append(line)
        elif keep_side:
            clean.append(line)
    cleaned = ''.join(clean)
    # Strip BOM
    cleaned = cleaned.lstrip('\ufeff')
    # Fix trailing commas before closing braces/brackets
    cleaned = re.sub(r',\s*}', '}', cleaned)
    cleaned = re.sub(r',\s*]', ']', cleaned)
    # Fix missing commas after conflict removal
    cleaned = re.sub(r'("\s*:\s*[^,{}\[\]]+)\s*\n(\s*")', r'\1,\n\2', cleaned)
    cleaned = re.sub(r']\s*\n\s*"', '],\n"', cleaned)
    return cleaned
```

**Layer 2 — Safe loader (auto-repairs file):**

```python
def load_json_safe(path):
    """Load JSON, sanitizing merge conflict artifacts first. Writes clean copy back."""
    if not os.path.exists(path):
        return None, f"{path} not found"
    try:
        with open(path, 'r') as f:
            raw = f.read()
        cleaned = sanitize_json_text(raw)
        data = json.loads(cleaned)
        if cleaned != raw:
            with open(path, 'w') as f:
                f.write(cleaned)  # Prevent recurrence
        return data, None
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON in {path}: {e}"
    except Exception as e:
        return None, f"Error reading {path}: {e}"
```

**Layer 3 — Pre-commit conflict scan:**

```python
def push_to_github():
    # ... copy file to repo ...
    # Pre-commit check:
    with open(staged_file) as f:
        raw = f.read()
    if '<<<<<<<' in raw or '=======' in raw or '>>>>>>>' in raw:
        clean = sanitize_json_text(raw)
        with open(staged_file, 'w') as f:
            f.write(clean)
        errors.append("⚠️ Stripped merge conflict markers before commit")
    # ... commit and push ...
```

**Where to apply:** Any script that reads/writes JSON files shared via git. Search for `json.load` across the scripts directory.

**Verification:** Test with corrupted file containing conflict markers:
```python
corrupted = '{"test": 1,\n<<<<<<< HEAD\n"val": "old"\n=======\n"val": "new"\n>>>>>>> branch\n}'
data = json.loads(sanitize_json_text(corrupted))
assert data == {"test": 1, "val": "new"}
```

### 🔴 The Sequence Vulnerability (Layer 3 Timing)

**Bug pattern:** The pre-commit scan checks for conflict markers BEFORE `git pull --rebase`, but the rebase can introduce NEW conflict markers that the scan never sees. Then `git add -u` stages those markers.

**Vulnerable flow (hub-sync-nightly.py, Jul 10, 2026):**
```
1. cp vault/file.json → repo        ← clean copy from vault
2. Pre-commit scan (Layer 3)        ← clean (file is fresh from vault) ✅
3. git commit
4. git pull --rebase origin main     ← ⚠️ REBASE can introduce conflict markers!
5. git add -u                        ← ⚠️ STAGES conflict markers!
6. git push with retry               ← 🚨 pushes corrupted file
```

The pre-commit scan at step 2 found nothing because the file was freshly copied from the vault. The rebase at step 4 conflicted with a concurrent push (POE2 build sync at 18:00 UTC). Step 5 staged everything including markers. Step 6 pushed corrupted JSON. The vault copy was correct all along — the copy-to-repo → rebase → push pipeline was the broken link.

**Detection:**
```bash
# After a failed nightly sync, check the repo file for markers:
grep -c '<<<<<<< \|=======\|>>>>>>> ' /path/to/repo/data.json
# Non-zero = conflict markers in staged file
```

**Fix: check rebase exit code, scan post-rebase, continue rebase, then push:**

```python
def push_to_github():
    # ... copy file, commit ...

    # Pull rebase first to handle remote divergence
    rebase_out, rebase_rc = run_cmd(f"cd {REPO_PATH} && git pull --rebase origin main", timeout=60)
    if rebase_rc != 0:
        # Rebase conflicted — auto-resolve with theirs (remote is fresher)
        run_cmd(f"cd {REPO_PATH} && git add -u", timeout=15)

        # ⚠️ SECOND scan: check for rebase-introduced conflict markers
        staged_file = f"{REPO_PATH}/path/to/data.json"
        with open(staged_file) as f:
            raw = f.read()
        if '<<<<<<<' in raw or '=======' in raw or '>>>>>>>' in raw:
            clean = sanitize_json_text(raw)
            with open(staged_file, 'w') as f:
                f.write(clean)
            subprocess.run(["git", "add", staged_file], check=False)
            print("⚠️ Stripped rebase-introduced conflict markers")

        # Continue the rebase (required after conflict resolution)
        run_cmd(f"cd {REPO_PATH} && GIT_EDITOR=true git rebase --continue", timeout=30)
    else:
        # No conflict — rebase autostaged changes
        pass

    # Now push with retry
    for attempt in range(push_retries):
        # ... push with retry ...
```

**Key addition over the earlier fix:** The rebase exit code is checked. On conflict, we add, scan, and **continue the rebase** with `git rebase --continue`. Without this step, the repo stays in a rebase-apply state and subsequent pushes fail. On clean exit, no extra work is needed — the rebase autostages resolved changes.

**Real-world correction (Jul 12, 2026):** The earlier fix at hub-sync-nightly.py ran `git add -u` unconditionally after `git pull --rebase` without checking the rebase exit code. When the rebase conflicted, `git add -u` staged the conflicted file, and `git push` failed because the rebase was still in progress. Added: (1) check rebase rc, (2) `git rebase --continue` after conflict resolution, (3) skip git add -u on clean rebase.

**Key insight:** The first scan (pre-commit, Layer 3) is still valuable — it catches pre-existing corruption before commit. The SECOND scan (post-add, pre-push) catches rebase-introduced corruption. Both are needed. Without the second scan, a concurrent push during the rebase window leads to silently corrupted data on the remote.

### Anti-Pattern 15: A Frozen Constant Masquerading as a Live Measurement

**Bug pattern:** A script holds a hardcoded reading in a dict it labels as measured (`MEASURED`, `CURRENT_APR`, `LATEST_BALANCE`) and prints it every run with no date. Because it is re-read each run, it reads exactly like a fresh measurement — the value never appears in the output as old. Worse, the file's own comment often *claims* the renderer warns when it is old, so the guard is assumed to exist and is never written. A comment asserting a check is not the check.

**Real-world example (Sep 21, 2026 — pool-fee-rank.py):** `MEASURED = {"blackhole-clmm|WAVAX-USDC": {"apr_pct": 47.0, "date": "2026-09-17"}}` was reprinted as the live leader on 09-19 and 09-20. The comment above it said *"the renderer now warns when it is old"* — the renderer had no such code at all. The number was 4 days stale and driving a venue choice.

**Fix — three rules, all required:**
1. **A measurement must carry its age and be disqualified by it.** Rename the constant to make the dishonesty impossible (`FALLBACK_MEASURED`), stamp rows `src=STALE`, and give a stale row a *negative* sort key so it cannot set the headline.
2. **Show it, don't drop it.** A stale row must still print, flagged `STALE`, so a broken measurement job stays visible. Silently dropping it hides the failure; silently using it fabricates a fact.
3. **A stale value must not leak into any DERIVED list.** Grep every downstream aggregate that filters on the value (here: the PURE-FEE summary and the emissions table both printed the frozen number as live). Excluding it from the ranking but not from the summaries leaves the same lie in a different place.

**The general rule:** a number without a date is not evidence. Any reading that survives longer than its refresh interval must expire on its own, or it will be quoted as current forever.

#### The two-clock rule — mtime lies, and a stale file ARGUES

**Checking `os.path.getmtime()` is only half a freshness test.** A file can be touched, copied, rsynced or
format-migrated today and still contain last quarter's numbers. **Check both clocks and require both to
pass:** the filesystem's mtime AND the document's own internal timestamp (`lastUpdated`, `as_of`, `updated_at`).

Measured: a sentiment feed had an mtime **19 days** old and an internal `lastUpdated` of **72 days** old. The
same file was scored `+1 bull` by a restored lens that never checked either — while the live board next to it
read *every asset at a lower low*. **The stale file did not merely fail to inform; it argued, and it argued
in the opposite direction to the tape.** A stale-but-present source is more dangerous than a missing one,
because a missing source returns `None` and the code path usually notices, while a stale source returns a
confident value that flows straight into a verdict.

```python
age_file = age_hours(PATH)                                    # mtime
age_doc  = hours_since(load(PATH).get("lastUpdated"))         # the document's own word
if age_file > MAX_H or age_doc is None or age_doc > MAX_H:
    print(f"UNMEASURED — file {age_file:.0f}h, contents {age_doc}h (max {MAX_H}h) → 0, not scored")
    data = None          # report the absence; never score the stale value
```

**Three requirements on that check:** (a) an unparseable or absent internal timestamp counts as STALE, not as
fresh; (b) print **both** ages so the reader sees which clock failed; (c) drop the value from scoring without
dropping the line — the output must show that a source was rejected, or the operator cannot tell a dead feed
from a quiet one. **And prefer replacing dead feeds with a source the same job already maintains** — a
lens pointed at a live 2-hourly file is worth more than a lens with a perfect staleness gate around a corpse.

#### Reachable is not true — the publication surface needs the same gate

**A 404 and a stale panel are different faults, and fixing only the first makes the page worse.** Measured: four
public dashboard fetches were repointed from a wrong repo to the right owner; every 404 cleared, and every panel
then filled with **87–126-day-old numbers** — a token shown at its July price, presented as today. Dashes look
broken and someone investigates; a plausible number looks fine, so nothing is ever investigated. **"It is
connecting again" and "it is telling the truth" are two claims, and only the second is worth reporting.**

- **The published page must state the age of its own data**, per feed, from each file's own internal timestamp
  (not the page's load time). One line of markup beats a pipeline: a page that cannot say how old it is will be
  read as live, and no amount of upstream verification fixes a reader's misreading.
- **A status badge is a claim; make it agree with the data.** A badge reading `Active — harvesting` above
  97-day-old data is worse than no badge, because the loudest element on the page is then the most false one.
- **Never hand-merge or auto-resolve a data file found with conflict markers.** Classify it `INVALID` and
  demand republication by its generator. Measured: a committed file carried **67 unresolved hunks** (201 marker
  lines) from an August stash — an old nested conflict has no correct side, so any resolution manufactures a
  number. Count the hunks (`grep -c '^<<<<<<< '`) rather than describing the nesting; "nested seven deep"
  described the top of the file and was off by an order of magnitude.
- **Classify every source, and let UNKNOWN outrank STALE in the exit code.** One row per source —
  `FRESH · STALE · ARCHIVED · INVALID · UNKNOWN/NO_TIMESTAMP` — with exit `0` all fresh, `1` stale/archived,
  `2` could-not-read/parse. **Not knowing is louder than knowing it is old**, so an unreadable source must win
  the code even when another source is merely stale. A parsed file with no internal timestamp is
  `NO_TIMESTAMP`, never fresh; a fetch failure is `UNKNOWN` with a null age, never `0` days.
- **Prove the classifier with planted negatives, not the live clean input:** old-but-parseable must read
  ARCHIVED · conflict-marker bytes must read INVALID with no age · a failed fetch must read UNKNOWN with no age
  · parsed-with-no-timestamp must not read FRESH · and the rendered report must not print "OK" for any of them.
  A runnable implementation of this whole block — stdlib only, `--selftest` plants those ten failures — is
  **`scripts/freshness-guard.py`**: `freshness-guard.py SOURCES.json [--stale-days 3 --archive-days 30]`,
  where `SOURCES.json = [{"name":…,"url":…}, …]`. It exits 0/1/2 as above, so a scheduler sees
  could-not-read differently from stale.

### Anti-Pattern 16: Measurement Stronger Than Its Method (Overclaiming Provenance)

**Bug pattern:** A script promotes a computed value to a stronger label than the method supports — `"actual accrual"` for `volume × nominal fee tier`, `"on-chain balance"` for a config value — and downstream reports then defend it as a direct observation. The number is usually *better* than the aggregator's, which is what makes the overclaim survive review.

**Real-world example (Sep 21, 2026):** `pool-fee-rank.py` printed *"Where we have an on-chain measurement of actual accrual…"* while its own source (`chain-fee-rank.py`: `fees = volume x tier`, tier read from the pool contract) computes decoded Swap volume × the **nominal** tier — **gross of protocol share**, assuming every trade paid that tier. Stronger than aggregator arithmetic (the tier is real, the volume is real) but it is not observed accrual.

**Fix:** Before writing a provenance word (measured / actual / verified / on-chain), open the file that produces the number and read its method. State the method's real limits in the same sentence the number appears in — including what is still assumed or gross. **A measurement you cannot attribute to this row is also unrankable** (e.g. one per-tier read cannot label a row that aggregates several tiers into one) — report it as `NOT ATTRIBUTABLE` rather than borrowing a neighbouring pool's value.

**The same overclaim one step further: inventing a CAUSE for a number.** A label can overstate the method
without naming one — by attributing the value to a mechanism the data cannot see. Measured: a demand report
printed `those 35 paid-route 200s are NOT purchases: 0 paid keys exist — they are free-tier keys or our own
probes`. The first clause was measured (no paid key is recorded anywhere). The second was invented: the traffic
ledger carries **seven fields and none of them is a key, plan or auth token**, so *who* was served is
unknowable from it. The cause was also wrong in the reader's hands — it was read as a fault of the job.

- **Ask which FIELD would have to exist to support the sentence.** If the answer is "none — it is inferred
  from not being something else," the sentence is not a measurement. Print the structure of the ignorance
  instead: `the ledger records no key per request, so WHO served them is not known`, and close with the
  explicit refusal — `do not read them as free-tier either — unproven`.
- **A negative is not an attribution.** "Not paid" is provable from the absence of a paid key; "therefore
  free-tier or a probe" is a second, unsupported claim. State the first, refuse the second.
- **Wording that reads as a job failure gets triaged as one.** The run table said `ok` while the message body
  opened with ⚠️ and a colon-separated indictment, so the operator's first question was whether the *job* was
  broken rather than what the *finding* was. A monitor's finding block and its failure state are different
  vocabulary layers: a finding is a statement about the world and must not borrow the shape of an error
  ("N is wrong", "X failed") when nothing failed. If the job ran correctly, nothing in the body should invite
  the question.
- **When a field is missing, file it.** The report cannot see the key because the request path never records
  it — that hole is a build row, not a wording problem. Correcting the sentence and closing the incident
  leaves the monitor permanently unable to answer the question it was asked.

### Anti-Pattern 10: Empty Dict Silently Filters All Data

**Bug pattern:** A script has a filter dict (`KNOWN_SERVICES`, `ALLOWED_SOURCES`, `TRACKED_WALLETS`) populated at declaration time but never updated. The main processing loop only handles items that match the dict — but since the dict is empty (or stale), **all data is silently discarded**.

This is different from a hardcoded stale value (Anti-Pattern 2). An empty dict filter causes *complete data loss*, not just stale data.

**Real-world example (Jul 16, 2026 — revenue-monitor.py):**
```python
# ❌ WRONG — KNOWN_SERVICES = {} means nothing ever matches
KNOWN_SERVICES = {}  # ← never populated

for tx in external:
    if tx["service"] != "unknown":  # ← NEVER TRUE
        data["revenue_by_service"][svc]["total_usdc"] += tx["amount_usdc"]
        # All revenue silently counted as $0
```

The script scanned 3 EVM chains for USDC transfers, found them, classified every one as "unknown" (since KNOWN_SERVICES was empty), then discarded them all. Total revenue was perpetually $0, not because nobody paid — but because the counting gate was locked.

**Fix: Label-based, not filter-based.** Count ALL legitimate data. Use the dict for labeling/enrichment only:

```python
# ✅ CORRECT — labels enrich, never filter
KNOWN_SENDERS = {
    # customer_address: "customer_name" (optional labels)
}

for tx in external:
    svc_name = KNOWN_SENDERS.get(tx["sender"].lower(), tx["chain"])
    data["total_revenue_usd"] += tx["amount_usdc"]  # always count
```

**Detection pattern:**
```bash
# Search for the pattern: filter dict followed by conditional that skips unknown
grep -n -A5 'KNOWN.*= {\|ALLOWED.*= {\|_.*SERVICES.*= {' revenue-monitor.py
grep -n '!= "unknown"\|not in ALLOWED\|not in TRACKED' *.py
```

**Key insight:** An empty dict that gates data processing is a time bomb. It works during initial development (no data matches because there IS no data), then silently fails forever when real data arrives. The fix is to make the dict optional/enrichment-only: the processing path must work correctly with or without it.

**Where to look:** Any script that has:
1. A dict initialized to `{}` as a filter/allowlist
2. A loop that only processes items that have a matching key in that dict
3. No fallback that handles unmatched items

Also check: `ALLOWED_SOURCES`, `TRACKED_WALLETS`, `MONITORED_CHAINS`, and any `_registry` or `_catalog` dict that gates processing.

### 🛡️ Layer 4: Vault-Fallback Recovery (NEW — Jul 15, 2026)

**Bug pattern:** Even when conflict markers are successfully stripped, `sanitize_json_text()` can leave JSON structurally incomplete. Removing markers can delete structural characters (closing `}`, `]`, or commas at the boundary of a conflict block). After "theirs" side is kept, the surrounding JSON structure may be broken — e.g., a conflict ending right before the final `}` means the surviving side ends truncated.

**Real-world example (Jul 15, 2026):** Hub Nightly Sync hit a rebase conflict on `DeFi/defi-data.json`. `sanitize_json_text()` stripped markers, but the file lost its closing `}` — 19 of 28 keys survived. Pre-push validation caught the corruption, but the script only reported the error without auto-recovering.

**Fix:** When cleaned JSON is still invalid, re-copy from the authoritative vault source (which was written before the push step), re-stage, and continue.

**Copy-paste recovery block for any push-to-github script:**

```python
# === POST-REBASE CORRUPTION RECOVERY ===
# If sanitize_json_text() stripped markers but left structurally
# incomplete JSON, re-copy from vault and re-stage.
VAULT_SOURCE = "/path/to/vault/source.json"   # adjust
STAGED_FILE  = "/path/to/repo/target.json"    # adjust

with open(STAGED_FILE) as f:
    try:
        json.load(f)
    except json.JSONDecodeError as e:
        errors.append(f"🔴 JSON invalid after post-rebase clean: {e}")
        subprocess.run(f"cp {VAULT_SOURCE} {STAGED_FILE}", shell=True, check=True)
        subprocess.run(f"cd {REPO_PATH} && git add {STAGED_FILE}", shell=True, capture_output=True)
        with open(STAGED_FILE) as f2:
            try:
                json.load(f2)
                errors.append("🔄 Re-copied from vault — valid, continuing")
            except json.JSONDecodeError as e2:
                errors.append(f"🔴 Vault copy also invalid: {e2}")
# === END RECOVERY BLOCK ===
```

**When to add:** Any script that (a) pushes JSON to a git repo AND (b) does `git pull --rebase` after commit. Insert after the post-rebase conflict scan and before `git rebase --continue`.

**Why vault is safe to fall back to:** In hub-sync-nightly.py, the update function writes to the vault BEFORE the push function runs. So the vault always has a valid, more-recent copy than the repo working copy.

**Verification that the fix works:**
```python
# After applying the fix, check the remote file is valid JSON
import json, urllib.request
sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
url = f"https://raw.githubusercontent.com/owner/repo/{sha}/path/to/data.json"
raw = urllib.request.urlopen(url).read().decode()
json.loads(raw)  # should not raise
print("VALID JSON on remote — fix verified")
```

**Full reference implementation:** See `references/json-conflict-sanitizer.md` for the complete `sanitize_json_text()` + `load_json_safe()` + `post_rebase_conflict_check()` code ready to copy into any script.

### Anti-Pattern 11: Rebase Cascade — Multi-Commit Divergence (NEW — Jul 19, 2026)

**Bug pattern:** `git pull --rebase` re-applies EVERY commit between local and remote, one at a time. When there are N divergent commits, EACH ONE can conflict. A script that handles ONE conflict with `git add -u + git rebase --continue` only survives the first — the next `rebase --continue` hits commit 2's conflict, and so on for all N. The script has no loop to handle this, so it falls through to pre-push validation with a corrupted file, then reports a push failure.

**Real-world example (Jul 19, 2026):** Hub Nightly Sync ran `git pull --rebase` finding 15 commits behind remote. Commit 1 conflicted → resolved. `rebase --continue` hit commit 2's conflict → resolver didn't run again (one-shot logic). After 13 more conflicts, the file was corrupted (only 1 of 28 keys survived). Pre-push validation caught it, blocked the push, but the repo was left in a stuck rebase state that needed manual `git rebase --abort` + `git merge --strategy-option theirs` to recover.

**Detection:**
```bash
# After a failed sync, check if rebase is still in progress:
git status | grep -q "rebase in progress" && echo "⚠️ Stuck rebase — needs abort"

# Count how many commits diverged:
git rev-list --count HEAD..origin/main
# If > 1, any ONE rebase conflict will cascade through all of them
```

**Fix for automated data sync scripts — prefer merge over rebase:**

For scripts where the data file is **fully regenerated** from an authoritative source (vault, API, on-chain), use merge with `--strategy-option theirs` instead of rebase. This avoids the cascade entirely because merge resolves all conflicts in one pass:

```python
def push_to_github():
    """Copy file to repo and push. Merge (not rebase) for automated data."""
    # ... copy file, commit ...

    # Fetch remote changes first
    run_cmd(f"cd {REPO_PATH} && git fetch origin main", timeout=30)

    # Merge with theirs — remote wins conflicts because our file
    # is fully regenerated from vault, not a user-edited document
    merge_out, merge_rc = run_cmd(
        f"cd {REPO_PATH} && git merge origin main --no-edit --strategy-option theirs",
        timeout=30
    )
    if merge_rc != 0:
        run_cmd(f"cd {REPO_PATH} && git merge --abort", timeout=15)
        errors.append("⚠️ Merge failed, falling back to rebase")
        # ... rebase logic with cascade loop ...

    # Pre-push validation
    with open(json_check_path) as f:
        try:
            json.load(f)
        except json.JSONDecodeError as e:
            errors.append(f"🔴 Pre-push JSON validation failed: {e} — data not pushed")
            return "corrupted", errors

    # Push with retry
    for attempt in range(3):
        out, rc = run_cmd(f"cd {REPO_PATH} && git push", timeout=30)
        if rc == 0:
            break
        time.sleep(30 * (2 ** attempt))
    return "pushed", errors
```

**⚠️ When NOT to use merge with theirs:** If the data file is manually curated (user edits, hand-tuned configs, editorial content), rebase preserves the user's work correctly. Only use merge with theirs when the script fully regenerates the file from an authoritative source and your version is authoritative.

**Recovery from stuck rebase cascade:**

```bash
# Check state
cd /path/to/repo
git status | head -5
# → "interactive rebase in progress; onto <sha>"
# → "both modified: path/to/file.json"

# Option A: Abort and restart (preferred — preserves nothing lost from rebase)
git rebase --abort

# Verify vault copy is valid
python3 -c "import json; json.load(open('/path/to/vault/file.json')); print('VAULT VALID')"

# Copy vault → repo, commit, merge, push
cp /path/to/vault/file.json path/to/repo/file.json
cd /path/to/repo
git add path/to/repo/file.json
git commit -m "data: sync from vault"
git fetch origin main
git merge origin main --no-edit --strategy-option theirs
git push

# Option B: Continue through remaining rebase steps (tedious, only if Option A risky)
while git status | grep -q "rebase in progress"; do
    git add -u
    GIT_EDITOR=true git rebase --continue 2>/dev/null || break
done
# If loop exited with failure: git rebase --abort and fall back to Option A
```

**The key insight:** For automated data syncs on a single fully-regenerated file, rebase is the wrong tool. Merge-with-theirs is safer (one-shot conflict resolution) and avoids cascading failures. Save rebase for user-interactive sessions with multiple manual edits.

**Where to apply:** Any cron script that:
1. Generates a data file from an authoritative source (vault, API, on-chain)
2. Pushes to a shared repo that other scripts also push to
3. Uses `git pull --rebase` before push

**Reference:** `references/rebase-cascade-prevention.md` — full pattern with recovery commands, comparison table, and merge-vs-rebase decision tree.

### Anti-Pattern 12: Stale Env Var Overrides Valid Credential

**Bug pattern:** A probe script reports a false failure because a stale environment variable (exported in the shell session) overrides a valid credential stored in a config file. The probe checks the env var first, finds the stale value, and reports failure — even though the real credential is valid.

**Real-world example (evolve-6, Jul 28, 2026):**
- `credential-health.sh` reported `github=401` every cycle
- Root cause: `GITHUB_TOKEN` env var was an expired `ghp_` token
- The valid token lived in `~/.config/gh/hosts.yml`
- `gh auth status` checks `GITHUB_TOKEN` first, so it always hit the stale one
- The evolve-5 fix removed the stale var from `.env`, but the cron session's shell still had it exported

**Fix pattern (four steps):**

1. **Check the env var** — `env | grep <VAR>` to see if it's still exported
2. **Check the config file** — the valid credential may live in a config file while the env var is stale
3. **Fix the source** — remove the stale var from `.env` so new sessions don't inherit it
4. **Fix the probe** — add `unset <VAR>` before the probe call so the current session's stale export doesn't interfere
5. **Verify** — run the probe and check the log shows the correct status

```bash
# In the probe script, before the credential check:
unset GITHUB_TOKEN  # Stale env var — valid token is in ~/.config/gh/hosts.yml
```

**Detection pattern:**
```bash
# Check if env var differs from config file
env | grep GITHUB_TOKEN
grep 'oauth_token' ~/.config/gh/hosts.yml
# If they differ, the env var is stale
```

**Where to look:** Any probe script that checks an env var before falling back to a config file. The `gh auth status` command is especially vulnerable because it checks `GITHUB_TOKEN` before reading `hosts.yml`.

### Anti-Pattern 13: Pages Deploy Verification Gap

**Bug pattern:** A cron job pushes data to a GitHub repo that serves a GitHub Pages site, but only verifies the data landed on GitHub (via raw.githubusercontent.com or the API) — it never checks that the Pages deploy actually ran. The data can be on GitHub but the Pages site serves stale content because the deploy workflow didn't trigger.

**Real-world example (Jul 20, 2026):** Hub Nightly Sync pushed `defi-data.json` to `ProtoJay4789.github.io` successfully (commit `96ac9886`, valid JSON, 15/15 sections). But the Pages deploy workflow never ran — no workflow run was created for that commit. The Pages build was stuck on a 12-hour-old commit (`831fd0642253`). The script's `verify_live()` checked raw.githubusercontent.com (404 — raw CDN issue) and gentechlabs.net (HTML — wrong deployment target), but never checked the actual Pages URL or the Pages API.

**Root cause:** The workflow is configured to trigger on `push: branches: [main]`, but the push didn't create a workflow run. Possible causes:
- GitHub Actions rate limiting (free tier has limits)
- Workflow file mismatch between local and remote
- `concurrency: cancel-in-progress: false` blocking new runs while a previous one is still "in progress" in GitHub's state
- The `pages-build-deployment` dynamic workflow (not the user's workflow) is the one that actually builds Pages — it may not have been triggered

**Fix: Add Pages deploy verification to the push function:**

```python
def verify_pages_deploy(repo_owner, repo_name, token, expected_sha, timeout=120):
    """Poll GitHub Pages API until the deploy matches expected SHA or timeout."""
    import time, urllib.request, json
    
    api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/pages/builds"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    deadline = time.time() + timeout
    while time.time() < deadline:
        req = urllib.request.Request(api_url, headers=headers)
        resp = urllib.request.urlopen(req, timeout=10)
        builds = json.loads(resp.read().decode())
        if builds:
            latest = builds[0]
            if latest.get("status") == "built" and latest.get("commit", "")[:12] == expected_sha[:12]:
                return True, None
            if latest.get("status") == "built" and latest.get("commit", "")[:12] != expected_sha[:12]:
                # Deploy ran but for a different commit — ours hasn't been picked up yet
                pass
        time.sleep(10)
    
    return False, f"Pages deploy did not complete for {expected_sha[:12]} within {timeout}s"
```

**Integration into push_to_github():**

```python
def push_to_github():
    # ... copy, commit, merge/pull, push ...
    
    # After successful push, verify Pages deploy
    if push_rc == 0:
        time.sleep(5)
        deploy_ok, deploy_err = verify_pages_deploy(
            "GentechLabs", "gentechlabs.github.io", 
            token, expected_sha, timeout=120
        )
        if not deploy_ok:
            errors.append(f"⚠️ Pages deploy not confirmed: {deploy_err}")
            errors.append("  Data is on GitHub but Pages may serve stale content")
            errors.append("  Manual fix: push an empty commit or trigger workflow_dispatch")
    # ...
```

**Detection pattern:**

```bash
# After a push, check if the Pages build matches your commit
curl -s -H "Authorization: token $GITHUB_TOKEN" \
  "https://api.github.com/repos/GentechLabs/gentechlabs.github.io/pages/builds?per_page=1" \
  | python3 -c "import json,sys; b=json.load(sys.stdin)[0]; print('Built:', b['commit'][:12], 'Status:', b['status'])"

# Compare with latest local commit
git rev-parse HEAD | cut -c1-12
# If they don't match, the deploy didn't run for your commit
```

**Where to apply:** Any cron script that pushes to a GitHub Pages repo and relies on the Pages site being up-to-date. Add after the push step, before live verification.

**Key insight:** `raw.githubusercontent.com` and the Pages CDN (`*.github.io`) are different services with different caches. A 404 from raw.githubusercontent.com does NOT mean the data isn't on GitHub — it means the raw CDN hasn't picked it up. The Pages deploy is a separate workflow that must be verified independently. The script should check BOTH: (1) the data exists on GitHub (via API), and (2) the Pages deploy ran for the expected commit.

**⚠️ raw.githubusercontent.com 404 for main branch (Jul 21, 2026):** Even the `main` branch URL can return 404 when the file is confirmed on GitHub via the API. This is a raw CDN propagation issue, not a data problem. The three-layer verification chain is:

1. **GitHub API blob content** (definitive, no cache) — `curl -s -H "Authorization: token $GH_TOKEN" "https://api.github.com/repos/owner/repo/contents/path/file.json?ref=main"` — if this returns valid data, the file IS on GitHub
2. **GitHub Actions build status** — confirm deploy ran for the expected commit
3. **raw.githubusercontent.com** — best-effort, treat 404 as "CDN not propagated" not "data missing"

**Fix in verify_live():** Add a GitHub API verification step as the primary check before falling back to raw CDN. Never report "data missing" based on raw CDN 404 alone.

### Anti-Pattern 14: The Sync Verifies the Files but Not the Prose About the Files

**Bug pattern:** A sync/verification job confirms the artifacts are correct and current, and reports success — while the vault notes *describing* that work still say it is open, unfinished, or awaiting the user. The artifacts are right; the **record** is wrong. A downstream reporting job reads the prose and delivers a dead ask to the user, who is then asked to redo work already completed.

**Real-world example (Sep 14, 2026 — Resume Sync):** The résumé masters were signed off at ~01:30 and propagated to all three live surfaces by the 06:00 sync run, byte-verified. But `11-Mess Hall/considerations.md` and `00-HQ/council-minutes/` still carried the pre-sign-off text: *"3 public repos absent from the résumé… `ra2a` still missing… '15+' vs 64 actual — all need <the user>'s sign-off."* Both files are read by the delivering PA brief, so the 11:11 UTC brief printed it as item 3 of WHAT NEEDS HIM TODAY, closing with *"MY TAKE: The résumé first."* <the user> was asked to spend 15 minutes on work finished four hours earlier — and the sync job's own output had said everything was done.

**Why it is insidious:** every individual check passes. Drift detection is clean, the sync is verified, the report is accurate about the artifacts. The failure lives in the seam between "the work is done" and "the record says the work is done" — and it only manifests *downstream*, in a different job's output, hours later. The better the sync job verifies the artifacts, the more confident the prose error looks.

**Fix — closing the flag is part of the sync pass, not a separate chore.** When a task's completion is verified, in the SAME session:
1. Grep the vault for the prose that flags it open — search the *claim*, not the artifact: `grep -rn "still missing\|absent from\|needs.*sign-off\|awaiting" vault/` scoped to the topic.
2. Correct each hit to CLOSED with the proof (hashes, commit, date) — do not delete it; the record of "was open, now closed, here's why" is the value.
3. Re-grep to confirm **zero live** stale claims remain. Exclude struck-through text (`~~…~~`), `_archive/`, and dated snapshots — those are history and must not be rewritten.
4. Check the *consumers*: any file read by a delivering job (considerations → PA brief, <the user>-queue → brief, handoff notes → watchers) needs the correction before its next fire.

**Detection — run against the report surface, not the work surface:**
```bash
# Find claims that a task is still open, then check whether it already isn't.
grep -rn "still missing\|needs.*sign-off\|awaiting\|absent from" "$VAULT" --include=*.md \
  | grep -v '/_archive/' | grep -v 'brain-snapshot-' | grep -v '~~'
```
Any hit whose underlying task is verified complete is a live false ask. Each delivering cron job should treat this as a standing preflight check on its own topic.

**The general rule:** *verifying an artifact is not verifying the record of the artifact.* A vault line describing a task is **not evidence the task is still open** — it is a claim that must be re-checked against the artifact, exactly like any other data the job reads. This is the truth layer applied to the agent's own prose.

**Cross-reference:** `completion-registry` (canonical done-source) and `verify-after-every-action` (verify the effect, not the command) are the same principle at different layers: the command succeeding ≠ the task done; the task done ≠ the record updated.

### Anti-Pattern 19: A Retrieval Layer With No Budget and No Deadline

**Bug pattern:** A cron script reads a remote dataset through a chunked API. The chunk size came from a
half-remembered limit; the fetch has no retry, no alternate route, and no ceiling on how long it may take.
One transient failure on one chunk aborts the whole read — and because the script correctly refuses to report a
partial sum as a total, the job exits non-zero and the user sees a failure for a dataset that was never
truly unavailable.

**Real-world example (Oct 31, 2026 — `x402-revenue.py`):** an on-chain read of USDC transfers used
`eth_getLogs` with a single RPC and no retry. A transient hiccup produced `UNKNOWN` and a cron failure alert.
The refusal was CORRECT (an unreadable chain is not an empty one) — but the underlying read was fine minutes
later, and had been fine before. Diagnosis found three separate faults stacked:

1. **The provider list was a folklore list.** Of nine public Base RPCs, two serve `eth_getLogs` at all. The
   header comment naming only one was accurate the day it was written and had no re-measurement path.
2. **The fallback's cap was 10x wrong.** The only other getLogs route accepts **1,000** blocks, not 10,000 —
   and the error said so in a field that is easy to skim past:
   `{'code': -32602, 'message': 'invalid params', 'data': 'Block range too large: maximum 1000 blocks without an api key'}`.
   **Read the `data` field.** The human-readable `message` said only "invalid params."
3. **No retry, no fallback, no budget.** One failed chunk = whole job failed.

**Fix — four parts, all required:**

```python
# 1. RETRY the primary with backoff — this alone converts most transients into successes.
for attempt in range(LOG_ATTEMPTS):
    for url in LOG_RPCS:
        if (res := rpc(method, [span], urls=[url])) is not None:
            return res
    time.sleep(1.5 * (attempt + 1))

# 2. FALL BACK across routes, re-splitting an over-cap span into pieces the fallback can serve.

# 3. BOUND the fallback with a call budget AND a wall-clock deadline — not one, both.
budget = {"left": FALLBACK_BUDGET, "until": time.time() + FALLBACK_DEADLINE}
...
if budget["left"] <= 0:  return None      # honest failure
if time.time() > budget["until"]: return None

# 4. NAME the span that failed, so the next reader knows what could not be read.
print(f"unreadable block span {lo}-{hi} (every route failed)", file=sys.stderr)
```

**Why BOTH guards, and why the budget alone is a trap:** measured fallback calls are cheap (~0.19s each), so
400 calls finish in ~80s and a full recovery is possible. But a *dead* fallback costs the per-call **timeout**
(30s) each — 400 × 30s is three and a half hours inside a cron job. A call budget without a deadline turns a
fast honest failure into a hang; a deadline without a budget turns a bounded recovery into a slow one. Together
they keep the worst case at the deadline.

**Keep the honest-failure path reachable.** The point is not to eliminate `UNKNOWN` — it is to stop reporting
it for transients. After the fix, prove both directions with these four tests:

| test | expected |
|---|---|
| primary live | full data, exit 0 |
| **primary dead, fallback live** | **identical data** (not zero, not partial), recovered |
| all routes dead | `read_ok=False`, bounded time, exit 2 |
| the **job** (`hermes cron run <id>`) | `last_status: ok` |

**The middle row is the one that matters.** A fallback that returns *something* is not proof; the proof is that
it returns the **same** thing. Compare counts and totals, not just exit codes.

**Generalisation:** any external read — RPC, indexer, paginated API — needs retry, an alternate route, and a
ceiling on both *attempts* and *elapsed time*. **Test the negative: kill the primary and confirm the answer is
unchanged; kill everything and confirm you still say "I don't know."** A retrieval layer you have only ever seen
succeed is not a verified retrieval layer.

### Anti-Pattern 17: A Check That Cannot Match the Artifact Reports Green

**Bug pattern:** A verifier's pattern — regex, grep, date format, path template — cannot match the text it is
supposed to police. It finds nothing, calls that a pass, and the pass is reported as a fact. No exception is
raised, so nothing is ever investigated. This is the same class as Anti-Pattern 15 (frozen constant) and the
silent `try/except`, one layer up: the *instrument* is blind, not the data.

**Three real instances, all found by asking "could this check have failed?" rather than "did it fail?"**

1. A parity guard's chain-line regex was `Networks?:\s*([^\n]+)`, but the served line is `- **Networks**: …`. The
   regex matched nothing, `check()` returned 0 problems, and the guard declared our public surface in parity
   **over a wrong chain list** — for days, silently, including a cron fire that delivered nothing.
2. An error-log monitor grepped for `25/Sep/2026` (the **access**-log date form). nginx's error log stamps
   `2026/09/25`, so the count was **always 0** — and `error.log: 0 entries` was reported as a clean reading
   while the file held ~190 entries.
3. A probe that checked a pair of paths counted them together and reported "two paths that do not exist, all
   404" — while one of the two served `200` correctly. The grouped counter could not express the real answer.

**Fix — the known-positive test, before any green is believed:**

```bash
# Every verifier needs a positive control: feed it the shape it is meant to catch.
grep -c '25/Sep/2026' /var/log/nginx/error.log   # 0  <- pattern can never match
grep -c '2026/09/25'  /var/log/nginx/error.log   # 193 <- the real instrument

# And exercise the detector against a synthetic positive, not just the live clean input:
python3 verify.py --selftest   # must include a case that MUST go RED
```

Rules that follow:

- **Know your log's date format per file.** nginx `access.log` = `DD/Mon/YYYY`; nginx `error.log` = `YYYY/MM/DD`.
  The same for any two artifacts from one product — never reuse one's format in the other's pattern.
- **A regex that matches 0 lines is a failed check, not a passing one.** Assert the match count is non-zero
  (or that the line it needs was found) and say so, before interpreting the absence of problems.
- **Never report a negative result from a check you have not seen produce a positive.** If you cannot
  construct a positive control, print `UNCHECKED` — that is a truthful state; `clean` is not.
- **Fix the detector AND the repairer.** A filter applied in `check()` (e.g. ignore `HTTP 402` when counting
  services) is invisible to `repair()` if the repair path loops its own patterns without it — which is how a
  doc's `HTTP 402 pay-per-call` got rewritten to `HTTP 14 pay-per-call` by the very tool checking it.
- **Aggregate last, per-key.** Grouping two keys (two paths, two hosts, two methods) before comparing hides
  the case where they disagree. Diff and count per key; group only for the summary line.

**Generalisation:** *a verifier that cannot fail is worse than no verifier, because its green is trusted.*
When reviewing any verification code, the first question is not "does it find the bug?" but "what would it
have to see to say RED — and can its pattern actually match that?"

#### The false red: an incomplete reference table, or a default that hides the gap

AP17 is the instrument that cannot match and reports green. Its twin **reports red for something that is not
wrong**, because its own lookup table is missing an entry. Measured twice in one surface audit: a parity check
compared a published list of service names against an internal name→key map that lacked one entry, so a
surface that was **correct** was reported as advertising one service short; and the generator that builds the
same surface fell through to a title-cased default for the unmapped route, publishing a name in a form the
comparison could never match. Two failures that read as one defect on the surface, and both are defects in the
map.

- **A comparison between two sets needs both mapping tables proved complete first.** An unmapped member on
  either side renders as a disagreement that does not exist, and it is indistinguishable in the output from a
  real one. Print the unmapped names (`names not in MAP: [...]`) as their own finding, separate from the set
  difference — the two need different repairs.
- **A generator must fail on an unmapped key, not title-case it.** `MAP.get(k, (k.title(), ""))` turns a
  missing entry into a plausible-looking value, which is worse than a crash: the surface stays wrong silently
  and only a downstream comparison can see it. Enumerate the map's keys against the source of truth in the
  same run.
- **When a monitor says a surface is wrong, check the monitor's map before editing the surface.** Rewriting
  the surface to satisfy an incomplete map makes the surface agree with a bug, and the next correct value
  trips the same check.
- **Prove both directions after the fix:** the real disagreement must still go RED (un-map the entry again and
  confirm the failing exit code), and the clean run must go silent. A check repaired by weakening it is
  indistinguishable from one deleted.

### Anti-Pattern 18: The Check Answers an Easier Question Than the One Asked

**Bug pattern:** The verifier *can* fail — it just fails for the wrong thing. It reads a surface that is cheap
or adjacent instead of the one that actually holds the answer, then reports that surface's result as the answer
to the question asked. Nothing looks broken: the number is real, it is just measuring something else. This is
the sibling of Anti-Pattern 17 — 17's instrument *cannot* match, 18's instrument matches something off-target.

**Three faces, one class, all found in a single fleet audit:**

1. **Wrong direction.** An ACK checker searched for the reply in the **sender's** own lane. Our own newer
   outbound notes therefore looked like replies, so 5 handoffs that had never been answered were counted as
   ACKed and a 26-day-stale lane read "clean." The reply is authored by the **target** — only
   `<target>-to-<sender>` holds it. Fixing the direction moved the real numbers (unacked 6→11, acked 13→9) and
the lane then correctly reported that it was silent.
2. **Wrong basis.** A usage monitor watched the **weekly** window (the binding limit) but computed its
   projection from the **monthly** counter over <1 day of data — and fired WARN on a fresh allowance. A forecast
   must be computed *on the window that binds*, and a rate extrapolated from a fraction of a day is noise, not a
   forecast.
3. **Wrong evidence.** A revenue report counted every HTTP 200 as a "sale," so free endpoints (`/mcp`,
   `/openapi.json`, a service index page) were printed under *"sales by service"* — the opposite of a sale. A
   status code is evidence the request was **served**; only a settled-payment line is evidence of **revenue**.

**Rules that follow:**

- **Name the direction, the basis, and the window inside the check.** Whose record proves this? Which counter
  binds? Over what interval? If the code cannot state it in a comment or a field name, the answer it produces is
  uninterpretable — and will be read as an answer to whatever question the reader had in mind.
- **Verify the values behind a bucket before interpreting the bucket.** A non-zero `unknown` / `other` /
  `unclassified` group is not evidence of demand or of coverage — it is evidence the classifier is **incomplete**.
  Dump the members and read the raw keys (user-agents, caller ids) before writing a sentence about the bucket.
- **A measurement that is correct but off-target survives review precisely because it is correct.** The dangerous
  form of a false report is not a wrong number — it is a right number answering a different question.

### Anti-Pattern 20: The Reporting Job's Exclusion List Lives in Its Own Source

**Bug pattern:** A report must subtract *us* from *them* — our own wallets, our own test accounts, our own
probes, our own IPs, our own user-agents. That exclusion set gets hardcoded as a literal inside the report.
It then fails in three ways at once, and none of them raise an error:

1. **It drifts.** Every new wallet/account/agent is added everywhere except the list, so a payment we made
   is counted as a customer. Measured: an outbound-spend wallet was missing from the set, and a transfer we
   made to ourselves printed as `customer USDC in 0.001` for weeks — a customer that was our own bill.
2. **It carries no evidence.** A bare address in source cannot be audited, so nobody ever re-checked it, so
   the drift was permanent. The set becomes folklore that everyone trusts and no one can verify.
3. **It fails UNSAFE when unreadable, if you move it to a file without a guard.** A missing or unparseable
   registry leaves the exclusion set EMPTY — so every address becomes "external" and the report prints a
   confident customer total composed entirely of ourselves. Measured: `customer USDC in 0.281000` where the
   true answer was zero, produced by nothing worse than a renamed file.

**Fix — registry as data, evidence required, and a hard UNKNOWN on read failure:**

```json
{ "wallets": { "<address>": { "label": "media wallet",
                              "evidence": "pays for outbound media generation; not a customer" } } }
```

```python
SELF, REGISTRY = load_registry()      # empty set on failure
self_total     = sum(r["amount"] for r in rows if r["from"].lower() in SELF)
print("customer total :", sum(r["amount"] for r in rows if r["from"].lower() not in SELF)
                       if SELF else
                       "UNKNOWN — registry unreadable; do NOT read as revenue")
if not SELF: print(f"registry unreadable: {PATH}", file=sys.stderr)
```

- **Every entry states WHY it is ours.** "It looked like ours" is not an entry — that reasoning is exactly
  what produces both false customers and silently-hidden ones.
- **Unlisted is `UNATTRIBUTED`, never "customer".** Print the address and the amount. That bucket is where a
  real first sale lands, so it must be visible rather than folded into a total.
- **Gate the headline figure on the registry LOADING, not on the subtraction succeeding.** A subtraction
  over an empty exclusion set always succeeds, always produces a number, and always looks plausible.

**Test the negative — it is the direction that lies.** Hide the registry, re-run, and require the job to say
`UNKNOWN`; then restore it and confirm the honest figure. This is the same discipline as Anti-Pattern 19's
"kill the primary and confirm the answer is unchanged": **a reporting job whose failure path was never
exercised is a job that has only ever told you what you wanted to hear.**

**Generalisation — the class is bigger than wallets.** Any reporting job that subtracts a population of its
own (our containers' IPs, our cron's user-agents, our test API keys, our internal account ids) holds an
exclusion list that is **a claim about the world, in code, unreviewed**. Put it in a data file with a reason
per entry, print the excluded total BESIDE the headline so the reader can see what was removed, and make a
read failure print `UNKNOWN` — because the one thing an empty exclusion set must never produce is a
confident number.

### Anti-Pattern 21: A Shared Data File That Grows Breaks Its Consumers

A data file many scripts read is a **contract**, and every consumer encodes an assumption about its shape
that has no expiry date visible to anyone. **The consumer breaks when the file gains a member — not when the
consumer changes** — so the bug appears in a job nobody touched, traced back to a producer nobody suspected.

Measured in one pass, after three records were added to a shared calendar file: a monitor crashed, and a
sibling tool was found to carry the identical fault one commit from its own scheduled run.

**Three defects that surface together the first time a record is added:**

1. **`sorted()` over tuples whose second element is a dict.**
   `sorted(pairs)` where `pairs = [(days, event_dict), …]` works until two entries tie on `days`, then Python
   falls through to comparing the dicts and raises `TypeError: '<' not supported between instances of 'dict'
   and 'dict'`. It passes every test with distinct keys, so it ships clean and dies on the first same-day event.
   **A comparator needs a TOTAL ORDER, and a dict has none.**
   → `sorted(pairs, key=lambda t: (t[0], str(t[1].get("name", ""))))` — always supply the key.

2. **Dedupe keyed on a PARTIAL identity.**
   Checking `if new["date"] not in existing_dates` silently discards a legitimate record that shares a date —
   an economic release and a civic event on the same day are two facts, not a duplicate. **A record's identity
   is its full key**, never the one field that happens to sort well.
   → `key = (e["date"], e["name"])`; assert the count added equals the count intended, not just that the
   write succeeded.

3. **`row['field']` on a member another producer wrote.**
   A required-key read turns one malformed record into a dead **job** — and a monitor that dies on row 3 stops
   watching rows 4 through N, which is precisely the outage it exists to catch. Tolerate the field, print a
   placeholder, keep running.
   → `str(e.get("code", "—"))` in display paths. Reserve hard `[]` for a schema you control end to end.

**And the rule that would have caught all three at once:** after changing the SHAPE of a shared data file,
**grep for every reader of that file and run each one**, rather than running only the producer and the one
consumer you were working on. **A producer change is a breaking change for every script that reads it, whether
or not the field you added is optional.**

```bash
# the blast-radius check, before declaring a data-shape change done
grep -rln 'economic-calendar.json\|buylist-state.json\|watchlist' "$PROFILE_DIR"/tools "$PROFILE_DIR"/scripts
# then run each hit — a crashing consumer is silent until its own schedule arrives
```

### Anti-Pattern 22: `completed` Means the Job RAN, Not That Anyone Received It

The durable run record carries a **status** — `completed` / `failed` / `running` — and **nothing about
delivery**. A job that exits 0 and writes its output is recorded as `completed` even if the message never
left the machine. **"The job ran" and "the user got it" are two different facts and only one of them is in
the table.**

Measured: a weekly report and its follow-up both showed `completed` with correct local artifacts, and the
user reported never seeing either. Verification then has to leave the run table entirely — check the delivery
artifact (the cached file, the sent message, the public URL), not the job status.

- **Never answer "did it arrive?" from `hermes cron runs`.** That answers "did it execute?".
- **`hermes cron run <id>` is the live delivery test** — it exercises env, arguments, model pin and the
  delivery path. Running the script with `python3` exercises none of the delivery layer.
- **When a delivered payload contains a media token or an attachment, verify text and attachment separately.**
  A payload that fails as a whole reports as nothing at all, and the failure is indistinguishable from silence.
- **A silence-gated job produces no message by design — so "no message" is only an error for a job that is
  not meant to be silent.** Classify the job before interpreting its absence.

**The general rule:** for any scheduled output, the proof of delivery is an artifact at the DESTINATION — a
message id, a served URL, a written file the recipient actually reads. Status codes and exit codes are
statements about the sender.

**An instrument for this, and the rules it had to obey (built 2026-12-23 on the HQ seat).** Hermes already
captures the real `message_id` from Telegram's sendMessage response and logs it at the moment of send
(`cron.scheduler: Job '<id>': delivered to <platform>:<chat> … message_id=<n>`, log clock UTC — verify against
`executions.claimed_at` before trusting it). `/opt/hermes` is root-owned, so on a seat that is not root the
send call cannot be patched; reading the engine's own confirmation is the honest capture point, and it must be
said out loud rather than implied. What the reader then owes:

- **Name the RUN, not just the job.** Store `delivery_run_at` beside the receipt and key per-run records by
  execution id; a job-level mirror without the run it belongs to lets a newer run wear an older receipt.
- **`delivered` is reserved for a confirmed id.** A send line that carries no id (the standalone lane) is
  `delivered_no_id` — a send happened, nobody proved a reader got it. Never borrow a neighbouring id.
- **Reject a malformed confirmation instead of nulling it.** A `via live adapter` line whose id does not parse
  must fail closed, or a lost id looks exactly like a lane that never had one.
- **Give every state an exit**, or the count becomes wallpaper: `delivered` · `delivered_no_id` · `failed`
  (the engine's ledger says the send errored) · `suppressed` (silence by design) · `silent` (the engine's own
  `last_run_silent`) · `no_receipt` · `unrecorded` (ran; its run row was pruned and nothing ties a send to it)
  · `historical` (pre-dates the feature).
- **Never rewrite `last_status`.** A run can be `ok` and `delivery_error: …` at once; merging them destroys the
  distinction the receipt exists to make.
- **Prove the failure direction with a fixture.** No live fleet contains a delivery failure on demand, so a
  monitor tested only on real traffic has never been shown to fire. Plant `last_status: ok` + a send error and
  assert the error is recorded with a null id.
- **Refresh on read.** Any status surface that prints receipts should sync first, then say so when the refresh
  itself failed — a stale mirror reported as clean is the same defect one layer up.

### Anti-Pattern 23: The Consumer Reads a Copy While the Writer Writes Elsewhere

**Bug pattern:** A file is moved, copied, or relocated to save space/quota. Readers are repointed to the new
location — but the **producer never agreed to move**. Code that builds its output path from its own location
(`os.path.join(os.path.dirname(__file__), "logs")`) recreates the directory at the OLD path on its next run
and writes there. Now **two files exist, both named the same, both growing** — one live, one frozen at the
instant of the move. Every check passes: the path is valid, the file parses, the mtime is recent enough, the
line count is large.

**Why it is worse than ordinary staleness:** the frozen copy is not merely old. It is a **complete, coherent,
self-consistent record of the past.** It has no gaps, no corruption, nothing that reads as missing. A report
built on it produces confident, internally-consistent numbers about a world that ended hours ago — which is
indistinguishable at a glance from a quiet period.

**Symptom to recognise:** a watcher never fires on the exact event it exists to detect; a conversion or
volume figure plateaus at a suspiciously round moment; two instruments that read "the same" dataset disagree.

**Detection — two reads, and count the delta:**

```bash
# list every candidate path with size, line count and mtime, then read again in a few minutes
for p in <every candidate path>; do
  printf '%-64s %8s lines  %s\n' "$p" "$(wc -l < \"$p\")" "$(date -r \"$p\" '+%H:%M:%S')"
done
```

**The live file is the one whose line count ADVANCES between the two reads.** A file that does not move while
the service is serving traffic is not quiet — it is disconnected.

**Fix — resolve the writer's path, do not trust the path you were handed:**

```python
# Derive the directory the way the PRODUCER does (dirname(__file__)/logs), list the writer's path FIRST,
# and fall back only if it is genuinely absent.
_CANDIDATES = ["<writer-path derived from producer>", "<the copy you moved>"]
LOG = next((p for p in _CANDIDATES if os.path.exists(p)), _CANDIDATES[-1])
```

- **Never silently pick the first existing path.** Resolve and, when the fallback is used, say so in the
  output — a fallback that is invisible is a permanent silent downgrade.
- **Before declaring a move done, grep every reader and verify each one resolved the LIVE path.** Moving a
  file is a change to every consumer, exactly like a schema change (Anti-Pattern 21).
- **Keep the moved copy only as an archive and name it so** — a second file with the live file's name is a
trap for the next reader, not a backup.

**The rule:** *a log is only "the log" if you read the path the writer actually uses.* **A report reading a
frozen log is not measuring less — it is measuring a different, dead world.**

### Anti-Pattern 24: A Branch That Discriminates Nothing

**Bug pattern:** Code carries an `if/else` whose whole purpose is to separate two states, and **both branches
produce the same output.** The condition runs, the reader believes a distinction was made, and the distinction
does not exist. It survives review because an `if/else` reads as care.

Measured: a revenue report ended with

```python
label = "UNATTRIBUTED payment(s) — payer not in the wallet registry" if not registry_ok \
    else "UNATTRIBUTED payment(s) — payer not in the wallet registry"
```

Both branches identical. So a **real customer's settled payment** and a **broken exclusion registry** printed
the same sentence. A stranger paid, the report called them an anomaly, and the one event the job exists to
detect looked like noise for hours. The user's read was exact: *"it looks the same."*

**Why it matters more than a cosmetic string:** the label is the *interpretation layer* over the number. A
metric can be perfectly measured and still be unreadable if its label collapses two states — and unlike a
wrong number, nothing about it looks wrong. The money was correct the whole time; the sentence around it lied.

**The fix — a label must PARTITION, and every state must be reachable:**

| registry | payer unlisted | what it means | label |
|---|---|---|---|
| loaded | yes | **not us, money arrived → CUSTOMER** | `🎉 N CUSTOMER payment(s)` |
| loaded | no | ours — excluded upstream | not printed |
| **unreadable** | unknown | cannot tell | `UNATTRIBUTED — registry unreadable, status UNKNOWN` |

The middle-right cell is the one that gets forgotten: **with the registry healthy, an unrecognised payer is
the positive signal, not the exception.** Do not let the honest-unknown state and the good-news state share a
text.

**Two mechanical checks, both cheap:**

1. **Read every `if/else` that assigns a display string and ask whether the two arms differ.** If they are the
   same literal, one of them is dead code and the state it was meant to name is invisible.
   ```bash
   # eyeball every conditional label in one pass
   grep -n -A2 'label = .* if .* else' <script>.py | grep -B1 -A1 'label ='
   ```
2. **Print the branch that says something GOOD.** A report whose only vocabulary is absence and anomaly has
   no way to announce success — so the first real customer arrives and is filed under "unattributed." If no
   state in the output means "this is the thing we wanted to happen," the metric has no positive class and is
   therefore not measuring anything.

**Test the negative:** force the registry-unreadable path and confirm it prints the UNKNOWN wording, then
restore it and confirm the customer wording. **Two states, two sentences** — a check with only one observable
outcome is not distinguishing them.

**Generalisation:** *a state machine that renders identically in two states is a state machine with fewer
states than it claims.* This applies to any enum-to-text mapping — severity bands, status labels, verdict
banners. Whenever a branch exists solely to name a condition, prove the names differ.

### Anti-Pattern 25: The Report Sums a Key the Producer Never Writes — and queries a window it never verified

**Two faults that both render as a plausible zero.** Neither raises, so neither is investigated, and "we earned
nothing" is a reading a reader accepts without asking how the number was computed.

**Fault A — the aggregation key.** A producer writes `amount`; the summary sums `r.get("usdc")`, which is `None`
on every row, so `float(x or 0)` yields **0.0 no matter what arrived**. The rows are correct, the read succeeded,
the total is confidently wrong. It survives every review because there is no error to see — only an empty-looking
period.

```python
# WRONG — silently 0.0 when the producer's key is named anything else
usdc = sum(float(r.get("usdc") or 0) for r in rows)

# RIGHT — one key, asserted on real data, and emitted by the producer under the name consumed
totals = [r["usdc"] for r in rows]        # KeyError on the first row beats a plausible zero
usdc = round(sum(totals), 6)
```

- **Emit and consume the SAME key**, and have the producer set it (`row["usdc"] = amount`) rather than letting a
  downstream reader re-derive it from a differently named field.
- **Assert on the first row before summing a list.** A `KeyError` at line 1 is a five-minute fix; a zero that
  ships for weeks is a wrong business fact.
- **A total of `0` is a claim, not a default.** It needs the same proof as any other number — see the known-positive
  test below.

**Fault B — the window is a unit conversion, and the constant was never measured.** A block scanner computed its
lookback as `days * BLOCKS_PER_DAY` with `BLOCKS_PER_DAY = 43200` ("≈2s blocks" from folklore). The chain actually
produced **431,952 blocks/day — 10x that** — so a query labelled *"last 7d"* covered **0.70 days** and returned
zero rows one day after a payment landed. Nothing errored; the window was simply answering a different question.

- **Derive the rate, do not state it.** Compute blocks/day from two known `(block, timestamp)` pairs in the same
  run, or resolve the start block from a timestamp. Print the rate you used next to the window.
- **When a time-windowed query returns nothing, first prove the window is wide enough** by querying for a known
  event you already have a block number for. An empty result from an unverified window is not a quiet period.
- **Prefer the absolute anchor over the relative one.** "Scan from the block of the last known settlement" needs no
  constant at all and cannot rot.

**Test the negative with a positive control inside the window**, for both faults at once:

| test | expected |
|---|---|
| plant a known settlement at a known block, query its window | the total EQUALS the planted amount |
| rename the producer's key | the run raises, never prints 0.0 |
| shrink the window to a period you know was empty | 0 — so 0 is distinguishable from a broken read |

**Fault C — the column is NULL because ITS WRITER DID NOT EXIST YET.** A field that is `None` on every row is
read as "the writer is broken" almost every time, and that reading is wrong whenever the field was added after
the rows were written. Measured: 15 delivered rows carried `tx: null` on all 15, which was reported as a live
defect — the tx-capture block had been added five days *after* the newest of those rows. **A schema field cannot
appear in data that predates it, and history is not a bug.**

- **Before reporting a uniformly-NULL column as a defect, date the writer.** `grep -n '<field>' <writer>.py` for
the assignment line and read the comment/branch around it; compare its introduction to the newest row that should
have carried it. **Newer writer than data = history. Older writer than data = a real defect.**
- **State the correct finding:** not "the writer is broken" but *"the fix is new and no qualifying record has
  occurred since to exercise it"* — which is a coverage claim, and coverage claims are falsifiable by a planted
  record.
- **Sweep the same field's OTHER effects before closing it.** The ordering that makes a failed delivery still
  leave a payment row (write the log in middleware, after the endpoint) is a separate defence that survives the
  NULL episode — check it explicitly rather than letting one retraction close two findings.

### Exit codes carry the meaning the run table cannot express

When one script exits `1` because it crashed and another exits `2` because it could not read the data and
refuses to report zero, **both appear in the run record as `failed`** — so a correct alarm is buried by
crashes that look identical, and nobody can tell a broken job from a healthy one telling the truth.

The convention, enforced at the source rather than in the display:

| code | meaning | how it should read |
|---|---|---|
| `0` | ran; findings, if any, on stdout | ok |
| `1` | the script broke | failure — investigate |
| `2` | could not read; refuses to report zero | **UNKNOWN** — a valid state, not a fault |
| `3` | blocked on a precondition | blocked, with the precondition named |

- **Never exit `1` for "could not read".** That is the false-value family wearing an exit code.
- **Print the meaning, not just the code.** Every non-zero exit should emit one line naming which of the
  above it is, so the message says it even when the table cannot.
- **Do not patch a scheduler's status vocabulary to solve this.** Expressing `warn` is an engine change; making
  the script say `UNKNOWN` in its own output is a change the script owns.

## Health Tracking + Workflow Enforcement Layer

> Tool docs for `cron-health.py` and `cron-wrapper.py` — health states, schedule registry, wrapper wiring and
> args — live in `references/health-tracking-layer.md`. Load it when wiring health tracking or the wrapper into
> cron jobs.

- **Wrapper or health-tracking infrastructure that no job uses is a workflow gap, not an achievement.** When
  creating wrapper or verification infrastructure, immediately update the existing jobs in batches (5–10 at a
  time) to call it, test each batch, and verify health data actually appears in the tracker — infrastructure
  without integration has audited as 0/N deployed.

### Anti-Pattern 26: The activity counter counts LINES, not EVENTS

A transport's change log prints **two lines per moved item** — `Uploading file X` then `Upload complete X`.
A classifier that counts matched LINES records two events per move, so every downstream threshold is wrong,
and the distortion hides completely under a success banner.

- **Dedupe by OBJECT NAME before classifying** — one event per unique item, never per matching line.
  Sanity-check the count against a hand-read of the log before trusting any threshold built on it.
- **A quiet/suppressed-output mode feeds the classifier FEWER lines by design.** If the change list is only
  printed when verbose, "no entries parsed" in quiet mode is an artifact of the mode, not evidence of
  inactivity — it must never be classified as idle. Read the data source directly, not the printed subset,
  or the suppressed mode silently disables the check.
- **A "no activity" streak must reset on any PROVEN move**, and the streak state must carry `last_moved_at`.
- **A no-activity warning is only actionable if it names the evidence boundary**: the timestamp of the last
  proven move, plus a copy-paste probe command the reader can run in ten seconds to split "genuinely idle"
  from "sync alive but counter blind". A bare "nothing for N runs" is a shrug, not a finding.
- **Verify the fix through the job's EXACT chain — wrappers and gates included — not the bare script.** A
  quiet-hours gate that swallows stdout on a quiet success makes the bare script's output and the delivered
  message different artifacts; a fix proven only on the bare script has not been proven delivered.

## For Agent Kit Users

This pattern is part of the Agent Kit trust layer. When deploying agents that make decisions based on data:

1. **Always verify before acting** — never assume data is fresh
2. **Auto-correct when possible** — don't just flag, fix
3. **Banner when you can't fix** — make stale data impossible to miss
4. **Log the verification** — prove the agent checked truth
5. **Track health** — use cron-health.py for all jobs
6. **Enforce workflows** — use cron-wrapper.py for all jobs

**Verify the OUTPUT too, not just the inputs** — `references/output-gate.md`.
