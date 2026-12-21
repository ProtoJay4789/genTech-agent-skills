---
name: x402-audit-engagement
description: "Use when auditing another company's x402 API."
version: 1.0.0
author: Gentech
license: internal
tags: [x402, audit, discovery, pricing, mcp, consulting]
metadata:
  hermes:
    tags: [x402, audit, discovery, pricing, mcp, consulting]
    related_skills: [discovery-and-listing, x402-api-compliance, claim-provenance]
---

# x402 audit engagement — audit SOMEONE ELSE's API, not ours

## When to Use

- A prospect asks whether agents can find and pay their API.
- You are producing the paid audit (tier 1) or its sample report.
- You need to judge a competitor the way an agent would meet them.

**Do not adapt our own compliance checkers for this.** `surface-agreement.py` compares eight surfaces
against OUR readiness gate and `mcp-budget-test.py` measures OUR tool list; neither takes a URL. The
vendor-neutral instrument is `agent-audit.py`.

## Procedure

### 1 · Run the audit against a live base URL

```bash
python3 /opt/data/profiles/gentech/scripts/agent-audit.py --url https://api.example.com --name "Example Co" --json /tmp/a.json
```

Exit contract: `0` clean · `2` findings · `3` BLIND. **BLIND is its own code** — a tool that reports
"clean" when it could not read the target is the defect the whole audit exists to catch. Copy the script
to each seat's `scripts/` before a seat other than gentech runs it.

### 2 · Read the raw files before believing any finding

For every CRITICAL, fetch the page or file that produced it and look. The audit is a candidate generator;
the verdict is a human read. A paid audit that accuses a working API is worse than no audit.

### 3 · Render the report from the JSON, never from prose

```bash
python3 /opt/data/profiles/gentech/scripts/agent-audit-report.py --json /tmp/a.json --out report.html
```

Every finding must print the check that fired and the request that produced it, so the reader can
reproduce it with one `curl`. **State what was NOT tested** (settlement, uptime, auth, rate limits, data
quality) — an audit that hides its boundary is a sales letter. Verify the render by screenshot; a
successful write is not a correct layout.

### 4 · Check the claim gates before anything is published

A figure in the report is a claim: name the instrument beside it, and never round a count you did not
classify. See `claim-provenance`.

## The four false positives this instrument has produced — check each before reporting

**Every one was a confident, wrong accusation against a working API.**

| Assumption | What it gets wrong | Correct handling |
|---|---|---|
| One manifest shape | Manifests differ: `services` as a dict keyed by service, or `resources` as a list keyed by `url` / by `resource` | Normalise all shapes (`x402_manifest_shapes.py`); report a shape you cannot read as **unverified**, not broken |
| A price on every route | One manifest-wide `offer` price is a summary, not a per-route claim; sibling routes can be priced differently in prose | Compare only route-scoped prices; report a manifest-wide price as a MINOR "priced only globally" |
| Every paid route answers 402 | A free route (price `0`) legitimately answers `200` — an index or quote endpoint | Expect the status the manifest's own price implies; a priced route must challenge, a free one must not |
| Every `404` is their defect | A `404` on a URL **you** filled from a placeholder (`{address}`, `{symbol}`) is your sample being invalid for their data | Downgrade to MINOR "parameter was filled by the audit — verify by hand"; only an unfilled URL that 404s stays CRITICAL |

**Generalise it:** the auditor is confident and wrong wherever it assumes one shape, one price model, or
one status code. Build a test per correction, including paths that **must still be flagged** (real source,
`.env` in a config dir) — a fix that also silences the real defect is the same bug wearing a hat.

## What the seven checks are, and why each exists

```
1 discovery      /.well-known/x402 reachable, valid JSON, a readable route list
2 the quote      unpaid call answers 402 with a decodable challenge
3 the rails      network / asset / amount / payTo present; Base needs extra.name "USD Coin"
4 price truth    the manifest price EQUALS the amount in the live challenge
5 agent text     /llms.txt exists and names the routes
6 mcp            /mcp answers tools/list; names map to the manifest; size vs the budget
7 documentation  /docs resolves and contains a runnable command
```

**A probe route that 200s where a price was advertised, and a `/docs` that exists with no command in
it, are the two findings that most often turn up on real sellers** — the payment works and the discovery
does not, which is exactly the gap the service sells into.

## Reporting rules that keep it sellable

- **Find one thing on the prospect's own API, not a competitor's.** Demo findings on a third party are
  fine for a sample; a client's report cites their own calls.
- **Never publish a named third party's findings without a decision to do so** — the sample report is an
  internal artifact until someone says otherwise.
- **Quote the number the instrument produced, with its scope.** A tools array and the whole JSON-RPC
  envelope are different measurements; say which one the budget refers to.
- **A clean result is a deliverable.** "No findings — an agent can find this API, read its price, and pay
  it" is worth paying for, and it is the sentence that proves the audit is not an upsell funnel.

## Related

- `discovery-and-listing` — where to publish once the API is auditable
- `x402-api-compliance` — the fix side, and per-facilitator indexing
- `claim-provenance` — a number without its instrument
