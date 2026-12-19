---
name: fleet-tool-integrity
description: "Use when trusting or restoring a fleet-wide tool or roster."
version: "1.1.0"
author: Gentech
license: internal
tags: [fleet, tooling, verification, rosters, sync, trust]
metadata:
  hermes:
    tags: [fleet, tooling, verification, rosters, sync, trust]
    related_skills: []
---

# Fleet Tool Integrity

## When to Use

Load this when you are about to **trust a fleet-wide tool's output**, **restore one from a snapshot**,
**add a seat to the fleet**, or **answer "is our fallback / roster / sync actually working?"** — and
any time a fleet tool reports success and you have not independently confirmed the effect.

A fleet tool is any script, sync, or job that acts across *every* seat: skills sync, model sync,
roster-driven propagation, health sweeps. They share one dangerous property — **when they go wrong
they usually keep reporting success.**

## The one rule

> **A fleet tool's report is evidence ONLY if the tool could have failed.**

Two failure modes both print a clean, green, plausible summary while nothing happened:

1. **It never ran** — missing from disk, crashed on startup, hung mid-pass.
2. **It ran and skipped the thing that mattered** — a frozen roster, a stale path, a no-op pattern.

To the next reader both are indistinguishable from *"no drift, nothing to do."* Every section below
exists to make one of those two failure modes impossible to mistake for a pass.

## 1. Prove the tool ran before trusting its output

A missing or broken tool does not announce itself; it produces absence of output, and absence reads
as a pass.

```bash
# exists, compiles, and ENUMERATES something before you quote its result
ls -la <tool>
python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" <tool>   # parses
python3 <tool> --check; echo "exit=$?"                                     # non-zero == do not proceed
```

- **Read the enumeration ("per seat: N") as part of the evidence.** A dry-run that lists nothing has
  proved nothing. If the tool's own output does not name the seats it acted on, it is not a report.
- **Bound every subprocess.** A tool that hangs produces the *same* silence as one that is missing,
  and you will conclude "no drift" while it sits blocked. Per-call timeouts, then compare the
  reported seat count against the seats you can see on disk.
- **A count in the summary is a claim, not a measurement.** If the tool says "N repinned" or
  "N updated", verify by reading back the artifact — tools in this class have been observed reporting
  success for work they silently skipped.

## 2. Roster drift — the failure that reports SUCCESS

**A frozen seat list fails by omission, and omission raises no error.** A tool carrying
`SEATS = [...]` works perfectly for the seats it knows and **silently skips every seat added later**,
while printing a clean summary.

This is worse than a crash: a crash is fixed the same day; a silent skip survives until someone
notices a seat is running months-old config.

Symptoms that mean *look at the roster*, not at the tool's logic:

- a seat is missing updates that every other seat received
- a seat created recently has never had a model/config/skill change applied
- two tools disagree about how many seats exist

```bash
# find every frozen roster in the fleet-tooling directory
grep -rn "PROFILES *=\|SEATS *=\|LANES *=\|for p in \[" <agents-dir>/
```

**Two fixes, in order of preference:**

1. **Enumerate from the filesystem** — the live directory is the roster; it cannot go stale.
   ```python
   for p in sorted(Path(PROFILE_DIR).iterdir()):
       if not (p / "config.yaml").exists():
           continue
   ```
2. **If a list is unavoidable, assert it.** Fail loudly when a profile exists on disk but is missing
   from the list. A roster that cannot notice a new seat is not a roster — it is a snapshot of the
   day it was written.

**When a new seat is created, wiring the bot is not the last step.** Every roster-driven tool must
learn the name before the seat is real, or it starts life silently behind the fleet.

## 3. Restoring a tool from a snapshot re-imports its era

A tool recovered from an old backup or repo snapshot carries **that snapshot's assumptions**, not
just its code. Two arrive together and both are silent:

- **Frozen rosters** — seats that did not exist when the snapshot was taken (section 2).
- **Absolute paths from a previous layout** — e.g. a home-directory path that no longer exists after a
  container/mount migration. Every run dies on the path, which looks exactly like "the tool is broken"
  rather than "the tool is old."

**After any restore, before the first run:** check the roster, resolve every absolute path against the
current layout, and prefer env-derived roots (`HERMES_DATA_DIR`, `${VAULT_DIR}`, `${PROFILE_DIR}`) over
hardcoded ones. Then run `--check` and confirm it enumerates the seats you know exist.

**Do not conclude a tool is inherently broken from a restored copy's behaviour.** Fix the era
assumptions first; a restored tool that then works was never broken, only old.

## 4. Declared vs effective — two surfaces can disagree

**A config file agreeing is not the system working.** Fleet settings often exist on two independent
surfaces: a **declared** value you can grep, and a **runtime** value the component actually consults.
They drift apart, and the declared one is the one that looks healthy.

Known pairs of this shape:

| declared (grep-able) | effective (what acts) |
|---|---|
| a fallback key in `config.yaml` | the live fallback chain the runtime tries on a rate-limit |
| a cron job's stored model | the `provider_snapshot` pinned at job creation |
| a profile's config on disk | a gateway process that snapshotted config at startup |
| an `.env` variable NAME in docs | the key VALUE actually present |

**Verify the surface that acts, then report.** For each of the above the check is cheap and the
grep-only version is misleading. Never report "we have X" from a declared value alone — say which
surface you checked.

**Corollary — a variable name is not a credential.** Notes and example configs routinely name keys
that were never installed. Before claiming a rail is available, confirm a real value exists.

## 5. A backlog is the measurement — and a per-run success hides a per-target skip

**When a long-dead propagation tool is finally repaired, the pending work it now reports is the
measurement of how long it was dead.** Capture that number as the finding and say what it means — an
accumulated backlog of changes authored across weeks is the only cheap proof, after the fact, that the
tool was not running. Do not quietly "clear" it: apply it deliberately, or report what you left.

- **A config-shaped error from a dead tool sends you after the wrong problem.** A restored tool
  reporting something like *"shared core missing"* or *"not configured"* reads as a settings fault.
  Check whether the **path it names actually exists on the current layout** before touching config —
  the message is usually the tool describing its own era, not your mistake.
- **Read a run-level "success" per TARGET, not per run.** A propagation tool that applies to the
  seats it knows and skips the rest prints `complete — N applied` while a target received nothing.
  Enumerate per target and compare against the roster on disk; one summary line is not a report.
- **Era bugs arrive in layers — fix one, re-run, read the enumeration again.** Repairing a restored
  tool's paths typically leaves its frozen roster untouched, and the partial apply that follows looks
  exactly like success unless you check each target. Expect to fix at least two things.
- **Respect a change-limit guard by slicing, never by raising the limit.** A tool that refuses a
  backlog-sized batch (`--max-changes`, a batch-review guard) is behaving correctly. Apply in
  review-sized slices per target and record what remains — raising the cap to "finish it" discards the
  one safety property that stopped a silent mass overwrite.
- **After applying, verify the artifact, not the status line.** Read the change back off one receiving
  target (the new line is present, the count matches) before reporting the fleet synced.

## 6. Propagating capability vs propagating identity

**Share everything that is a capability. Share nothing that is an identity or a memory.** A fleet is
*N copies of one agent that each remember their own work* — so skills, scripts, plugins and shared
config replicate; `SOUL.md`, `memories/MEMORY.md`, `memories/USER.md`, per-seat `cron/jobs.json` and
per-seat `.env` do not.

**Why memory is the hard exclusion:** copying one seat's memory over another's does not merge — it
overwrites what that seat learned with what a different seat happened to know. Both are lost and there
is no way afterwards to tell which was which. There is no safe "helpful" version of this.

**Prove privacy instead of assuming it.** Hash the private files across every seat; identical hashes
are the failure:

```python
for seat in seats:
    for f in ("SOUL.md", "memories/MEMORY.md", "memories/USER.md"):
        print(seat, f, hashlib.sha256(open(f"{PROFILE}/{seat}/{f}","rb").read()).hexdigest()[:12])
# N seats → N distinct hashes per file. Any duplicate pair means identity was propagated.
```

### "Share everything" has an edge where the FILE is the risk, not the knowledge

Before a blanket copy, name the files that must never fan out, and say why in the report:

- **Anything that handles a key or a wallet** — it belongs where that credential lives, nowhere else.
  A copy is a second place the secret can leak from, with none of the review.
- **Anything that reconfigures a specific seat** (bot wiring, channel prompts) — run from another
  seat it reconfigures the *wrong* agent, silently and successfully.
- **Backups, `.bak`/`.pre-*` files and directories** — copying them multiplies junk and buries the
  live file.

### Compare the SET, never the count

**Equal totals are not equal coverage.** Counts that agree (72 / 72 / 73 / 73) hid the same nine skills
missing from *every* other seat — precisely the fleet-operational ones. Compare membership:

```python
def skills(seat):
    return {os.path.relpath(r, P) for r, d, f in os.walk(P) if "SKILL.md" in f}
missing = skills("<hub>") - skills("<seat>")   # per seat, by name
```

Then decide the direction of asymmetry deliberately: a seat missing shared capability is a gap; a seat
carrying **extra specialist skills is the point** — a seat that knows nothing its siblings don't is a
duplicate, not a specialist. Keep those.

### After the copy: verify per seat, not per run

- **Files landing is not capability existing.** Parse every copied `.py` from each seat
  (`ast.parse`) — a script that fails on import is worse than a missing one, because it looks available.
- **Executability is part of the copy.** Check `os.access(path, os.X_OK)` per seat and restore `+x` on
  anything with a shebang; a uniform-looking tree can be 27/69 executable on one seat and 42/69 on another.
- **Snapshot every target before writing.** `backups/<sync>-<stamp>/<seat>/` — the only rollback you
  get, since the sync overwrites in place.

**Edit CORE, never a seat.** A direct edit to a seat's copy is silently overwritten by the next sync,
with no error on either side. That is the most common way fleet drift is created rather than fixed.

## 7. A reconcile tool that "never converges" — suspect TWO VARIANTS, not a stale baseline

**When a bidirectional sync promotes the same skill on every pass, the instinct is "the agreement hash never
updates". Test that first, because it is usually false — the writer refreshes the baseline after every copy.**
Prove it with two reads a few minutes apart: if the per-seat hashes move, the state layer is healthy and the fault
is content.

- **Compare CONTENT digests across seats yourself** (the tool's own `digest()` if you can import it). Two
  variants of one skill with the **same line count and different bytes** defeat a line-set superset test: it
  returns "content differs without a line-set explanation", and with a baseline present the tool then acts on
  whichever side matches the stored hash — `prev == core` → *"seat moved"* → promote, `prev == seat` → *"core
  moved"* → sync. **Two variants plus two baselines means the tool flips CORE on every pass, correctly by its
  own rules, and never converges.** The report reads as a bug in the loop; the bug is that the fleet holds two
  files under one name.
- **A promote that mirrors, not merges, destroys the loser.** Before reporting, look for a recoverable copy
  (a dated backup, a git mirror) and say **unrecoverable** if there is none — never reconstruct a diff you can
  no longer run. "The 318-byte variant is gone and I cannot tell you what it said" is the honest finding; a
  plausible reconstruction is a fabricated receipt for a deletion.
- **Ask upstream for the guard, in this order:** a non-superset difference with more than one seat on the other
  variant is a **review**, never an action (majority is not correctness) · a **two-strike rule** before flipping a
  target to content it has not held in the previous observation · a **pre-copy line-set check on the destination**
  so a copy that would drop lines becomes a review row · and **byte sizes in the report row**, because a digest
  alone cannot distinguish "different content" from "different length".
- **A directory read during someone else's write yields garbage line sets.** Measured: one call reported
  `+597 lines` for a file whose real delta was `+29`, unreproducible in five re-reads. If the reconcile can act on
  that reading it can mirror a **truncated file** into the shared copy. Prefer a size+mtime stability check (or a
  lock) over "it only happens sometimes".
- **Distinguish the three loop shapes before proposing a fix:** *authoring* (a seat keeps adding sections, so a
  superset promote every pass is correct and will stop when editing stops) · *two variants* (never converges —
  above) · *mid-write read* (unstable, dangerous). Only the middle one is the fleet-wide defect.

## 8. A fleet-shared script needs a CANONICAL MARKER and a check that can fail

**"Edit the shared copy, not your seat's" is a rule nobody reads at 2am.** A script that every seat execs from one
path will still be edited in a seat's tree by someone who believes it is theirs — and the result is a fork that
runs for one seat and is invisible to the others, the same shape as a hardcoded path pointing at another seat's
copy. Put the guard in the file, not in a convention:

1. **Header marker in the script itself**, above the docstring: canonical path, the exact wrappers that exec it,
   one sentence naming the fork disaster as the reason, and the command that proves it. It travels with every copy,
   so a fork carries its own warning.
2. **A `--canonical-check` mode** that exits non-zero, and checks all three surfaces:
   ```python
   here = os.path.realpath(__file__)
   if here != os.path.realpath(CANON): return 3          # 3 = this IS a fork
   for w in glob(f"{PROFILES}/*/scripts/{name}.sh"):
       if CANON not in open(w).read(): rc = 2            # 2 = a wrapper execs something else
   for f in glob(f"{PROFILES}/*/skills/**/{name}.py", recursive=True):
       if md5(f) != md5(here): rc = 3                    # 3 = a divergent copy exists
   ```
   It prints the canonical md5, every wrapper and whether it execs canonical, and every fork with `identical` /
   `DIVERGENT` — so the output is a report, not a boolean.
3. **Run it before and after every edit to the shared file.** The md5 it prints is the receipt for "one deploy, not
two copies".

- **A wrapper that execs a path is the only wiring you can verify cheaply** — `grep -c '<canonical path>'` on each
  `profiles/*/scripts/*.sh` beats reading three files.
- **Check the count of wrappers against the roster.** Four wrappers for four seats is consistent; three wrappers
  while four seats exist is a seat that will run nothing and report nothing.
- **A guard whose only signal is a comment is decoration.** The check must be executable and must be able to return
  non-zero on a real fork, proven by pointing it at a copy.

## Checklist

- [ ] Tool exists, parses, and exits 0 on `--check`
- [ ] The run enumerates the seats it acted on; the count matches the seats on disk
- [ ] Every subprocess is time-bounded
- [ ] No frozen roster — or one that asserts against the live profile dirs
- [ ] Any restored tool's paths resolve against the *current* layout
- [ ] The effective surface was verified, not just the declared one
- [ ] A count in the summary was read back off the artifact
- [ ] A run-level success was confirmed **per target**, not per run
- [ ] A repaired tool's pending-work count was captured and reported as the outage measurement
- [ ] A guard that refused the batch was respected by slicing, not by raising its limit
- [ ] Capability propagated and identity **not** propagated — private-file hashes all distinct
- [ ] Coverage compared by skill/script NAME per seat, not by equal totals
- [ ] Copied files parse and are executable on every receiving seat
- [ ] Every target snapshotted before it was written to
- [ ] A non-converging sync was traced to content variants vs stale baseline, with the state read twice
- [ ] Any content lost by a mirror copy was reported as unrecoverable rather than reconstructed
- [ ] A fleet-shared script carries a canonical marker and a `--canonical-check` that exits non-zero on a fork
- [ ] Every `profiles/*/scripts/` wrapper was confirmed to exec the canonical path, and the count matches the roster

See `references/verification-recipes.md` for the concrete probes per surface.

## Learned on gentech (merged 2026-11-24)

> Promoted verbatim from the seat that learned it. Kept separate on purpose: this is a second writer's evidence, not a rewrite of the section above.

## 1a. A scan that reports a count must prove it covered the POPULATION
**"Found zero" and "covered one page" are the same output.** When a sweep reads a paginated API, an empty
result is only evidence if you can say how much of the index you read — and the shape of the paging field
decides whether your loop terminates or silently stops after page one.
- **Read the pagination object before concluding anything.** It may return `next_page_url`, a **bare offset**,
a cursor, or `limit/offset/total` with no `next` at all. A loop written for `next_page_url` against an API
that returns `pagination: {limit, offset, total}` runs exactly once and reports a confident zero.
- **Page until `scanned == total`, then print both.** The report line is `scanned N of TOTAL in P pages`; a
count with no denominator is not a result. Same rule for a repo/file sweep: state files scanned against
files the source claims to hold.
- **Distrust your own denominator too.** Deriving a path segment by position (`path.split('/')[i]`) is the
cheapest way to build a scan that queries the wrong directory and returns a plausible number — one such
index bug reported dozens of "missing" files that all existed. Assert the segment you extracted is a value
you expect (a known seat name, a known directory), or split on a marker (`'/profiles/'`) rather than a
position, and treat a zero or a suspicious spike as evidence the SCAN is broken before believing it about
the system.
- **Zero is the most dangerous number a scan can produce**, because it reads as good news. Make the zero carry
its denominator.
- **A file over the platform's size cap loads and reads perfectly while every write against it refuses,** so
  an over-cap install freezes that skill on every seat with nothing reporting a problem. Check size before you
  propagate; the detection threshold, the extraction procedure and the refusal gate are in
  `skill-library-maintenance`.
**Corollary for the read side: a targeted sync's "nothing to sync" is not evidence the skill is missing.**
The narrow form takes the change-list identifier (`<category>/<skill>`), so passing the bare directory name
answers *"not in shared core"* for a file that is sitting right there — which reads as a failed write and
sends you to re-check work that already landed. **Run the full `--check` and grep for the name before
believing any absence claim from a filtered run.** Authoring mechanics, the size gate and the seat-vs-core
write path live in `skill-library-maintenance`; this skill only owes you the trust rule.

