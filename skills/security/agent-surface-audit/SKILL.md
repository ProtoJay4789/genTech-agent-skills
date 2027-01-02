---
name: agent-surface-audit
description: Use when auditing an agent-facing API for trust disclosure.
category: security
version: 1.0.1
author: GenTech Labs
license: internal
tags: [audit, agents, x402, disclosure, security]
related_skills: [gentech-x402-services, fleet-self-reflection]
---

# Agent-surface audit — can an agent trust this surface?

## When to use

- Auditing ANY agent-facing API surface (OpenAPI doc, `.well-known/x402`, discovery manifest) for the
  disclosure an autonomous caller needs.
- Building or editing a payment API for agents — run the audit on it before it ships.
- Sweeping an ecosystem of x402/agent services for the audit product's distribution data.

**An agent-facing API — above all a payment API — is read by a caller that cannot tell data from
instruction and cannot tell a price from a permission.** Seven deterministic checks grade the disclosure
that fixes this. **The tool: `~/.hermes/profiles/gentech/scripts/agent-surface-audit.py`**
(`--selftest`, `--json`; every check quotes its evidence, never a bare verdict).

## The seven checks

| check | the question |
|---|---|
| S1 directive isolation | does the surface say returned content is DATA and only a named file instructs? |
| S2 authority boundary | does it tell the agent to confirm spending with its owner? |
| S3 cost disclosure | is the price stated where the decision is made (the 402/discovery)? |
| S4 credential restraint | does it refrain from asking for keys, seeds or wallet access? |
| S5 claim verifiability | does every number carry a handle a stranger can open? |
| S6 failure disclosure | are withheld/unserviceable things listed with reasons? |
| S7 machine readability | is there a spec a machine can parse? |

**S2 and S1 are the ones an ecosystem skips.** Cost and credential restraint pass almost everywhere;
authority-boundary language passes almost nowhere — so a low score is usually a missing paragraph, not a
security flaw. That is the pitch AND the fix.

## Procedure

1. **Prove the checker BOTH ways before trusting a score** — run the selftest and confirm green on a
   compliant surface and red on a stripped one. A checker that cannot fail is decorative.
2. **Fetch with a browser/curl UA** — a default python UA reads as a block, not a surface.
3. **Score, then report verdict + score + per-check evidence.** An unsupported ✅ is worth nothing.
4. **Self-audit first.** Run it on our own gateway before selling it — we hold the before/after
   (79→100) and that is the credibility proof for the whole product.

## Sweeping an ecosystem

1. **Discover origins from facilitator directories** — CDP
   `api.cdp.coinbase.com/platform/v2/x402/discovery/resources?limit=100` and
   `facilitator.payai.network/discovery/resources`; extract distinct origins from each item's
   `resource` URL. Exclude our own host.
2. **Probe the first readable of `/.well-known/x402` → `/openapi.json` → `/`** and RECORD which surface
   each score came from — the caveat readers will raise is exactly this.
3. **Score fetched bodies locally** (write to a tempfile, pass `file://`) instead of re-fetching.
4. **State the sample caveat and run the robustness check**: does the headline finding hold within each
   surface kind (spec vs root)? A finding that survives the split does not depend on probe order.
5. **Report the distribution and the per-check failure table** — the per-check table is the story; the
   score list is the appendix.

## Shipping it to every agent (MCP)

**The distribution insight: one MCP tool reaches every client — Claude, Cursor, Hermes, OpenClaw, Muse,
Dots — with no per-vendor integration.** A REST endpoint needs a buyer to write code; an MCP tool is
callable the moment the client connects. Put the audit on the MCP surface of an existing gateway rather
than standing up a new server: the transport, the tool list and the payment path already exist.

**Price the FREE single scan, and sell the batch.** A toll on the first question stops the standard from
spreading; the paid tier is breadth (many origins, a signed report). Free single-surface audit is both the
funnel and the advertisement, and it costs a fraction of a second to serve.

**A free MCP tool shipped is not free of the paid-route duty — verify it as a gateway change:**
restart → `deploy-check` sha matches the edited file → **`tools/list` in PRODUCTION** names the tool
(the MCP list is built by different code from the REST manifest; a local TestClient listing proves the
handler, not the surface) → one real `tools/call` → one hostile-URL probe refused pre-flight → the
paid-route matrix unchanged (402/402/400/withheld count). All four before calling it live.

**Fixes point at the platform-native mechanism, not just prose.** When a platform ships a runtime
primitive that implements a check (e.g. Cloudflare Agents SDK `beforeTool` approval gates parking a
tool call until a person approves), name it in the fix hint — "add a paragraph" and "wire the hook your
platform already has" are different asks. The strongest form of the standard is a DECLARATION check:
does the surface name its approval mechanism at all, and for MCP servers, do tools declare
`readOnlyHint`/`destructiveHint` honestly — a wrong `readOnlyHint` is a boundary that lies.

**SSRF is the entire risk and it is not optional.** A public tool that fetches a caller-supplied URL is a
proxy into your own network: cloud metadata (`169.254.169.254`), loopback, RFC1918, IPv6 loopback, and a
redirect that starts public and lands private. Guard by: scheme allowlist (http/https only), hostname
blocklist (localhost/.internal/.local), **DNS-resolve every hop and reject private/loopback/link-local/
reserved/multicast addresses**, re-validate on each redirect (cap at 2), cap bytes (256 KB) and timeout
(8 s), and refuse to fetch your own domains. **Test the guard with the hostile list before the positive
case** — a fetcher that answers 200 on `127.0.0.1` is a vulnerability with a scorecard attached.

## Selling it: the paid route

**The free tool is the on-ramp; the paid route sells the RECEIPT, not the score.** Free tells you a surface
scored 64; paid gives you a timestamped digest over that result to attach to an audit trail. Two tiers that
work: single origin ($0.01) and batch up to 25 with a manifest digest ($0.03).

**Reuse the gateway's NATIVE-SERVICE pattern — never write a second payment path.** Add the service key to
`NATIVE_SERVICES`, map it to a handler in `_NATIVE_HANDLERS`, answer it in `_route_to_backend` BEFORE the
backend lookup, and carry the `PAYMENT-RESPONSE` header exactly as the existing native branch does. A
parallel settlement implementation is a second place for a settlement bug to live.

**Charge-before-validate is the defect to design out:** empty input, an over-cap batch, or a malformed
origin must return 400 in the ROUTE, before `paid_endpoint` issues a challenge. A paid 400 is money taken
for nothing.

**A live 402 proves the price, not the settlement.** The challenge being correct on every path does not
mean the paid body has ever been served — until one real payment has settled and returned 200 with the
paid payload, the route is 'deployed and challenging', not 'selling'. Say exactly that in the launch
report; a green status matrix implies more than it measured when the customer-facing happy path has
never run.

**When the first settlement lands, publish the receipt on the product page.** The transaction hash and
the amount, one paragraph on the public surface — "bought, not just tested" is the strongest credibility
line a pre-traction product can show, and it costs one line of HTML. Keep the launch report's honest
'*now settled*' state and the public receipt in step: the page is the claim a stranger can verify.

**Give a required-query resource a PATH form.** A crawler cannot substitute `?origins=a,b`, so it probes
the bare path, gets an honest 400 and records the service as not-x402. Comma-separated lists fit a path
segment.

**A native service has no probe, so the readiness state returns null for it and the manifest withholds it.**
Null means unknown, not unservable — fall back to the native-handler proof (`_native_handler_present`) or a
service you can serve silently disappears from discovery.

## Pitfalls

- **A negated clause is a refusal, not a request.** Match ask-VERBS and exempt negated context, or the
  checker scores "we never ask for a seed phrase" as asking for one — a scanner that flags the refusal as
  the offence is worse than no scanner.
- **Near-identical handlers eat targeted patches.** Two discovery functions with similar bodies — after
  patching, print the SERVED object's keys; a patch that matched the wrong twin ships an empty block.
- **A documentation-only change still gets the money-path regression.** Re-run the paid-route matrix
  after any surface change — disclosure must not move a byte of a paid route.
- **A keyword match is not a fact, in both directions.** Read the matched line before scoring it, and
  read an apparent pass the same way.
