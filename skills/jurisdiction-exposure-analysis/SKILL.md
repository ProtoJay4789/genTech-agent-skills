---
name: jurisdiction-exposure-analysis
description: "Use when asked if you can do X in country Y."
category: research
version: 1.0.0
author: Treasury seat
license: MIT
tags: [jurisdiction, compliance, tax, residency, crypto, research]
metadata:
  hermes:
    tags: [jurisdiction, compliance, tax, residency, crypto, research]
    related_skills: [measured-claim-check, financial-content-compliance, rail-integration-evaluation]
---

# Jurisdiction exposure analysis

## When to use

Someone asks a personal-exposure question about a country: *"am I allowed to use my crypto card there?"*,
*"do I owe tax if I trade from there?"*, *"can I transact while I'm visiting?"*, *"how would they even know?"*.

This is **not** a claim check. Grading a country's policy and computing a person's exposure are different
jobs that share a vocabulary. (For the claim-grading half — a ruling, a bill, an agency posture — load
`measured-claim-check`.)

## The procedure, in order

### 1. Split the question into three gates before answering anything

"Is crypto legal in X?" is unanswerable as phrased, and answering it as one yes/no is the standard error.
Three separate gates apply, and they bind different people:

| Gate | Who it binds | What it decides |
|---|---|---|
| **Operator licensing** | the exchange, broker, custodian, payment provider | whether the platform may serve residents — **usually NOT the customer** |
| **Personal prohibition** | you | whether an activity is banned for the holder (payments, mining, certain tokens) |
| **Tax** | you | what you owe, and **where** — the gate that actually costs money |

**Most countries are permissive at gate 2 and expensive at gate 3.** Saying "it's legal" without the tax gate
is the answer that gets someone fined.

### 2. Establish the person's STATUS first — it decides everything downstream

Residency is a **day-count or ties test**, not a citizenship or visa question, and it is the input to gate 3.
Get the threshold from the statute or the revenue authority, state the count, and compute the days remaining
in the current year if the person is close to it.

- **Non-resident** → usually taxed on domestic-source income only; foreign income often outside the net
  whether or not it is remitted.
- **Resident** → worldwide or remittance-basis depending on the country, and the remittance rule usually has a
  look-back that closed the "leave it offshore until next year" trick.

**A tourist and a resident of the same country are living under two different rulebooks.** Ask which one the
person is, or answer both columns.

### 3. Find the carve-outs, then check WHO they apply to

Tax exemptions for crypto are usually **venue-conditioned**, not activity-conditioned: gains realised on a
**locally licensed** platform are exempt while the same trade on a foreign venue is fully taxable. This is the
single most valuable sentence in most country answers, and it is invisible in headline summaries.

- Quote the exemption **with its condition and its sunset**.
- Then say plainly whether the person's venue satisfies it. A US or offshore venue almost never does.
- Say what the alternative basis is (progressive scale, flat rate) rather than leaving a gap.

### 4. Answer "how would they know?" with the reporting instruments, in order of reach

The honest answer is almost never "they don't". Rank the channels:

1. **Automatic exchange from the platform.** The crypto sibling of CRS — the Crypto-Asset Reporting Framework —
   obliges reporting platforms to hand over identity, balances and gross proceeds to their home authority,
   which then swaps. **Look the country up in the OECD Global Forum commitment list and quote the list's own
   update date and the country's exchange wave** — never a remembered year. This is the channel that makes
   "offshore" a tax position rather than a hiding place.
2. **Licensed-venue KYC**, plus record-keeping on fiat↔crypto pairs.
3. **Border and cash rules** — physical currency declaration thresholds. Note explicitly whether in-wallet
   crypto has any declaration regime at the border; usually it does **not**, and saying so prevents people
   packing their hardware wallet in fear while ignoring the cash limit.
4. **On-chain finality** — public and permanent, but not a discovery mechanism on its own; it is what makes a
   restitution order possible, not what finds you.

### 5. Separate what is IN FORCE from what was ANNOUNCED

Give every measure a status, because a regulator's announcement is not a rule:

| status | meaning |
|---|---|
| **in force** | cite the instrument and its effective date |
| **announced, guidelines pending** | a plan; say so, do not apply it |
| **under assessment** | a direction of travel; say so |
| **UNVERIFIED** | secondary reporting only — label it and do not let it decide anything |

**A framework's effective date and its implementing guidelines are two dates.** An ETF regime can be in force
while the operational rules under it are unpublished; a payment restriction can be announced for a quarter
that has not arrived. Report the column, not the intention.

### 6. Map the regulator, not the party

When the question is "is the government hostile?", the answer is almost never a party label:

- **Name the agency holding the pen** for each question — central bank, securities regulator, tax authority,
  immigration. A jurisdiction can **open one door and close another in the same quarter** (a new ETF listing
  regime beside a stablecoin-corridor crackdown), and that is not incoherence, it is a perimeter rule.
- **The axis that predicts outcomes is "inside the perimeter vs outside it"**, not friendly vs hostile. Ask
  what is licensed, identified and onshore; that is what gets accommodated, and whatever sits outside it gets
  tightened.
- **Check the actual record before repeating a political narrative.** Coalition, election date and the named
  ministers are checkable facts; a story about which party would fix it usually fails against the instruments
  actually issued, and often the same party championed and then reversed the neighbouring policy.

### 7. Handle the payment-vs-tax trap explicitly

Card and stablecoin spending is where these answers go wrong, because **the payment and the disposal are two
events**:

- A crypto card **converts at the point of sale and settles fiat to the merchant through the card network** —
  the merchant never receives a digital asset. So there is no local crypto-payment event, and operator-level
  payment prohibitions do not reach it.
- **The conversion is a disposal** at home: realised gain or loss on every purchase. Spending a stablecoin
  makes that near-nil; spending a volatile asset makes every coffee a taxable event. Say both.
- **Whether a card payment counts as a remittance is usually UNVERIFIED.** Read literally, the money never
  enters a local account; read by purpose, goods and services received locally are the inflow. **Name both
  readings, mark the item as needing a local adviser, and do not pick one.**
- Check the **issuer's** country availability too — a card limited to one country's residents is an issuer
  constraint that no destination-country rule change will fix.

### 8. Close with the boundary, in one sentence

**This is research, not legal or tax advice**, and exactly one question in the answer should be named as the
one to take to a licensed local adviser. Naming it is what makes the rest usable; hedging everything makes the
answer worthless.

## Reporting shape

1. **The one-line answer**, phrased as the gate that actually applies ("the licensing duty is on the operator,
   not on you").
2. **The status table** — non-resident vs resident, and what each owes.
3. **The carve-outs** with their conditions.
4. **The discovery channels**, ranked, with the commitment-list date.
5. **The payment-vs-tax paragraph** if the question involves spending.
6. **What is in force vs announced**, as a small table.
7. **The boundary** — not advice, and the single question for a local adviser.

## Pitfalls

- **Issuer distribution restrictions bind the HOLDER, not just the platform.** Before judging any tokenized asset
  (RWAs, tokenized stocks), read the ISSUER's terms — not the DEX, not the aggregator. If the issuer restricts
  distribution by person-class (e.g. "not available in the U.S. or to U.S. persons"), that binds the buyer
  regardless of venue: a permissionless pool with no KYC cannot consent on their behalf, and "the pool let me"
  is not a defence. This is a different line from operator licensing — operator rules bind the platform;
  issuer/holder-class restrictions bind you. Check the issuer's own site for the restriction text and quote it.
- **Do not call an advisory "not a rule" without reading who it binds.** Softening a prohibition into an
  "advisory" because it does not bind *you* is a factual error the reader will catch. Word it precisely:
  *"operators are prohibited from facilitating X; that prohibition binds the operator, not the card network."*
- **"Not legal tender" is not "illegal".** Most jurisdictions that deny currency status still permit holding
  and trading. Separate currency status from legality from tax, every time.
- **Do not take a country's rules from a law-firm explainer or a marketing video.** Those are claims about the
  instrument. Go to the decree, the regulator's own page, or the revenue authority's published guidance, and
  cite the instrument by name and year.
- **Do not quote a headline rate without its condition and sunset.** A 0% rate that applies only to a licensed
  local platform is a trap when quoted bare.
- **Residency is not citizenship and not a visa.** A long-stay visa can be short of the tax day-count; a
  retirement visa can exceed it. Compute days, not labels.
- **Do not let an announcement date become a compliance date.** "Enforcement begins next quarter" is not in
  force, and telling someone they must comply today manufactures a problem.
- **The home country does not stop applying because the person moved.** Worldwide taxation on citizenship or
  residence follows the person; a change of location is not a deferral.
- **File the answer as a durable note with an `as_of`**, beside the country's other entries, so the next
  question extends it instead of re-researching it. Country rules move; an undated note becomes a trap.

## Country notes

Topical depth for a specific jurisdiction lives in `references/<country>.md` — verified thresholds, instrument
names with years, what is in force versus announced, and the items marked UNVERIFIED for a local adviser.
Start with `references/thailand.md`; extend the file rather than starting a new one for the same country.
