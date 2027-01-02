---
name: genlayer-contracts
description: "Use when building or validating a GenLayer contract."
version: 1.0.0
author: gentech
hermes:
  tags: [genlayer, genvm, linter, contract, blockchain, validator]
  related_skills: [pr-submission-rules, ecosystem-engagement]
license: MIT
category: blockchain
---

# GenLayer Intelligent Contracts — build offline, prove against the real stdlib

## When to Use

- Authoring a new GenLayer Intelligent Contract, or validating one before a hackathon submission.
- A GenLayer contract validates but fails lint (or vice versa) — deciding whose bug it is.
- Turning a proven GenLayer toolchain defect into an upstream issue draft.

## Always-on rules

- **Validate with `genvm-lint validate` before anything else.** It loads the REAL `py-lib-genlayer-std`
  (extracted inside the linter's cache from genvm-manager) and actually imports the contract. A validate
  pass is the strongest offline proof that the contract resolves against their genuine stdlib — stronger
  than any lint, and it needs no funded wallet.
- **Treat `genvm-lint check` (the AST lint) as advisory, never as the truth.** Its naming/structure rules
  lag the SDK and can fail the only spelling that works. Never "fix" working code to satisfy the lint —
  see the decorator trap below.
- **Every numeric in storage is a SIZED type.** `int` in a storage class or as a `TreeMap` value fails
  validation with `use bigint or one of sized integers` — use `u256`. The same line compiles fine as a
  plain method argument, which hides the bug until storage fields are declared.
- **The documented decorator is `@gl.storage.allow`,** on every class reachable from `Root` (per the
  `genlayerlabs/skills` `write-contract` skill, v0.3/v0.4). The retired `@allow_storage` import no longer
  exists in the stdlib — code using it fails with `cannot import name 'allow_storage'`.
- **Report validation honestly as three separate states:** validated (stdlib-imported) / linted / deployed.
  Deployment requires a funded wallet, which is <the user>'s hand — never say "done" short of it, and never
  let "validation passed" be written as "it works on chain."
- **A proven toolchain defect is a contribution, not an obstacle.** Reproduce BOTH directions, save
  transcripts in a `proof/` dir, draft the issue — but nothing files publicly without <the user>'s eye on the
  prose (see `pr-submission-rules` for the venue and account rules).
- **Search the repo's open issues AND open PRs for the exact finding before filing anything.** An
  already-reported defect deserves an independent-repro comment on the existing thread (extra contract
  shape, an additional gap the fix misses) — never a duplicate issue. The search is cheap (one API call
  each) and the duplicate is the one contribution that is spam even when it is true.
- **Fit gate before authoring: the chain pays for judgment WITH an on-chain consequence.** A feature
  belongs on GenLayer only if most of their five published criteria hold — real state change (payout,
  escrow, resolution, reputation), the outcome needs judgment, evidence is independently checkable,
  neutral consensus is wanted, the result is explicit. Chat, summarisation, or scoring with no payout
  attached fail their own test — keep them on a normal backend; every validator round on them is fees
  for opinions. Full checklist + docs map: `references/docs-map-and-fit.md`.

## Procedure

1. **Author the contract.** Template: `templates/intelligent-contract-skeleton.py` — `@gl.contract` class
   inheriting `gl.Contract`, a `Root` storage class with `@gl.storage.allow`, sized ints, `TreeMap`/`DynArray`
   from `genlayer.storage`. Pin the runner version in the contract's yaml header (`py-genlayer`) — the linter
   pulls the matching stdlib from it.
2. **Set up the offline validator** (once): a Python 3.14 venv + `pip install genvm-linter`. Recipe with
   exact commands: `references/validation-recipe.md`.
3. **Run `genvm-lint validate <contract.py>` FIRST.** Fix storage typing (`int`→`u256`) and imports until it
   passes and prints the method inventory (e.g. `Methods: 5 (3 view, 2 write)`).
4. **Then run `genvm-lint typecheck <contract.py>`.** It shells out to pyright and catches real bugs validate
   and lint both miss (Optional-member access on model-returned JSON is the recurring one). The venv's bin
   must lead PATH or it reports `pyright not found` even when installed — recipe in
   `references/validation-recipe.md` §6.
5. **Run `genvm-lint check <contract.py>`.** If it fails where validate passed, do NOT assume the
   contract is wrong.
5b. **Prove the parser against live bytes (no deploy, no wallet).** If the contract embeds a pure
   verdict function (HTTP status + body → verdict), extract the module-level helpers from the contract
   source, exec them, and run them in `scripts/live-cases.py` against real URLs: an intent route on a
   live 200, a paywalled route (expect 402 → UNDETERMINED), a 404 (expect NOT_SERVED), an unrelated
   JSON body (expect UNDETERMINED), and a determinism check (same bytes twice → same verdict).
   Determinism against live network bytes is the property that makes an Intelligent Contract
   adjudicable at all, and it is provable before any wallet exists. Recipe in
   `references/live-case-harness.md`.
6. **Resolve the contradiction against the real stdlib:** grep the definition inside the linter's extracted
   stdlib (`~/.cache/genvm-linter/extracted/<manager-pkg>/py-lib-genlayer-std/…`), then build a one-line
   variant using the lint-accepted spelling and show THAT fails validation. Two transcripts, one verdict —
   that is the repro a maintainer can act on.
7. **Stop at the wallet.** Report: validated, method count, the lint contradiction (if any), draft issue in
   `UPSTREAM-ISSUE-DRAFT.md`, deployment = needs <the user>. Record work in the project dir
   (`<agent-home>/projects/<name>/`), NOT the vault (code boundary rule).
8. **Deploy (only on <the user>'s go) with the node's own fee config, then verify by the chain, not the client.**
   Order: `w3.eth.get_transaction_count` → `estimate_fees_distribution()` from `sim_getFeeConfig` policy →
   `deploy_contract(..., fees_distribution=...)` on the studionet chain object → poll, then prove. Prove all
   four lanes: (1) message-tx receipt is 0x1 with a `CreatedTransaction` log; (2) the explorer API reports
   `transaction.status = FINALIZED` with validator votes; (3) a real `client.read_contract()` call against the
   deployed address returns a getter's value — a read answered from inside the contract is the only proof the
   contract RUNS, a receipt only proves one happened; (4) write an artifact with hash, address, votes, fee.
   Recipe with the exact calls and error shapes: `references/deploy-and-verify.md`.

## Pitfalls

- **Estimate a fee distribution before EVERY send — the SDK default is all zeros and the node rejects it.**
  The node's consensus policy is `enabled: true` for fee distribution, so a deploy sent without an explicit
  `fees_distribution` fails `FeesDistributionMissing` with receipt status 0x0, gasUsed 0 and a consumed
  nonce — a decode revert that looks like a funds problem but is not. Call `estimate_fees_distribution()`
  (backed by the node's `sim_getFeeConfig`) and pass its result on every deploy.
- **`deploy_contract`'s return value is a MESSAGE hash, not a contract address — treat it as a ticket, not
  a receipt.** It returns 0x1 immediately with only a `CreatedTransaction` log while the vote is still
  pending; `eth_getCode` at that hash says NO CODE because code will only exist at the message's `to_address`
  after finalization. This chain's consensus ABI exposes no `getTransaction*` getter, so the SDK cannot
  report state — read `transaction.status` (FINALIZED), validator votes, and the contract address
  (`to_address`) from the explorer REST api: `https://explorer-studio.<net>.genlayer.com/api/transactions/<hash>`.
- **`read_contract` requires an account even for a read.** The read is signed as a message by the caller, so
  a client with no account raises `No account provided and no account is connected` — pass the deployer
  (or any) `LocalAccount` into `create_client`.
- **Never trust a lint failure over a validate pass without the two-way proof.** The linter's structure
  checker and its stubs have been behind the SDK before — matching both spellings against the real `def`
  in the stdlib is the only way to know which side is stale, and guessing "fixes" a working contract into
  one that cannot import.
- **Validation output is not an ABI.** `genvm-lint schema --json` may return an empty method list even when
  validation passes — do not describe the ABI as generated; quote the validation summary instead.
- **Import the decorator from where it lives now.** If validation says a name does not exist, grep the
  stdlib's `genlayer/` package for the real home (`genlayer/storage/_internal/generate.py` defines `allow`)
  instead of relying on docs or stubs.
- **An adjudicator that re-fetches judges the present, not the past.** A contract that answers "does this route serve today" cannot settle a dispute about a past request — if a verdict must reach backwards, the evidence must be signed AT event time (response hash + timestamp + route, signed by the serving party) and verified, not re-fetched. Make UNDETERMINED a first-class verdict in any judge: a court that always assigns blame is a court nobody uses.
- **A signed artefact hash is only evidence if the artefact stays retrievable.** Before wiring any
  dispute/proof court, build the hash-addressed, window-limited artefact store first — a body hash
  nobody can resolve is not evidence, and the store (no chain, no fees) is the actual first build item,
  not the contract.
- **Guard the SHAPE before `.get` on model-returned JSON.** `response_format="json"` guarantees valid JSON,
  not a JSON OBJECT — `null`, `[]` and a bare string all parse, and `.get` on any of them raises inside the
  nondet block, killing the transaction after the leader work already happened (failure after succeeding).
  `isinstance(d, dict)` else return UNDETERMINED with an evidence string.
- **Split contract source on the decorator line that guards the class, never on the `class` line.**
  When extracting module-level helpers by header-split, splitting on `class X` leaves the decorator
  stack (`@dataclass`, `@gl.storage.allow`) dangling on the truncated header — a SyntaxError the
  contract itself does not have. Split on the decorator that PRECEDES the first storage class
  (e.g. `\n@gl.storage.allow`), so the decorators stay attached to what they decorate and drop with it.
- **Register an exec'd namespace as a module, or @dataclass kills it.** `dataclasses` resolves field
  annotations through `sys.modules[cls.__module__]`, which is None for a bare exec namespace →
  `AttributeError: 'NoneType' object has no __dict__` that looks like a contract bug. Set
  `ns['__module__']` (ideally to the file's real name) and `sys.modules[name] = ns` before exec.
- **When a harness dies, suspect the splitter before the contract.** Each fix in a live-cases harness
  (dangling decorators, import stubs, namespace registration) was a test-instrument bug while the
  contract was correct — chase the harness to green before believing any failure the measured thing
  reported.
- **In a verdict taxonomy, treat HTTP code classes as settled evidence.** A 402 payment challenge says
  nothing about a past delivery and never convicts → UNDETERMINED; a 404 is evidence AGAINST delivery →
  NOT_SERVED; a 2xx with a body that is not this intent's answer decides nothing → UNDETERMINED. A
  judge that reads 402 as "did not deliver" pays people for being paywalled, and a judge that accepts
  any 200 JSON accepts forged evidence.
- **Apply the fit gate to existing scaffolds, not just new authoring.** A project folder holding only
  dependency files after its window has passed is a promise nobody kept, and in a project list it
  reads as work in progress. If declared work fails most of the five fit criteria (token reads, yield
  arithmetic — reads with one right answer, no judgment, no consensus), retire the folder to an archive
  with the failing criteria written down, and re-scope it as a normal backend service if it ever
  returns.
