---
name: pre-update-gate
description: "Use before ANY engine update or restart. Brain first, trim first — with proof, not intent."
version: 1.0.0
author: gentech
tags: [update, restart, memory, brain, standard, gate]
---

# Pre-update gate — brain first, trim first, and prove both

**<the user>, 2026-12-22:** *"Does the fleet save progress to brain and trim memory before update? We should make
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
python3 profiles/<seat>/scripts/pre-update-gate.py --dry-run      # measure and print, write nothing
python3 profiles/<seat>/scripts/pre-update-gate.py --selftest     # prove the units and the seat default
```

With no `--seat`, the gate measures **the seat the copy lives in** — a per-seat instrument that defaults to one
seat's name passes confidently while measuring the wrong person's memory.

```
🚦 PRE-UPDATE GATE — gentech
   MEMORY.md  76.4 %  (2444 chars / 2478 bytes, cap 3200 chars, headroom 756 chars)
   USER.md    80.8 %  (1455 chars / 1474 bytes, cap 1800 chars, headroom 345 chars)
   checkpoint  ✅ written — ✅ both lanes receipted
   VERDICT: SAFE TO UPDATE — progress is in the brain on both lanes, memory has room.
```

**Every size carries its unit.** The cap is a budget in **characters** (`memory.memory_char_limit`); the enforcer
compares `len(text)`, and multibyte characters (`—`, `·`, `§`) make the on-disk **bytes** larger than the character
count. That gap is why two seats once reported the same file as `44 B` and `34 B` and both were right — neither
number said which unit it was. Both are printed now, and a bare `N B` fails `--selftest`.

**Exit `0` = safe to update. Exit `1` = selftest failed. Exit `2` = NOT safe, and the reason is printed.
Exit `3` = could not measure.**

## The rules that make it honest

- **Never update on exit 2.** The gate is not advice; a red gate means the update waits.
- **The checkpoint carries numbers, not adjectives**: both memory files with percentages, the in-flight rows read
  from the build queue, and the operator's note verbatim.
- **If the queue is unreadable, the note says so** — it never claims "nothing in flight".
- **A brain write that receipts only one lane is a failure**, not a partial success. Say which lane and stop.
- **A number without a unit is not a measurement.** The same memory file read `44 B` from one instrument and
  `34 B` from another; both were arithmetically right and neither said what it counted. Characters are the budget,
  bytes are the disk — print both, or the next reader invents the disagreement.
- **Order matters and cannot be swapped**: trimming after the checkpoint means the checkpoint is the thing that
  gets dropped when the brain refuses the write.

## Where it sits

Run it in the same breath as `fleet-update-protocol` PHASE 1 (triage) and BEFORE `fleet-update-container` swaps
anything. If a seat is being updated by someone else's hand, the seat runs the gate and reports the verdict first.
