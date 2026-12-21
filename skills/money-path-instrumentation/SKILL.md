---
name: money-path-instrumentation
description: Use when wiring an action log into scripts that move money.
---

# Instrumenting a money path

Wiring a log into a script that moves capital is not an edit, it is a change to the audit of record.
The failure mode is never "the log is missing" — it is **a log that is present, wired, and wrong**,
because its headline query then answers confidently and falsely.

## The four defects this class produces (all four were live in one build)

1. **Defined but never called.** A helper (`_slog_result`) exists, is documented, and has **zero call
   sites**. Every intent it should have closed stays open forever, so a `gaps()`/unfinished query
   reports the whole history as outstanding work. Grep for the call, not the definition.
2. **An env handoff set by nobody.** The reader honours `PARENT_ID`/`STEWARD_ACTION_LOG_PARENT`; no
   caller writes it. The tree is dead code and one action lands as several unrelated top-level events.
   Check every env var the consumer reads has at least one producer.
3. **The verb is not in the gate's list.** The decision logs `recenter`; the script that actually moves
   the bins logs `recenter_engine`, which the downstream classifier does not recognise. The money
   movement is invisible to the gate that exists to catch it. Enumerate verbs from the call sites, not
   from the docs.
4. **Tests write to the audit of record.** Running the suite appends real-looking events for dry runs
   that touched nothing. Point the log path env var at a temp file inside the test's `run()` helper.

## The wrapper contract (Python)

One module, `run_logged(actor, verb, main_fn, ...)`, applied at `__main__` only:

- **The script's exit code is the verdict** — re-raise unchanged; instrumentation never gets to vote.
- **A timeout (RC 124) reaches NO verdict**: write the result `final=false` so the intent stays open.
  A transaction may still be settling; closing it is a false negative inside the log built to stop them.
- **Receipts scraped from the script's own stdout are CLAIMED**, never confirmed: `verified: false`.
- **Fail-soft in three places**: missing module → run unlogged; unwritable log → empty id, carry on;
  a malformed note → never lose the result line.
- Guard the import with a fallback that calls through (`def run_logged(...): return _fn()`), so a
  deployment that forgets the module degrades to the old behaviour rather than stopping a trade.

## Shell callers

- Pass the parent as an **env prefix** (`PARENT="$_ID" cmd`), never a bare `export` — a long-lived
  script leaks it into every later call.
- `timeout 5 python3 log.py ...` on every log spawn: a log that can stall the trade it describes is
  worse than no log.
- String-compare the rc (`[ "$rc" = "0" ]`), never `-ne` on a possibly-empty value.
- **Close the intent on the refusal path too**, not just the success path.

## Prove the ledger can READ a rail before anyone spends on it

A payment rail the product advertises is a claim; a rail the ledger can reconcile is an instrument.
**Wire the reader first, then ask for the spend** — otherwise a real payment lands, the verifier cannot see
it, and the record says *nothing happened*. The payer is out the money and the ledger is confidently wrong.

- **Beware the default branch in a rail switch.** A mapping written for two chains of the form
  `rail = "a" if x in (...) else ("b" if y in (...) else "a")` silently routes every future chain to `a`'s
  reader. A non-EVM settlement is then looked up in the wrong network, returns nothing, and is filed
  **unreconciled** — indistinguishable from a payment that never happened. Detect an unknown rail
  **positively** (matched on its own identifier/prefix) and make the fallthrough loud, not silent.
- **Each chain family needs its own receipt primitive.** An EVM receipt has a hex `status` and `logs`; a
  Solana transaction has `meta.err` (`null` = success), a `slot` instead of a block number, and no logs.
  Read `getTransaction` with `jsonParsed` and derive the amount from the **token balance delta for the
  destination owner** (`postTokenBalances` minus `preTokenBalances` filtered by mint and owner), not by
  scraping instructions.
- **A native transfer is not a settlement.** A fee payment or a dust transfer of the chain's own coin to the
  payTo address is not the stablecoin invoice being paid; match the **token mint and the owner**, and ignore
  everything else. State which one you found when reporting a lone inbound transaction.
- **Test the reader with a transaction that must fail.** A fabricated signature/hash must return `None` and
  be reported unreconciled. A reader that returns something for garbage is inventing receipts; run that case
  every time you add a rail, alongside one real confirmed transaction from the chain.
- **Read-only means read-only.** A verifier never signs, sends or broadcasts, and does not "just try one tiny
  call" to see whether the rail works — that is a spend and it belongs to whoever holds the key. When asked
  to prove a rail, hand back the exact command and the amount, and let the key holder run it.

## Count settlements PER RAIL before claiming the rail works

**A total settlement count says nothing about which rails it used.** Measured: 24 settlements, every one
`rail: base`, while the 402 challenge advertised a second rail too. Every public claim built on "we settle
N payments" was accurate in aggregate and misleading in the only dimension that mattered — the new rail
had been **offered, never proven**.

- **Group the ledger by rail and print the per-rail table, not the total.** A rail with zero rows is
  *advertised*; a rail with rows is *proven*. Those are different words and must never be swapped in a
  report, a listing, a grant application or a PR body.
- **A zero-settlement rail is not a bug by itself** — it may simply be waiting for a funded caller. The
  bug is claiming it works. Say "offered in the 402, no settlement yet" and name what would change it.
- **One bounded, real call is the whole proof**, and it belongs to whoever holds the key: prepare the exact
  command with a hard spend ceiling that refuses before signing, hand it over, and record the receipt when
  it lands. Repeating the claim without the call is how a caveat survives for weeks.
- **Correct the claim wherever it was already published** — PR bodies, comments, catalogue copy, grant
  tables. A caveat added to the newest document while four older ones still overstate is the same defect
  with a longer tail.

## How to prove it (not "it looks wired")

- **Execute the shipped bytes.** Extract the helper function text from the real script with a regex
  and run it against a throwaway log — a reimplementation in the test drifts from the script silently.
- **A/B against a de-instrumented copy** for "did my change break this?": copy the file, make the log
  import raise, run both, diff stdout. Live inputs (gas price, balances) differ between runs — diff and
  say which lines moved.
- **Grep the wiring, not just the presence**: every `exit` after the intent must be preceded by a
  result call; every spawn must carry the parent id.

## Hazard: replace-scripts on money-path files

A regex/replace script over a large money file will eventually keep a stray `)` and produce a
SyntaxError in code you did not intend to touch. It happened twice in this build.
**Patch surgically, then run a syntax check after every single edit.** Back up first; restore, do not
improvise a repair.

## Deploy ≠ commit

When the running copy lives outside the writable tree (root-owned, another profile), say **"code proven,
not deployed"** and name the exact release command. A green suite over a tree nobody runs is the same
defect one level up.
