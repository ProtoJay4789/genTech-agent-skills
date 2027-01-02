---
name: cron-report-legibility
description: Use when a cron job reports items needing a human decision.
metadata:
  hermes:
    tags: [cron, reporting, queue-routing]
    related_skills: [cron-truth-layer, cron-health-standard]
---

# Cron report legibility — say WHAT, not just WHERE

## When to use

Load when building or fixing any cron job whose output is a human-facing decision list (inbox
reports, queue routes, "needs your attention" blocks), especially when routing items into
<the user>'s queue.

A cron report that names a repo, number, or URL without stating the requested action forces the human
to re-derive the ask from raw data on their phone. The job's whole value is deriving it. These rules
apply to any recurring job whose output is a human-facing decision list.

## Rules

1. **Every row that asks for a human decision states the decision, per row.** Fields: WHAT IT IS (the
   item's own title, fetched — never a truncated guess), WHAT I NEED (the exact action: merge/decline/
   withdraw/nudge/answer), WHY IT MUST BE THEIRS (e.g. token on that repo is read-only by design),
   the LINK, and the last word on the thread. A bare "need you" + URL is a defect.
2. **The queue-routing section must cover every item class that needs human hands, not just the class
   it was originally written for.** When adding a decision class to the report, add it to the queue
   route in the same edit; verify by diffing the report's "needs you" block against what the queue
   section actually lists — a mismatch means an item reached the chat but never the queue.
3. **Test a delta-gated job honestly: clear the state file to force a full report, then restore the
   state file byte-for-byte afterwards** — the delta gate must not be reset as a side effect of the
   test. Verify both modes: full report renders all sections; restored state → silent (0 output) on
   unchanged rows.
4. **After fixing a cron script, run through the scheduler AND directly** — the scheduler run proves
   the job entry accepts the change; a direct (or forced full) run is the only way to see the new body
   when nothing changed since last run.
5. **Fetch the item's title before summarizing it** — titles in listing APIs truncate; the per-row
   "what it is" must be the full title or a faithful paraphrase read from the item itself.
6. **Record fixes in the completions handoff with evidence**: forced-run output, restored-silence,
   queue read-back. Unverified script edits are not done.
