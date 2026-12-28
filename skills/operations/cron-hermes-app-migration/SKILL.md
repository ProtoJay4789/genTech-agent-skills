---
name: cron-hermes-app-migration
category: operations
description: "Use when moving cron jobs off VPS profiles onto the Hermes app (desktop/mobile) as the runtime."
version: 1.0.0
author: gentech
license: MIT
metadata:
  hermes:
    tags: [cron, migration, hermes-app, vps, fleet, operations]
    related_skills: [cron-job-migration, cron-delivery-audit, cron-drift-deploy-invariants, cron-truth-layer]
triggers:
  - Moving cron jobs from VPS profiles to the Hermes app
  - Deciding whether the VPS or the Hermes app should run a job
  - Re-pointing a job's delivery away from Telegram
  - Planning a host downgrade with cron jobs in the path
---

# Migrating cron jobs to the Hermes app

## When to Use

- You are moving jobs off per-seat VPS profiles so the **Hermes app** runs them.
- You need to decide, per job, whether the VPS or the app is the right runtime.
- You are re-pointing delivery (especially off Telegram) as part of that move.
- A host downgrade puts cron jobs in the path — this skill is the checklist.

**This is not `cron-job-migration`.** That skill moves a job *between profiles on the
same runtime* and relies on a shared registry and `hermes cron`. The app is a
different runtime: it has its own scheduler, its own delivery semantics, and no
shared `jobs.json` you can edit in place. Do not hand-edit a VPS `jobs.json` and
expect the app to inherit it.

---

## The measured shape of what you are moving

144 jobs across four seats: **131 `no_agent`**, **13 agent runs**.

- `no_agent` jobs never call a model. They run a script and report. They are the
  bulk and they are the easy half — *if the script and its inputs travel*.
- 13 need an agent. Six of those carry **no model** and inherit the profile default.
  Seven name one: two are already the default (`nvidia/…`/`nous-free` — HQ reflection,
  PR watch), and **five are not** (three `kimi-k3.1-pro`/`opencode-go` department
  reflections, the CEO loop on `deepseek-v4.1-flash`/`ollama-cloud`, Mess Hall on
  `deepseek-v4.1-flash` with no provider).
- 56 jobs deliver to Telegram; 88 go elsewhere (`local`, or back to the origin
  conversation). Re-pointing delivery is per-job and mechanical — but it must be
  explicit, or a job inherits the creating session's origin and lands somewhere new.

**The trap:** a script-only job is only as good as its inputs. State ledgers, feeds
and backups usually live on the VPS. Move the cron line without the data and the job
fires and outputs stale or empty. It will not fail loudly.

---

## Order of operations

**Export first, move second, retire last.** Nothing on the VPS gets deleted until the
app has run the job cleanly for a full cycle.

1. **Export verbatim.** Copy each seat's `cron/jobs.json` — do not rebuild it from the
   manifest. A rebuilt file drifts the moment the scheduler writes a field.
   Verify: load both and compare; if any job differs in `repeat`, `last_run_at`,
   `fire_claim` or `next_run_at`, re-export. Those are runtime fields, not job
   definitions, and they are the ones that make a "identical" export not identical.
2. **Classify before you touch anything.**
   - `--agent-only` → needs a model and a key/route on the new host.
   - `--script-only` → needs the script *and* its data.
   - `--needs-key` → the shortlist of what must exist on the app host.
3. **Move the data before the cron line.** For each script-only job, list what it
   reads. Paths found in the script are a heuristic, not proof — a job can call an
   API or open a database and show no path. Verify by running.
4. **Create in the destination with an explicit delivery target.** A job created with
   no target inherits the creating session's origin. Set `deliver` and the origin chat
   deliberately; 56 jobs are currently Telegram-bound.
5. **Run once by hand with a test destination.** Confirm the output is real (not
   empty, not stale), confirm the state file the job owns is the one that moved, and
   confirm it does not write the VPS's state.
6. **Only then** disable the source job, recording the reason as `migrated` so a
   health sentinel reads it as deliberate rather than broken.
7. **Run a full cycle on the app** before calling it done. One successful run is a
   smoke test, not a migration.

---

## What "the data" means in the new architecture

If the plan is: **Google Drive for storage, GitHub for projects, Cloudflare for the
edge**, then every job's inputs must be re-pointed at that plan, not at `/opt/data`.

- Jobs reading `/opt/data/profiles/<seat>/state/` — either sync that tree to Drive
  and mount/read it, or move the ledger to the app host. Decide per job; a blanket
  "everything on Drive" usually breaks scripts that assume a local path.
- Jobs that call the VPS API (gateway, backup, audit bundles) — the VPS still exists
  after a downgrade, so these may still work. But a downgraded host is a smaller box;
  check the job's resource profile before assuming it fits.
- Jobs whose output is a file in `profiles/<seat>/state/` — that file is the job's
  memory. If it stays on the VPS and the job runs on the app, the job starts blank.

**Rule:** a job's runtime and its data's location must be decided together. Never
move the first without the second.

---

## Deciding VPS vs app, per job

Ask, in this order:

1. Does the job need a model? If no, and it is CPU/IO only → app host is fine.
2. Does it need the VPS's network position (API on localhost, a specific route, a
   token that only exists there)? If yes → VPS, or move the dependency.
3. Does it need sustained resources (memory, disk, long runtime)? If yes → the
   downgraded host may not fit; measure before moving.
4. Does it deliver to a human on Telegram? If you are leaving Telegram, this job
   needs a new destination before its next fire — not after.
5. Is it a one-off or a reminder? Those can be dropped or replaced by an app-side
   reminder; do not migrate a one-off just because the file exists.

---

## Verification (the decisive check)

Run the destination's job once by hand with a test destination, then prove three
things:

- **Output is real** — non-empty, current, and shaped like the old output.
- **State moved** — the state file the job owns grew or updated on the app host, and
  the VPS's copy did not change (or was intentionally left alone).
- **No cross-write** — the job did not touch the source's state or the VPS's
  secrets. Compare mtimes before/after, as the profile-to-profile skill requires.

Then run it again on the schedule. One run is a smoke test.

---

## What not to do

- Do not edit `cron/jobs.json` on the VPS to "make it match" the app. The scheduler
  owns that file and will overwrite you.
- Do not build a `hermes cron move` wrapper that hand-edits two registries. There is
  no such command; the migration is the steps above, run by hand, on both sides.
- Do not retire the source on the first successful run. One run is a smoke test.
- Do not assume a downgraded host fits a job because it fit a bigger one. Measure.