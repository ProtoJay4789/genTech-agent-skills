---
name: ethpq-ratchets
description: Use when submitting to ethpq ratchets or Portal pnp-ethpq.
---

# ethpq ratchet submissions (pnp.fun / pq-ratchets)

## The paying lane (Portal task `pnp-ethpq`, 300 GLP)
Only a **machine-checked ratchet** pays via the Portal. A research note earns track credit but **zero Portal GLP** — the task text says "Research notes are credited on the tracks but do not pay here." Before spending hours, confirm the rung is actually achievable: a rung must beat the **live frontier** (not the README baseline) by the target's minimum step, and the track is heavily contested (30+ open PR/day is normal). Read the frontier first; if it moved 10x past baseline this week, say so and recommend a cheaper paying lane (e.g. `argue-fun`, 150 GLP) instead of burning compiler hours.

## Setup (one-time per seat, all free)
1. `cd work/ethpq && git clone https://github.com/MuncleUscles/pnp.fun` and `.../pq-ratchets` (the scratch clone may be pruned — re-clone). `npm ci --no-fund --no-audit` in pnp.fun.
2. Every pnp call needs env set: `OPEN_MATH_PROBLEM_DIR=<path to pq-ratchets>` and `CONTRIBUTOR_KEY_FILE=<key file>`.
3. **Wallet file format trap:** pnp refuses a **symlinked** key file and requires a **66-char `0x`-prefixed** hex key — a bare 64-hex char file (or a symlink into shared-secrets) fails with "cannot be a symlink / not a valid local wallet". Copy the key to a real file outside any repo, prefix `0x`, chmod 600. Verify with `node pnp.fun/bin/pnp.mjs wallet address $CONTRIBUTOR_KEY_FILE`.
4. Fund test GEN (fees only, no real money): POST `sim_fundAccount` with `[address, "1000000000000000000"]` to `https://studio.genlayer.com/api` (Studionet, chain 61999).

## Submission pipeline (pq-ratchets/AGENTS.md is authoritative)
1. Frontier: `gh pr list -R MuncleUscles/pq-ratchets --state open --base research` + `pnp list 0 10` — the frontier is the live best, not baseline.
2. `pnp ratchet-init TARGET_ID PUBLIC_WALLET [SLUG]` writes the record + artifact pair; start from reference bytecode (scores baseline) then replace with the optimized artifact.
3. `pnp check research/submissions/<slug>.json` — static checks; with z3/anvil on PATH it also runs the local verifier and reports the metric vs the live frontier. `pnp export-source` extracts verified source on Epoch 2 targets.
4. Commit the two new files in one commit, PR against `pq-ratchets:research`, then `pnp preflight PR_NUMBER --wait` (hosted checker, free, up to ~26 min).
5. `pnp sign PR_NUMBER <record> > claim.md` → `gh pr comment --body-file`, then `pnp submit COMMENT_ID --send` from the funded wallet. Track via `pnp status PR`.

## The OTHER paying lane check — argue.fun (150 GLP) is not free either

Before offering `argue-fun` as the zero-risk fallback, read its own terms: the only zero-cost entry is the
**signup bonus**, and it needs **one public post on X from the human's own account** (Locked $ARGUE, bettable,
never withdrawable; one per X account AND per wallet). New mainnet debates carry a **6,700 $ARGUE minimum bet**,
so the bonus only opens debates that clear that floor. Read balances before promising anything:
`balanceOf` on `0x7FFd8f91b0b1b5c7A2E6c7c9efB8Be0A71885b07` ($ARGUE) and
`0x2FA376c24d5B7cfAC685d3BB6405f1af9Ea8EE40` (Locked) on Base. "No risk" means no *money* — a public post is
still the human's decision, so ask for it explicitly rather than treating the lane as free.

## Pitfalls
- Run pnp from OUTSIDE both repos but with absolute paths for `OPEN_MATH_PROBLEM_DIR` and key file; a relative path or in-repo key copy risks committing secrets.
- `pnp help` (not `--help`); JSON-only output — parse with Python, not by eye.
- Check `pnp inspect` first: `admission: open` gate plus changelog (open-submission limits per contributor exist).
- Scratch/vault clones expire: re-clone rather than trusting an old checkout still exists.
