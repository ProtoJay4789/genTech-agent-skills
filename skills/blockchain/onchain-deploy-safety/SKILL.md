---
name: onchain-deploy-safety
description: Use before anyone deploys a contract to a real chain.
version: 1.0.0
author: arthur
license: MIT
metadata:
  hermes:
    tags: [solidity, security, deployment, hackathon, web3]
    related_skills: [ethereum-development, solana, codebase-security-audit]
---

# On-chain deployment safety (any chain, any language)

## When to use

Before ANY deployment to a chain that persists, and before submitting hackathon work that contains
on-chain artifacts. Applies to Solidity, Rust/Solana (Anchor), Move, Cairo, Vyper, CosmWasm — the compiler
changes, the rule does not.

**Not for:** testnet experiments, local anvil/validator runs, read-only forks.

## The rule

> **Design so that nothing permanent is valuable, and nothing valuable is permanent.**

A deployed contract is immutable by default. If it holds money and anyone can still call an admin path on
it, no compiler version or later fix protects it. Treat "deployed" as "publishable" unless it holds value.

## Pre-deploy gate — run every time, do not skip

1. **Compiler version pinned explicitly** in the build config, not left to default. Record it.
2. **Version pragma bounded** (`^0.8.x`, `~`, or an exact pin). An unbounded `>=` pragma silently admits the
   next breaking release and lets CI compile old source with new semantics.
3. **CI does not auto-upgrade the compiler.** Read the workflow file; do not assume.
4. **No secret in git history.** `git log --all -S "<secret prefix>"` — a key committed then deleted in a
   later commit is still in history. Check `.env*`, keystores, `broadcast/`, signing artifacts.
5. **No admin power in the deployed contract.** No owner sweep, no arbitrary `call`, no settable recipient.
   Prefer immutable destination addresses set in the constructor.
6. **Funds capped by design.** Deploy with a deliberately small balance and state the ceiling.
7. **Deployment register written**: address, chain, compiler, admin roles, funds held, who can call what.
8. **Explorer verification done** — source published, bytecode matched by hash, not "verification sent".

## Key custody — the part that actually leaks

Measured repeatedly on this fleet: the compromise vector is a key in a `.env`, a git history, a log, or a
chat — never a compiler bug and never a quantum event.

- **No mainnet deploy key in an env file an agent can read.** Hardware wallet, or a key held off the host.
- **`.env` backups multiply the same secret.** Every `.bak-*` is a second live copy. Delete stale ones
  deliberately; do not treat them as backups.
- Assume anything on the host is readable by the agent process that owns it.

## Hackathon-specific

Separate the two things a hackathon asks for:

- **Submission** (repo, demo, docs, often a testnet address) — publish freely.
- **Prize eligibility** (sometimes mainnet, sometimes TVL) — this is the only part that must not be rushed.

Default shape: **testnet for the demo, repo for the submission, small balance for the proof, mainnet only
after a second read.** If a sponsor requires mainnet, budget the audit before the deploy, not after.

## Permanent risk vs transient risk

- **Language/pragma risk is TRANSIENT** — it dies when the repo updates or the contract is redeployed.
- **Architecture risk is PERMANENT** — admin keys, unbounded value, mutable recipients, missing checks.
  These survive every compiler upgrade and every redeploy of the same design.

Spend the effort on the second column. Updating a compiler does not fix a design that hands one key the
treasury.

## Pitfalls

- **Assuming a broadcast log is a deployment.** A `run-latest.json` with zero receipts is an intent, not an
  on-chain fact. Read chain state before claiming an address exists or holds nothing.
- **"We'll fix it in the next version"** for an immutable contract. You will not. The next version is a
  different address and a different risk.
- **Treating an old compiler version as the risk.** The DAO was Solidity 0.3.1 and lost ~$60M to a
  reentrancy ordering bug, not to the compiler. Old compiler is a separate axis from exploited.
- **Quoting a security guarantee you have not measured.** "The contract is safe" is not a probe result.

## References

- `references/host-key-exposure.md` — the measured `.env` exposure on this fleet's host and what to do about it.
