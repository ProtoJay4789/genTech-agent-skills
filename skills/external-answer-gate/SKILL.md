---
name: external-answer-gate
version: 1.0
author: gentech
license: internal
description: Use when drafting any external reply or PR under our name.
---

# External answer gate

## When to Use
Drafting an answer to an EXTERNAL party (GitHub comment, issue, PR review, maintainer
reply) or publishing an artifact under our name. Also governs inbound-thread monitors that
decide what external debt gets surfaced.

Standing default (<the user>'s ruling): **nothing leaves this fleet under our name — a GitHub
comment, issue reply, PR body, or review — without `sr_review.py --prose` run on the EXACT
text being sent, plus `--code` on anything that ships code.** The verdict (1=CAUTION,
3=UNAUDITED is a result, never rounded to a pass) is reported in the same turn.

## Lane 1 — REPLY (inbound comment/issue)
1. Read the whole thread, not just the alert. Identify the LAST speaker before drafting —
   `last speaker == us` does NOT mean the thread is done.
2. Build a fact block before prose — and the block is INCOMPLETE without both halves:
   * THEIR words: the opening post body and their latest comment. A block of titles, counts
     and metadata alone is not facts — on a zero-comment thread a metadata-only block left
     the entire request missing and the writer refused. The thing they asked for usually
     lives in the issue body, not the title.
   * OUR measurements, supplied separately, each labelled with how it was verified
     (repo public + licence confirmed, diff is +1/-0, submitter disclosed affiliation).
     Thread scans can read metadata; the verified numbers come from the agent's own checks.
     * A measurement quoted in a draft must be REPLAYABLE in the same session against real
     traffic — the command or call that produced it exists and runs. A fixture you
     hand-authored to test the tool is NOT a measurement: scoring test data you wrote
     yourself proves only the scorer, never the phenomenon. Claiming an observed case
     from a fixture fabricates evidence, and to a reader who cannot see your filesystem
     an unlinked fixture-scored number is indistinguishable from an invented one. If no
     live turn exists, the only honest draft is "here is a method; we have not observed
     the phenomenon" — which is usually not worth posting. Filing nothing is correct.
3. Draft → run BOTH gates on the EXACT text:
   `scripts/prose-write.py --facts <facts-file> --ask "<brief>" --json` (writer + self-gate
   on one rail, cross-model), then `sr_review.py --prose <draft-file>` as the independent
   reader. Use `draft-reply.py <repo> <num> [--facts-extra <file>] [--ask "..."]` to run
   the full motion in one command. Report both verdicts in the same turn.
4. Treat `NO-REPLY` as a SUCCESS outcome, not a crash: it means the measured facts do not
   support a reply. Route that thread to a DECISION (nudge, close, or go measure something)
   — never pressure the writer into inventing prose.
5. **Drafts are ours, sending is <the user>'s.** Present, never post, unless explicitly told.
6. Cost rule: both gates on anything that leaves under our name; skip only on throwaway
   internal checks, and SAY SO when skipped.

## Lane 2 — CODE (issue → PR)
1. Confirm write access on the target repo BEFORE building a patch — a token with only
   `pull: true` cannot open PRs; discovering that after building wastes the whole draft.
2. Jr builds on a branch → `sr_review.py --code --focus` → tests → open PR with the verdict
   in the PR body.
3. **NEVER auto-merge.** The fleet deliverable is "PR opened with verdict attached"; merge
   is the human's call. A closed PR with no comments is silence, not a rebuttal.
4. Before contributing to another's repo: read CONTRIBUTING.md and recent closed PRs first.

## Thread-state rules for inbound monitors (feed both lanes)
- A state field derived from a CONSTANT can never change and can never report change. Derive
  status from kind × age band (unanswered: speaks at 7d/30d) or last-comment content.
- Split "we answered and they went quiet" from "we owe them": our last comment ASKS a
  question → AWAITING THEIRS (surface at ≥10 days); our last comment is a bare
  acknowledgment → stay silent. Auto-nagging polite strangers destroys the relationship.
- When our last comment redirects to a new repo/account (repo retirement, migration), the
  thread is closed HERE — surface "conversation moved to X" as a note, never silently drop
  it, and check the new location for continuation and follow-up debt.
- "Did we act?" is answered by READING our own last comments (size, question mark, what we
  promised), not by the monitor's state machine — monitors classify, humans decide.

## Pitfalls
- **PRIOR-ART SEARCH BEFORE DRAFTING — search the CLOSED items and read the DECISION, not the label.** <the user>'s
  rule: *"we always want to read and verify what the open issues say… eliminate doing something that has already
  been done."* Measured: both times it was run, it killed a draft that would have been a duplicate or would have
  re-opened an already-WON argument.
  ```
  search: repo:OWNER/NAME <topic> is:issue            # already asked?
  search: repo:OWNER/NAME <topic> is:pr is:closed     # already BUILT and accepted?
  then read the last HUMAN comment on the closest hit — did a maintainer approve it?
  ```
  WHY: a `not_planned` label and a bot-closed-but-APPROVED PR look identical in a list and mean opposite things —
  a staleness bot closes passing PRs, so only the decision comment separates "rejected" from "accepted, then
  aged out". A maintainer's approval on a stale-closed PR is the most useful fact in a repo, and it is invisible
  to anyone reading only open issues. Filing a duplicate under our name burns credibility; re-arguing for
  something already approved burns more.
- Parse a tool's own structured report; NEVER infer its outcome from the exit code alone.
  A gate tool's exit codes can encode verdicts (draft produced but rejected; refusal by
  rule) rather than crashes — inferring "no output" from rc threw away a real draft and
  invented a crash where the tool had made a correct judgement. Read the JSON/status field.
- A draft must not say "I checked" unless the check is IN the draft — the reader asks
  'can the recipient verify this?', and the self-gate passes what the independent reader
  blocks precisely because the facts feel present to the writer. Quote the check or drop
  the sentence. This is why two readers, not one: the self-gate and the independent gate
  disagree on exactly the drafts most worth catching. Where a repo link is impossible
  (our code not published), the quoted artefact itself — the actual tool output, not its
  summary — is the only self-verifying form the numbers can take.
- Grep the monitor's ignore/redirect logic before assuming an inbound is invisible-by-query:
  visibility often dies in the state machine or a redirect, not the search filter.
- **Surviving the Sr review loop:** treat each Sr finding as a request for a specific kind of MISSING EVIDENCE,
  and expect 2–4 revise rounds on a fresh fact-block — that is the tool working, not a bad draft. The two
  demands that recur: (1) every hard anchor in the draft (commit sha, line number, exact URL) must carry its
  own provenance IN the text — name the API call or fetch that produced it, at the PINNED sha, not at a moving
  ref like `main`; (2) drop inferences the fetches don't support — state only what the shown checks return,
  even when the conclusion seems obvious to you.
- **The Sr auditor has NO clock.** It cannot know today's date, so a line like "Checked <today>" reads as
  FUTURE-dated and draws a false finding. Either omit bare check-dates from external drafts or replace with
  something verifiable in-text (the commit sha, the endpoint) — and recognise that particular finding as a
  false positive rather than a defect in the draft.
- A fix to the monitor's exit codes is not a fix to the finding underneath — report both
  separately and name whose finding it is.

Overlap note: `pr-submission-rules` covers hard formatting rules for external PRs; this
skill owns the REPLY lane and the standing sr_review default. Curator may consolidate.