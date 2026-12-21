---
name: post-ledger-and-publish-rail
description: "Use when building or fixing a record of what was published."
version: 1.0.0
author: Gentech
license: MIT
tags: [publishing, ledger, provenance, social, verification]
metadata:
  hermes:
    tags: [publishing, ledger, provenance, social, verification]
    related_skills: [use-what-we-have, claim-provenance, telegram-publishing, social-content]
---

# Post ledger and publishing rail

## When to Use

- A lane produces content and cannot answer **"what have we posted, where, and when"** from a file.
- A content pipeline ends at *drafted* and something must actually publish it.
- An existing ledger/log of posts needs an invariant, a verifier, or a staleness check.
- Someone asks you to prove a post exists.

**The rule this skill exists for: a publish that leaves no ledger row is a post you will not remember making,
and a ledger whose first act is guessing is not a ledger.**

## 0 · Adopt before you build

Before writing a ledger tool, search the whole tree for the record that already exists — by the obvious
filename across the entire library root, not just the directories the new tool would live in.

```bash
find <library-root> -iname '*post*log*' -o -iname '*post*track*' -o -iname '*published*'
```

Measured cost of skipping it: a seat built a ledger, reported `published 0` to its operator, and was
corrected — three real publications with message ids had been sitting in a CSV in the shared library the
whole time. The search had been scoped to the two directories where the *new* tool was going to live, so the
old record was invisible by construction. **Migrate first; keep the old file as the source of record until
the migration verifies; never backfill from memory when a source file can be read.**

## 1 · The ledger contract

One JSONL row per publish, on the **seat** (`profiles/<seat>/state/posts.jsonl`), never in another seat's
tree. Required fields: `id, date, ts, platform, kind, state, title` — plus a **locator**. Optional but
valuable: `file, sha256, account, source, notes, followup`.

**The invariant, and it is the whole tool:**

> **`published` ⟺ a locator.** A published row must carry the locator its platform requires; a row carrying
a locator must be published; an unpublished row must SAY it is unpublished. "Unpublished, url=…" is a
contradiction, exactly like "published, locator=none".

**Locators are platform-specific — a Telegram message has a `message_id`, not a URL:**

| platform | locator |
|---|---|
| telegram | `message_id`, or a `https://t.me/…` link (public chats only), or `state_proof` for a room-state change (an observed before→after, e.g. a photo's `file_unique_id` transition) |
| youtube, x, drive, github-release, linkedin, other | `url` |

**`kind` is what makes the ledger readable**: `video`, `channel_post`, `chat_state`, `brief`, `other`. Without
it "4 published" cannot distinguish three pinned/edited messages from one video upload.

**Exit codes follow the fleet convention:** `0` invariant holds / rows printed · `1` the log contradicts
itself, offending row named on stdout · `2` could not read, parse or write — **never reported as clean**.

## 2 · The tool, in four verbs

```
post-log.py verify     # assert the invariant; print counts by state, platform and kind
post-log.py add …      # append; REFUSES (exit 2) any row that would break the invariant
post-log.py stale --days N   # published rows older than N with no `followup` recorded
post-log.py selftest   # fault injection on a COPY: proves verify can fail
```

- **`add` is the only writer.** A hand-edited row is how a ledger becomes a memory.
- **`verify` prints the denominator and the breakdown**, not just "OK" — a count with no selector is
  unreadable, and one with no denominator is unfalsifiable.
- **`selftest` is not optional.** Plant each defect on a copy of the real log and assert the exit code:
published-with-no-locator → 1 · unpublished-carrying-a-locator → 1 · missing platform → 1 · missing ts → 1 ·
wrong locator for the platform → 1 · corrupt JSON → 2. A verifier you have never seen go red is a belief.
- **`stale` is the half that proves maintenance, not just writing.** Include a `followup` field and a rule
  that a published row older than N days with no follow-up is listed; you then watch the same row stop
  being listed once a follow-up is recorded. That transition is the test — see
  `references/publish-verification.md`.

### Tightening the schema means migrating rows, never weakening the check

When you add a required field or narrow an enum, rows written under the looser rule fail `verify`. **Fix the
data** (normalise the old value, keep a `kind_note` recording what it used to say) — do not relax the
verifier to accept both shapes, or the invariant quietly becomes advisory. Measured: three rows written as
`kind: demo` were normalised to `kind: video` with a note; the alternative would have been a checker that no
longer knows what a video is.

## 3 · The rail: publish, then record, in ONE run

A rail is a thin command that (a) sends through credentials the host already holds, (b) parses the returned
locator, (c) writes the ledger row — and **fails loudly if any step is unconfirmed.**

```bash
publish.py --media <file> --caption "…" --kind video [--dry-run]
```

- **Never copy, print or store the credential** — call the host's own send command (it reads `.env` + config).
- **Exit 2 when the send fails OR when no locator can be parsed.** A publish you cannot point at is not a
  publish; recording it would be a false row, and staying silent would be a lost one.
- **Exit 0 with nothing sent when there is nothing to post.** The rail is silent by default — no daily
  "no posts today" message, ever.
- **`--dry-run` prints the plan and writes nothing**, so the send can be reviewed before it is real.
- Order matters: **the row is written after the send, and the run is not reported as done until the ledger
  accepts it.** If the ledger refuses, the message is already live — report that state plainly rather than
  reporting success or pretending nothing was sent.

## 4 · Proving a publish exists

A send's own `message_id` is the sender's word. Verify against the platform when it is cheap:

- **Telegram:** a no-op `editMessageReplyMarkup` with the same (empty) markup returns
  `Bad Request: message is not modified` — which means the API *read the message*. That error is the proof; a
  success-shaped call would not be. `references/publish-verification.md` has the exact call.
- **Public URL platforms:** the URL must answer. Record the URL only once it does.
- **A private chat has no public `t.me` link** — that is why `message_id` exists as a locator. Do not invent a
  URL to satisfy a URL-shaped rule.

## 5 · Keep the summary page in step with the ledger

A state page that summarises the ledger (`<lane>/CURRENT-STATE.md`) is a derived artifact with a clock: after
any publish, **regenerate the data and update the page in the same session**, then re-run the page's audit.
A page that says "3 published" while the ledger says 4 is the stale-summary defect one layer up — load the
`claim-provenance` skill and read its `auditable-state-pages` reference for the two-clock rule and the
missing-timestamp abstain.

## 6 · Cover the RENDER directory, not only the sends

**The ledger records what was sent; nothing records what was made and never sent — and that is where finished
work quietly dies.** A render directory accumulates assets nobody published and, worse, assets the ledger has
never heard of.

Put the render tree on the same clock as the ledger, in the same tool or its audit:

| state | test | meaning |
|---|---|---|
| **ORPHAN** | file under `media/` older than 24h with **no ledger row at all** | produced, unrecorded — the ledger cannot even count it |
| **DECISION LATE** | ledger row `unpublished` older than 7 days | known, and nobody decided |
| **PUBLISHED** | row `published` with its locator | done |

- **Speak once a day and only when the count changes** — same silence rule as the rail.
- **The number that makes it real is a proportion, not a count**: "4 of 5 rendered videos, 10.6 MB, never
  published — and two of them were unknown to the ledger" is a finding; "2 orphans" is a metric.
- **Test it the same way as the verifier:** run it against today's directory and assert the exact split
  (`N artefacts · x orphan · y decision-late · z published`), then record ONE orphan and assert the count drops
  by exactly one. A report that cannot move is decoration.
- **Do not let this become the ledger's write path.** The audit reads the render tree; only `add` writes rows.

## 7 · Parsing the send's id, and the four ways a send lies

`hermes send --to <target> --json` is the transport to use from a script — it reuses the host's credentials and
returns a machine-readable result.

- **Parse the id defensively:** `message_id` / `id` / nested under a transport key, then a regex fallback on raw
  stdout. Transports differ; the rail must not be tied to one shape.
- **No id parsed = exit 2**, even if the send reported success. A success with no locator is a publish you cannot
  point at, and recording it would be a false row.
- **The exit code is not the proof.** The id is; a platform round-trip is better (see §4).
- **A send that succeeded and then failed to record is a state you must report, not retry:** the message is
  already live. Say "published, ledger refused" plainly instead of "done" or "failed".

## Pitfalls

- **Auditing only the sends.** A ledger with a perfect invariant and a render directory full of unpublished
  files is an accurate record of the wrong thing.
- **Treating a 24h/7d threshold as a nicety.** The point is that a fresh render gets a day to be published and an
  old one gets a decision; without a clock, "unpublished" is a permanent legal state and nobody ever returns to it.

- **Scoping the record search to where the new tool will live.** The old log is named for what it holds, not
  for what you are building. Search the whole root by the obvious name first.
- **Starting a record at zero beside an existing one.** That is a regression dressed as progress; migrate,
  then keep the original as the source of record until the migrated set verifies field-by-field.
- **Trusting a `published` flag with no locator.** "Published" is a claim; the locator is the receipt.
- **Guessing a URL to satisfy a URL-shaped check.** If the platform gives ids, the schema must accept ids.
- **Recording a publish the send did not confirm.** Exit 2 and say so; a confident row for an unconfirmed
  send is the same defect as a fabricated number.
- **A ledger on another seat's disk.** Put it in the seat's own `state/`; a lane whose record lives elsewhere
  inherits the other lane's outages and its audits.
- **Assuming one `kind` covers a channel.** A pinned banner, an applied room photo and a video upload are
  three different publications; without `kind` the ledger cannot say which it is counting.
