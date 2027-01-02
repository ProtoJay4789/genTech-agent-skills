---
name: dep-watch
description: "Use when tracking upstream repos, packages or skills for updates."
version: 1.0.0
author: GenTech Labs
license: internal
tags: [dependencies, upstream, versions, skills, cron, fleet]
metadata:
  hermes:
    tags: [dependencies, upstream, versions, skills, cron]
    related_skills: [fleet-compatible-skills, cron-health-standard, build-queue-maintenance, skills-update-check]
---

# Dependency watch — is my copy of the world current?

## When to use

- A tool, SDK, CLI, plugin or **third-party skill** you depend on ships a release and you need to know before it costs you.
- You are preparing a change and must state which version you are actually running.
- Someone asks "do we keep an eye on that repo?" — the answer should be a register entry, not a promise.

## The failure this exists to prevent (measured)

`@meteora-ag/dlmm-pro-sdk` published **0.2.0 on 2026-12-18** while a seat had **0.1.4 installed** — six days behind, on a
release that added the exact feature an entry plan depended on. Nothing was watching npm: the **docs page** and the
**pool depth** were being watched, and **neither is a release feed**.

> **A venue check asks "does the world still work?" A version check asks "is my copy of the world current?"**
> Only the second catches a feature you are waiting for. Keep both; they fail in different ways.

## Two numbers, always — never one

| number | where it comes from | why it is required |
|---|---|---|
| **have** | the package's own `package.json` **on disk** | the registry cannot tell you what you are running |
| **wants** | the registry / latest release / latest tag | the disk cannot tell you what exists |

**"0.2.0 is out" is a headline. "0.1.4 installed · 0.2.0 available · released 2026-12-18" is a job.** Record the **release
date** beside the number — a version without a date cannot say how long you were behind.

## The register

Add one dict per source in `scripts/dep_watch.py`. Kinds:

- **`npm`** — installed in a profile's `node_modules` (give `prefix` if not the root). **This is the one that catches SDK gaps.**
- **`npm_global`** — a CLI; `have` from `<bin> --version`.
- **`github`** — a repo whose latest release/tag and last push matter. **A push is not a release** — report both, believe neither alone.
- **`skill`** — a third-party skill dir; `have` from its frontmatter `version`. **Record the commit you imported at**, or there is nothing to compare.

**`seats: [...]` restricts an entry to those seats.** Absent = every seat. **A treasury-only SDK entry must not make an
unrelated seat report a false gap** — verify by running the tool with `HERMES_PROFILE_DIR` pointed at a second seat and
confirming it *skips* rather than errors.

## The queue step — the row IS the automation

`scripts/dep_to_queue.py --queue <build_queue.json>` turns a gap into one build-queue row carrying `dep_package`,
`dep_installed`, `dep_available`, `dep_released`, `dep_file`, `dep_checked` as **fields**. Then a human runs it:
**install → re-read the `.d.ts` → rebuild and diff the instruction list → re-test → close the row.**

Two properties make it safe on a schedule, both proven rather than asserted:

1. **Idempotent by key stored in the row** (`npm:<pkg>@<version>`), so a re-run cannot duplicate.
2. **A gap that closes marks its own row `superseded`** — a queue that only grows is a queue nobody trusts.

**`build_queue.json` is a top-level list with mixed int/str ids and hand-curated formatting: append by brace span, verify by
re-parsing and by row COUNT (expected N+1), never `json.dump` the whole file.** An empty list needs its own branch — the
comma rule does not apply, and a splice that assumes a preceding element produces `[,\n{…}]`, which fails to parse and
looks like a disk problem rather than a code one.

## Wiring

- **Run it weekly**, and **make the queue step fire even when the watch is silent**: a version gap is exactly the change
  that produces **no venue breakage** — the pools keep working while the SDK behind them does not.
- **Exit 0 / 2 only.** `2` means could-not-read; it must never be reported as "no updates".
- **It installs nothing.** `--bless` adopts current reality as the baseline, and is run **only** when the fleet is
  deliberately on the current version — never to silence an open gap.

## Pitfalls

- **A failed read is `COULD NOT READ`, never `current`.** Unknown is never up.
- **A lockfile is not an installation.** Read the package's own `package.json`.
- **A repo push precedes a release by days.** Do not tell anyone a feature landed because the repo moved.
- **A skill with no `version:` in its frontmatter cannot be watched** — say so rather than reporting it clean.
- **Do not watch everything.** One entry per thing a change in which would change what you *do*; the register's value is
  that every line can be routed to a file that must be re-tested.
