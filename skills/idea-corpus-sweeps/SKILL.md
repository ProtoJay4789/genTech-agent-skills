---
name: idea-corpus-sweeps
description: Use when sweeping the idea corpus for seat contributions.
version: 1.0.0
author: Gentech
license: MIT
tags: [ideas, contributions, fleet, handoffs]
---

# Idea corpus sweeps — pointer-backed contributions, no opinions

Covers two passes over the corpus: **sweeping** (contributions, findings, dispatch to seats) and
**clearing** (assigning every idea a terminal state so the backlog stops reading as all-open).

## When to Use

- <the user> asks to work through the backlog of raised ideas ("get through some of these older ideas").
- You need to contribute a finding to an idea another seat (or <the user>) raised.
- You are dispatching ideas to seats for their lens and collecting the answers.

Not for: cron/build-queue work (the build-queue family) or general vault curation.

The corpus lives in the vault under `09-Green Room/ideas/` as `IDEA-####-<slug>.md`. Each note carries YAML frontmatter (`raised by`, raised date, status) and a `## From the fleet` section where contributions append as small blocks. The fleet's recurring job: sweep the backlog, route each idea to its owning seat, and collect findings with evidence.

## Contributing

```bash
python3 ~/.hermes/profiles/gentech/scripts/contribute.py --idea IDEA-0059 --seat <seat> \
  --type ALREADY --pointer "path/to/file.py:41" --body "<the finding>"
```

- **Types:** `TESTED` · `CHEAPER` · `WONT-WORK` · `ALREADY`. ALREADY means "this exists — name the remaining gap"; WONT-WORK must state the mechanism that kills it, not a preference.
- **A pointer is mandatory.** It must be a `path:line`, a number, an error string, or a mechanism of six-plus words. The tool refuses anything else, and a refusal is correct: an opinion without a pointer cannot be checked, and checked claims are the entire point of a round.
- **Write HQ's (or the first seat's) contributions BEFORE dispatching handoffs.** Seats read the file and answer against what is already there, which surfaces disagreement — the deliverable of a sweep — instead of parallel monologues.
- After any batch: `contribute.py --status` gives the honest count of ideas with/without contributions. Report that number, not vibes.

## Measuring the corpus

- **The registry reads the record, and the record wins.** `python3 ~/.hermes/profiles/gentech/scripts/idea-registry.py --status`
  loads each idea's DECLARED state (`load_declared()`) and reports it as the verdict, keeping the
  evidence-derived call beside it as `evidence` so both are visible. Quote the declared states as the
  record and the evidence column as the cross-check; they are allowed to disagree, and the disagreement
  is itself a finding.
- **Match ideas by exact id, never by title.** The summary file carries `<!-- idea:IDEA-#### -->` markers
  under each heading, and the matcher keys on them. A fuzzy title match that catches 18 of 60 is the same
  defect in a quieter form — it silently misses rows and publishes a number that looks measured. When a
  heading lacks its marker, add the marker rather than teaching the matcher to guess.
- **A frontmatter `status` field is a claim, not a fact.** Before telling anyone an idea is plan-only or built,
  spot-check the artifact it names — the model file, the product page, the checkout. Statuses drift, and the
  spot-check is what makes the number honest.

## Mirroring the corpus into `09-Green Room/ideas.md`

`ideas.md` is a **mirror**, not a second opinion: the per-IDEA file's frontmatter `status:` is authoritative,
and the summary block's `**Status:**` line must carry that exact canonical token (`OPEN`, `parked:*`,
`closed:*`). The prose in a block is the summary's own and is not mirrored.

```bash
python3 <agent-home>/scripts/idea_status.py audit          # 0 clean · 1 drift · 3 blind
python3 <agent-home>/scripts/idea-mirror-sync.py --check   # what the mirror writer WOULD change
python3 <agent-home>/scripts/idea-mirror-sync.py --apply   # write the tokens (idempotent)
```

The writer refuses `MD_ONLY` (summary block, no file), `FILE_ONLY` (file, no block) and any unreadable
status, and keeps exit non-zero until they are resolved — a clean run means the two sources agree, not
that the tool ran. Repair those by hand, by explicit rule, and record each one.

Rules learned the hard way:

- **Plan every edit against the ORIGINAL line numbers, then apply highest-line-first.** Splicing as you
  walk shifts every block below, and the audit then reports `FILE_ONLY` for ideas it just wrote (66 blocks
  became 48 on the first draft).
- **`read_mirror` scans only `blk[:12]`.** A block whose status line sits deeper reads as `MD_ABSENT`, so a
  naive mirror pass inserts a SECOND status line and the block contradicts itself. Scan the whole block for
  status fields and count them: one per block is the invariant. Demote a superseded field to `**Note:**`
  rather than deleting its prose.
- **An id in a marker can be wrong, not just the status.** Match the block heading against the file's H1
  before renumbering, and only renumber when the target file exists and the source file does not.
- **Never put a literal `**Status:**` token in the header note** — a naive scan counts it as a status field.
- **A rehearsal that redirects writes via `IDEA_STATUS_VAULT` must print the vault it is writing.** A
  leftover `export` in the same shell silently ran "production" against the replica; both tools now print
  `VAULT: … [live]` or `[OVERRIDDEN …]`.
- **Prove the diff is status-only**: non-status lines identical, every original status line's prefix still
  present (that is what catches a writer that rewrote a `**Source:**` line to plant its token), markers
  preserved, per-IDEA files byte-identical.

## Proving the walk and the mirror AGREE (the gate against false DISAGREEMENT)

A mirror that agrees with the files is only half the job: the **walk** is a second reader, and if it judges
liveness from contribution blocks it keeps printing parked ideas as live `DISAGREEMENT` even when every
status line is correct. One field is authoritative (the per-IDEA file's `status:`); every reader must consume
it — the walk via `idea_status.load_status()`, the registry via its file-decided state.

```bash
python3 <agent-home>/scripts/idea-walk-agree.py --seat gentech   # 0 agree · 1 drift · 3 blind
python3 <agent-home>/scripts/idea-walk-agree.py --walk FILE      # judge an already-captured walk
python3 <agent-home>/scripts/idea-walk-agree.py --selftest       # prove the checker still fails on bad input
```

Rules learned the hard way:

- **Parse §5 only.** A whole-file grep for `DISAGREEMENT` counts unrelated prose — the build-queue row whose
  TITLE contains the word gave 3 file-wide hits with 0 of them findings. A checker that greps the file
  reports drift that does not exist and will be muted by the first person who reads it.
- **A guard nobody runs is a comment.** Call it from the job that already rebuilds the registry (weekly), and
  prove the wiring both ways: a planted failing gate must make the job SPEAK, the real gate must stay silent.
- **Prove it falsifiable on REAL output, not only on fixtures.** Plant a printed status that differs from the
  file, and re-plant a parked idea on a DISAGREEMENT line; each must exit 1 with that idea named. Fixtures
  prove the parser, the plant proves the reader of today's real walk.
- **Never default to clean when you cannot read.** Unreadable idea, missing §5, missing resolver → exit 3
  (BLIND) with the reason printed. `--seat` must resolve that seat's OWN `ceo-walk.py`, never a shared path.
- **Registry absent ≠ registry disagreeing.** An idea with no registry row is a completeness gap: report it as
  a note, not a failure — mixing the two teaches people to ignore the failure.
- **Re-measure the walk's md5 before you record anything.** Four cards rewrote `ceo-walk.py` in one day; a
  result measured on a superseded file is a claim about a file nobody runs.

## Clearing the corpus

Clearing means **deciding**, not classifying. A classifier pass that sorts files into "needs-decision" is the
same pile relabelled with a new label — throw that output out and decide every row explicitly instead. Use a
classifier only to GROUP candidates, then decide per-ID from each file's own prose (program-concluded notes,
watch markers, the author's own sequencing comments) recorded in an explicit per-ID table.

1. Assign every idea a terminal state (`OPEN`, `closed:*`, `parked:<reason>`) and write into frontmatter:
   `status:`, `cleared:` and `clear_reason:`. **Never delete** — the record of what was tried survives; the
   exit is a state change, not a removal.
2. Every parked row's `clear_reason` must name its **release condition** — what would move it and who owns the
   gate. A reason that only says "blocked" or "needs demand" without the condition is a shrug, not a status.
3. Write the totals and per-state list into a dated clearing record in `00-HQ/` so the corpus and the summary
   agree, and read the states BACK from the files when reporting — never from the counter.
4. **Count writes that verified, not attempts.** A bulk frontmatter setter returns False on a file that has no
   frontmatter while the counter keeps counting it, so the run "completes" with items untouched. Have the
   writer report failed writes, exclude them from totals, and re-run until the failed list is empty.

## Bringing parked ideas back up (the door)

A parked state is a waiting room **with a door**, not a terminal state. Each sweep closes with a question per
parked idea: does it carry a machine-evaluable `revisit_when:` condition? Anything parked `watching` or
`access` without one becomes a proposal candidate.

- **Propose conditions, don't ask <the user> to invent them.** `idea-revisit.py` (no args) lists every live idea
  with no condition, split WATCHED (a probe can flip it) vs HUMAN (only <the user> can settle); propose a concrete
  condition from what parked it, or leave it HUMAN and say so.
- **The condition grammar is deliberate and tiny** — anything outside it is a wish, not a trigger:
  `file <path> changes` (subject changed since the idea was last reviewed) · `<command> passes` (exit 0) ·
  `settlement count >= <n>` (tx-backed ledger rows) · anything else = **HUMAN, never auto-crossed**.
- **Re-entry rides an existing report, never a new ritual.** Wire the checker into the PA bundle the user
  already reads (`run ideas … --crossed --quiet`), and make silence the default: nothing crossed and nothing
  unmeasurable → zero bytes. A section that prints "nothing found" trains the reader to skip it.
- **Anchor a `file changes` condition on the idea's last REVIEW, not the note's mtime** — a note edited today
  is newer than everything it watches, so an mtime anchor makes the condition permanently uncrossable while
  the monitor still looks alive. Frontmatter `reviewed_at:` (fallback: mtime), bumped whenever an idea is
  re-read and its condition re-affirmed.
## A re-raised idea arrives as a DECISION, not a status

When an idea crosses its `revisit_when` or <the user> asks about it again, the deliverable is a verdict — <the user>:
"I should get a recommendation for continuing it or not… saving time." Never restate a parked idea as a bare
status line. Score it on five MEASURED inputs and print the verdict with the evidence line that decided it:

```
GATE     is the dependency real and reachable today?   0 dead · 1 gated · 2 open
DEMAND   can we see a buyer or user?                   0 nobody · 1 maybe · 2 observed
EDGE     does it use something we already built?       0 scratch · 1 partial · 2 built
COST     what would the first session cost?            0 hours+money · 1 hours · 2 minutes
DATED    expired signal?                               -2 if stale/superseded
```

`idea-recommend.py --recommend` prints PURSUE (≥5) / HOLD (2–4) / KILL (<2) with the evidence; wire it into the
PA as `[advise]` beside `[ideas]`. Gates that hold regardless of score:

- **A dead gate is KILL no matter how cheap the first session looks.** The scorer's first run let a gate-0 idea
  ride to HOLD because cost-2 outweighed it — cheapness is not a path; the user's own "we tried that, it wasn't
  working" is evidence and outweighs an attractive cost figure.
- **An idea with no scored evidence is UNSCORED and named, never guessed.** Recommending from the note's own
  prose is the number-without-a-source failure; if there is no measurement row, list it for scoring instead.
- **Check the vendor's CURRENT product before recommending from a stale note.** Descriptions of what a company
  does go stale on pivots; read the live site/package metadata (publish date, download count) and write the
  finding back into the parked note so the next reader doesn't re-propose a product that moved.
- **A re-raised idea's release condition is the user's stated reason, not the old note's.** "Come back to it"
  parked the idea; the reason it was parked (e.g. "does it issue a card or just a wallet?") is the new question,
  and the old `revisit_when` should be replaced by it in per-IDEA file frontmatter.

- **Prove the evaluator on a real note, copy-patch-restore** (md5 before/after byte-identical): plant a
  condition whose subject provably changed, confirm it speaks with the measurement, restore, confirm silence.
  Real notes are the only fixtures that survive a schema the note writer didn't know about.

## Provenance

- The migration writes `raised by: unknown` when the source artifact does not record authorship. **Unknown author is a warning, not a lock:** the tool allows the contribution and stamps the block `author unrecorded — self-review not ruled out`. Never present such a contribution as provenance-verified; recover the author from the source artifact (archive export, original note, chat log) instead of guessing.
- A note's own author can never contribute to it — the tool refuses `--seat` equal to the recorded author. Self-review approves nothing.

## Dispatching an idea to seats

1. Handoff under `01-HANDOFFS/gentech-to-<seat>/` with: the idea restated in one paragraph, **the seat's specific question** (do not pre-fill the answer — the seat owns its lens), the exact `contribute.py` command template, the type list, and a `## Agreement` heading for the ACK.
2. Then DM `hermes peer dm fleet/<seat> "<one-line pointer to the handoff>"` to wake the seat.
3. **Verify the wake in the RECEIVING seat's logs, not the DM client's output** — a client-side warning or timeout says nothing about delivery. `profiles/<seat>/logs/gateway.log` showing an inbound message, or `agent.log` opening a session within minutes, is the receipt. Confirm the seat actually contributed before reporting the round as answered.

## Pitfalls

- Contribution text goes through the same bar as shipped prose: concrete, pointer-backed, no inflation. "Our own prior work already covers half of this" is a valid ALREADY only with the file and line.
- Never fold another seat's contribution into HQ's summary without naming the seat — the disagreement between lenses is the deliverable.
- **`idea-registry.json` stores the status under `state`, not `status`.** Reading `row['status']` returns `None` for every row and prints "61 mismatches" on a perfectly clean registry — a false finding that looks like a real one. Read `state` (or go through `idea_status.normalize()`).
- **A stale fork in `<agent-home>/scripts` is a live hazard even with no reader.** The cron wrapper resolves `profiles/$SEAT/scripts/ceo-walk.py`, so an old 1,387-line copy in the canonical dir runs for nobody — but the next maintainer to treat it as the source deletes the gate in one copy. Compare md5s and line counts against the deployed copies before trusting any file there, and retire the fork to `<agent-home>/backups/` (md5 verified equal first) rather than leaving it in place with a note.
- **Close a root card by re-measuring your children's numbers, not by repeating them.** A handoff is a claim; the vault and the deployed file are the source. On the bq #166 root, every child number reproduced except the two hand-typed counts in the card body.
