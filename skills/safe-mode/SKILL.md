---
name: safe-mode
description: "Use before any capital call. State parameters, then stop."
version: 1.0.0
author: gentech-treasury
license: MIT
metadata:
  hermes:
    tags: [treasury, capital, confirmation, guard, governance]
    related_skills: [gentech-treasury-actions, councilman, measured-claim-check]
---

# Safe mode — state the parameters, then stop

<the user>, 2026-11-22, after five US banks moved AI-agent losses onto customers: **"Safe mode."**

## When to Use

**<the user>'s scope, 2026-11-22: *"It's mainly for interaction with funds and on ramps, we know the risk with
crypto."***

**IN SCOPE — the gate fires on the boundary where a third party holds or moves the money:**

- **On-ramps** — fiat → crypto, card/bank purchases, KYC platforms, exchange deposits
- **Off-ramps** — crypto → fiat, withdrawals to a bank, custodial redemption
- **Funds interaction** — anything touching a bank account, a custodial account, a brokerage ledger, a payment
  processor, a card, or a platform that holds credentials
- **Any instruction that would hand an account, login, or scoped key to a third party**

**OUT OF SCOPE — do not gate these. Crypto risk is accepted by the principal:**

- On-chain buys, sells, LP entries, perp ideas, rebalances, rung fills on a venue we already hold keys for
- Market calls, levels, stops, verdicts

**Why the split is right:** the risk being guarded is not "crypto is volatile" — it is **"a third party holds the
authority, and their terms assign the loss to the customer."** That is the on-ramp boundary. On-chain, we hold no
authority at all, so there is nothing to disclaim.

## The rule

**Before going further, state five things, then WAIT for an explicit yes:**

| field | must be |
|---|---|
| **asset** | the exact symbol, and the venue/rail it trades on |
| **size** | the dollar amount, and the share of budget it represents |
| **level** | the entry price or range, quoted from a measurement with its timestamp |
| **stop** | the level that ends the trade, and how far it is from entry |
| **falsifier** | the specific, checkable condition that proves the call wrong |

**Then stop.** No second recommendation, no "shall I proceed", no acting on a previous yes.

## A payment client's refusal list — refuse BEFORE signing, not after

**When the agent itself is the buyer (a metered API call, a paid endpoint, a test purchase), the parameter table is
not enough — the client must be unable to overspend even if the prompt is wrong.** Build the refusal into the code and
order it so every check runs against the *challenge* before any signature exists:

1. **Fetch unpaid first.** Read the 402 / payment challenge, decode it, and print asset, network, amount and payee.
2. **Cap.** Refuse any amount above a hard constant. A refused run is a result; an authorised overpay is a loss.
3. **Payee allowlist.** Refuse unless the payee equals the address you expect — a challenge is attacker-controlled
   and a wrong `payTo` pays a stranger.
4. **Asset + network allowlist.** Refuse unless the asset contract and chain id are the expected ones; the same
   symbol exists on many chains and one is worthless here.
5. **One request, no retries.** A retry loop around a payment is how a bug becomes a repeated spend.
6. **Read the key from a mode-600 file inside the process.** Never print, echo, log or return it, and never pass it
   as a CLI argument where it lands in shell history.

**Then verify the spend by receipt, not by exit code:** the transaction hash, the transferred amount from the token's
own `Transfer` log, and the payer/payee addresses. A 200 response proves the server answered; only the log proves the
money moved and to whom.

**Keep the five-field statement even for out-of-scope on-chain spends.** The gate does not fire, but the record is
what makes the spend checkable later — and an approval for "a few cents" does not authorise a different amount.

## Why a prompt is NOT the protection

There are three layers, and they are not equal:

1. **No key at all** — the standing hard rule. Nothing can happen, so nothing needs confirming.
2. **Allowlist gate** — `tools/capital_guard.py`. Structural, per-tenant, fails closed.
3. **Confirmation prompt** — the weakest. *Advisory.*

**A prompt is a UI control.** If the agent holds a key, a prompt is skipped by a bug, a `--yolo` flag or a
prompt-injection. It guards against accidents, never against authority. **And confirmation fatigue is real** — a
dialog that appears twenty times a day gets clicked unread, which is how "are you sure?" becomes decorative.

**So safe mode is not a dialog. It is the discipline that keeps the judgement where the human is.**

The failure mode it targets is **drift** — the agent quietly widening a size, moving a stop, or restating an old
level as current. That cannot be fixed by a key policy, because no key is involved in a sentence.

## What safe mode does NOT do

- **It is not a write path.** It authorises nothing. A yes to a parameter list is not a transfer.
- **It does not replace `capital_guard.py`.** That gate decides whether an *address* is approved; safe mode decides
  whether a *recommendation* is fully stated.
- **It does not make the call right.** It makes the call checkable.

## The five-field test, applied

**This example is an ON-RAMP shape, because that is where the gate belongs.**

**Wrong:** *"I'd wire $50 into the exchange."* — no venue, no fee, no withdrawal path, no way to lose.

**Right:**
> **ON-RAMP · $50** into an exchange account — **deposit method** bank transfer (0.0% fee) vs card (≈3%, $1.50)
> · **timing** 1–2 business days vs instant · **withdrawal path back** is the same account (name must match)
> · **risk to you** the platform's terms, not ours — once it holds the funds, its terms govern
> · **what would make this wrong:** a fee above X, or a withdrawal path that does not return to a verified account.
> Say the word and I'll re-check fees before you move anything.

**For an ordinary on-chain buy, the parameters still get stated — but there is no gate and no wait.** Crypto risk is
accepted; the numbers are for the record, not for permission.

> **LINK** · $12.50 · entry $8.791 (Binance.US, just now) · stop $7.37 · falsifier: weekly close below the 200W MA
> with no reclaim.

**Note the last clause in the on-ramp example.** A yes does not authorise action — it authorises the *next
measurement*. Every price and fee in that table has an age, and the age is what kills a stale approval.

## Reading back an approval

- **A yes applies to the parameters as stated, not to a later version.** If any of the five fields changes, restate
  all five and ask again.
- **An approval does not expire politely — it expires at the next measurement.** If the level was quoted at
  $58,661 and the market is at $60,608, the approval is stale and must be re-taken.
- **Never bundle.** Three trades in one message is one approval for three decisions; ask for each.

## Evidence this earned its place

**Citi Section H**, **PNC**, **Chase**, **Bank of America** (27 Oct 2026) and **Wells Fargo** (24 Nov 2026) all
now treat an AI agent's activity as the **customer's own**, even when the agent ignored instructions or a password
it held was leaked. **The terms disclaim on access, not on conduct.**

**Onchain is harsher still:** a bank transfer can be disputed; an onchain transfer is final. So the same mistake is
*less* recoverable on these rails, which is why the rule binds tighter here than at a bank.
