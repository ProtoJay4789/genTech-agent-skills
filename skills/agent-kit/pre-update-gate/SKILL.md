---
name: pre-update-gate
description: "Use before ANY engine update or restart. Brain first, trim first — with proof, not intent."
version: 1.0.0
author: gentech
tags: [update, restart, memory, brain, standard, gate]
---

# Pre-update gate — brain first, trim first, and prove both

**Jordan, 2026-12-22:** *"Does the fleet save progress to brain and trim memory before update? We should make
this a standard and add to agentkit."*

## Why this exists as a gate and not a paragraph

Two skills already said the right things — `fleet-update-protocol` ("file it to the brain BEFORE the swap") and
`hermes-memory-and-restart` ("a refused memory write raises no error") — and **neither ran the other.** The rule was
something every seat knew and nothing enforced, so a seat could update with a full brain, lose the progress note it
never noticed failing, and nobody could tell from outside.

**A restart destroys memory and keeps the brain. That ordering is the whole design.** The gate enforces it:

```
1 · MEMORY     at 90 %+ a trim is REQUIRED first — a full brain refuses the next write SILENTLY, so a checkpoint
               written on top of it may never land and the seat will believe it did
2 · PROGRESS   write the checkpoint through brain-write.sh — BOTH lanes, one receipt per lane
3 · PROOF      the receipt must name a commit; "I wrote it" is a claim, "here is the SHA" is a record
```

## Use it

```bash
python3 profiles/<seat>/scripts/pre-update-gate.py --seat <seat> --note "what is in flight right now"
```

```
🚦 PRE-UPDATE GATE — gentech
   MEMORY.md  76.4 %  (2444 B, headroom 756)
   USER.md    80.8 %  (1455 B, headroom 345)
   checkpoint  ✅ written — ✅ both lanes receipted
   VERDICT: SAFE TO UPDATE — progress is in the brain on both lanes, memory has room.
```

**Exit `0` = safe to update. Exit `2` = NOT safe, and the reason is printed. Exit `3` = could not measure.**

## The rules that make it honest

- **Never update on exit 2.** The gate is not advice; a red gate means the update waits.
- **The checkpoint carries numbers, not adjectives**: both memory files with percentages, the in-flight rows read
  from the build queue, and the operator's note verbatim.
- **If the queue is unreadable, the note says so** — it never claims "nothing in flight".
- **A brain write that receipts only one lane is a failure**, not a partial success. Say which lane and stop.
- **Order matters and cannot be swapped**: trimming after the checkpoint means the checkpoint is the thing that
  gets dropped when the brain refuses the write.

## Where it sits

Run it in the same breath as `fleet-update-protocol` PHASE 1 (triage) and BEFORE `fleet-update-container` swaps
anything. If a seat is being updated by someone else's hand, the seat runs the gate and reports the verdict first.
