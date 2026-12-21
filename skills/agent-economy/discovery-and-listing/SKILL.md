---
name: discovery-and-listing
description: "Use when a live agent service gets no traffic."
tags: [discovery, listing, x402, erc-8004, mcp, a2a, directories, reputation, distribution]
trigger: "When a live, working agent service still gets no traffic. When listing/submitting to a directory, marketplace, facilitator or registry. When a listing was accepted but nothing shows up. When asked 'why aren't we getting found?'"
version: 1.0.0
author: Gentech
---

# Discovery & Listing — getting noticed in the agent economy

Full playbook (layers, gates, validators, the surface registry and the funnel):
**`references/surface-registry.md`** — before submitting.  **`references/catalogue-friction-and-drift.md`**

**The hard lesson, measured on ourselves:** a service can be completely built, correct, payable and
live — and still be invisible. Every surface has its own gate, the gates are unrelated to each other,
and each one fails silently. "We're not getting found" is almost never one bug; it is a stack of
unchecked ones.

## The layers, each with its own gate (all observed first-hand)

| Layer | What it gates | Real rules we hit |
|---|---|---|
| **Payment / facilitator** | whether a settle is accepted | Facilitators are per-protocol and differ. CDP: no gating on payer/payee being registered (they told us directly) — the trap is a **307 instead of 402**, i.e. the advertised resource URL must equal the route that challenges. OKX: rejects **multi-network `accepts[]`** and unknown extension blocks. Dexter: expects a different SDK envelope. |
| **Directory / registry** | whether you appear at all | 8004scan: card needs a top-level `type` and `services[].endpoint` (we shipped `url`, so their parser extracted **nothing** — 11 warnings, `services: null`). Re-parse is **owner-signed and cooldown-limited**, and derived fields come from a **separate scoring pass**. x402-list: graded compliance + an ownership proof file at a well-known path. GitHub-catalog PRs: a PR from an account invisible to logged-out readers **does not exist** to crawlers. |
| **Protocol** | whether an agent can call you | MCP (`tools/list` shape, POST JSON-RPC), A2A (`/.well-known/agent-card.json`), x402 (402 + `accepts[]`). Declaring a protocol you don't serve is a falsifiable claim in public metadata. **And verify a protocol's IDENTITY before promising it** — a name offered alongside x402 is not automatically an x402 revision; one was another company's gasless scheme, and "supporting" it means their settle path. A protocol counts as supported only when a live request proves it (`references/directory-preflight-apis.md`). |
| **Identity / reputation** | whether you get chosen | ERC-8004 registries. Score tracks **feedback count**, and feedback is written by real callers with a real client address. It cannot be self-manufactured. |

## The procedure — for ANY new surface

1. **Ask who the buyer is and how they search**, not how to list. Listing is not distribution.
2. **Probe the surface's own validator with the real artifact.** Never trust its docs; docs and
   validators disagree constantly. Submit the real thing and read the exact error.
3. **Capture the failure text verbatim** — it usually names the missing field (`Missing required
   field: type`, `Agent has no endpoints configured`).
4. **Fix the canonical artifact once**, regenerate every copy from it, and verify the **served bytes**
   (repo/vault/webroot drifting apart is normal).
5. **Write the gate into the surface registry as a test** so the next regression is caught by us, not
   by a reviewer.
6. **Probe before you declare.** Every capability in public metadata must answer 200 right now.
7. **Before EVER saying "we are not listed", run the owner lookup, not a page walk.** Ask the catalogue
   for YOUR identifier (`?payTo=`, merchant route, resource URL) and confirm the filter works by first
   passing a value you know is present. **A bounded page walk of a large catalogue is not evidence of
   absence** — one pass reported us missing from a 99,564-item catalogue by walking 12,000 of it, and a
   later owner lookup found every entry. A bare-array read of page 1 is the same trap one size smaller.
   **The failure mode is asymmetric and it matters: a false "we are invisible" sends the whole team to fix
   discovery that already works, while a true "we are invisible" costs only a delay.** So the claim carries
   the burden of proof — name the query, the filter control, and the pages scanned, or report **UNKNOWN**.

## Measure the space BEFORE you build for it — the user's rule, and it is cheaper

**"Let's check everything first before we start implementing — could save us time and money."** When a
visibility problem looks like it needs work, spend the first hour **reading the space** rather than building
for it: the directory's own validator, the ecosystem's published buyers-vs-sellers totals, your listing state
(`registered: []` vs entries), and your own traffic ledger bucketed by UA. **That hour repeatedly converts
"build an instrument to explain the number" into "one free action answers it"** — and it is the difference
between a plan and a guess.

- **Prefer the free action to the built one.** A one-button registration that costs nothing tells you whether
  placement moves a caller; instrumentation built first only explains a number you may never have needed.
- **Read the board before sizing the work.** Ecosystem totals answer "is this a market or a directory problem"
  in one page — buyers ≥ sellers means placement is the lever, buyers ≈ 0 means nothing you list will help.
- **Say what the check changed.** A space-check that does not alter the plan is either unnecessary or was not
  read; report the decision it moved.

## Before treating a directory as a target, ask whether its ENTRIES can PAY you

**A directory of payment rails is not a directory of buyers, and being listed where nobody transacts is
decoration.** When a new index appears, classify every entry by one test: **can that product's client send a
payment to an ARBITRARY endpoint of yours?** Measured over a 30-entry agent-payments index: **5 open x402
clients that could pay any endpoint we advertise · 5 gated or chain-narrow (allowlists, Solana-only) · 6
planned/beta/no published workflow · 13 card rails and own-catalogue checkouts that are structurally
incapable of paying an API · 1 direct competitor.** A listing among those 13 reaches a reader looking for a
wallet, not a service.

- **Read each entry's "how it works", not its category label.** The category is marketing; the sentence
telling you where the payment comes FROM is the fact. *"discovers an endpoint, checks schema and price, signs,
retries"* = open. *"pays our catalogue"*, *"issues you a card"*, *"supported sellers only"* = not a buyer
for you until you integrate.
- **Then prove reach from your OWN request log, one grep per listed name.** Measured: of all 30 names, exactly
one had ever knocked — the directory's own discovery crawler, 191 requests, all `402` — and zero from the
twenty-nine others. **Clients like these discover through catalogues they read, not by crawling the web**, so
"we are not in the catalogue their client walks" is the whole finding, and it is a catalogue problem rather
than a visibility problem.
- **A competitor in the index is a research asset, not a target.** Read their OpenAPI and pricing before
writing a single submission.
- **Say the count you excluded.** "Five of thirty can ever pay us" is the sentence that stops the team
spending weeks on the other twenty-five.

## Positioning outranks placement — and a listing DRIFTS as the product grows

Measured on ourselves, twice: **a correct, live, payable service can be invisible not because nobody
listed it, but because the listing names the wrong CATEGORY.** Our product is an Agentic Treasury, and
the live ERC-8004 metadata + x402 manifest led with *Token security / Rugcheck* — the saturated
category — so directories and agents read us as one more generic security API. **We built treasury-first and
listed security-first.** The code was never the problem.

> **Classification precedes discovery. The category in your metadata decides whether the code is
> allowed to matter** — a perfectly-configured listing that names a crowded category wins nothing.

So before adding ANY new surface, fix the story on the surfaces that already point at you.

**And a listing drifts the moment the product moves.** Any listing that carries a count is a claim
about your surface, and it rots. Measured in one pass: one directory read **6** endpoints, another
**10**, while the gateways served **14**. A directory that undercounts you is actively mis-describing
you — a buyer deciding whether to call is reading a smaller product than you have.

- **Sweep every live listing for the served figure after ANY endpoint/service change**, and read the
  count off the LIVE surface — never off the submission you once made.
- **The front door every listing points at must ANSWER.** A listing's URL is the one thing a directory
drives a human to. Measured: our root returned `403, 17 bytes` — *"a worse impression than a 404,
  because a 403 reads as closed to you"* — so every listing led a buyer to a refusal. Serve a real
  payload at `/` that names the API (see `public-repo-lifecycle`: a dead link invalidates the page).

### Audit your OWN entry's links, not just its counts — a root 200 proves nothing

**Every URL in your listing is a promise, and a listing's link can answer perfectly at the root while
its every functional route fails.** Measured: our own directory entry carried a gateway link whose `/`
returned `200` with a tidy health document — while **all sixteen of its paid endpoints returned `500`.**
**A root-status check passes a surface that cannot sell anything**, so probe the entry's links at the
paths a buyer actually calls, not at the home page.

- **Check the entry's own numbers against the surface it names.** Measured on one entry: it claimed *48
  endpoints* while the linked gateway declared *16* and the estate that actually served had *10*. **Read the
  count off the LIVE surface the entry points at** — the listing, the manifest and the gateway can each
  describe a different size of the same product.
- **One product can exist TWICE, and the listing decides which one a buyer reaches.** Measured: a container
  estate behind an API hostname (which we had just repaired) and an edge/Worker estate under a `*.workers.dev`
  URL (which the entry linked, and which was broken). **Before fixing anything, confirm which estate the entry
  points at** — a fix applied to the wrong one reaches nobody.
- **Correct the entry; do not add a second one.** A self-correction — *"our entry overstated its endpoints and
  linked a gateway that 500s; here are the measurements"* — is a legitimate, well-received contribution, and
  far better received than a fresh placement.
  - **A form-only directory may have NO edit path — read the submission TYPES before hunting for one.**
    Measured: a listing site offered exactly two `submission_type` values (`service`, `facilitator`) and no
    update/claim route at all, so correcting an existing entry had to go through the NEW-service form with the
    correction stated in a free-text `notes` field that names the existing slug and what changed. **That is not
    a second listing — it is the only channel the surface has**, and the notes field is the thing that stops a
    reviewer reading it as a duplicate.
  - **Build the payload from the LIVE artifact, never from memory:** endpoint list and count from the served
    manifest, the category from the platform’s own enum, and the contact address the owner actually reads.
    An endpoint list copied from an old submission is how the entry got wrong in the first place.
  - **Read the response for STATE, not for success.** A form POST commonly answers `303` with an empty body; the
    state lives at the redirect target (`?submitted=1` → *pending review*) and in the record afterwards.
  - **Verify by re-reading the record you are trying to change** — `GET /api/v1/services?search=<brand>` — and
    compare `endpoint_count` / `networks` / `status` against what you submitted. A review that has not landed
    shows the OLD numbers, so the honest report is *"submitted, record unchanged"*, never *"fixed"*. **Keep it to ONE change** (the repo's own rule), **preserve the
  file's line endings**, and verify `git diff --stat` shows a **single insertion and deletion** before you
  open it. A whole-file diff from an accidental CRLF rewrite gets a correction rejected as noise.
- **Match the entry's stated format, not the one already there.** If the contributing guide specifies
  `- [Name](link) - Description.`, a pre-existing em-dash entry is drift to fix, not a style to copy.
- **Know which KIND of list you are looking at before writing a submission.** An *index of indexes*
  (`sindresorhus/awesome` and its peers) accepts **lists, not projects** — its contributing guide has a
  section literally titled "Adding an awesome list". **You appear there by running a curated list, never by
  submitting a service**, and a submission attempt is wasted effort on a surface that has no slot for it.
- **Read the contributing rules for a DELETION bar as well as an addition one.** *"Exclude: dead links or
  abandoned projects"* is the clause that makes a broken link a defect the maintainer wants reported —
  **the same document that governs your submission also tells you a correction is in scope.**

## Two kinds of surface — know which one you are looking at

The registry is NOT a list of submission forms. It holds **two opposite kinds of gate**, and applying
the wrong play costs weeks:

1. **Submit-gated** — a form, a PR, a well-known proof file. The work is the submission.
2. **CLOSED / fed by your own traffic** — the directory indexes only what flows through ITS OWN
   facilitator, or what your own manifest advertises. **There is no form.** The lever is a correct
   manifest plus one real settle; a submission is not merely unnecessary, it is not possible.

- **An empty manifest is a connected pipe feeding on nothing.** Measured: our discovery endpoints
  advertised `services: 0` for months while the real catalog (14 services) sat unmounted — so every
  facilitator-driven index had nothing to catalogue and only 2 services were ever seen. The pipes were
  not broken; they were starved. **Fix the artifact and settle once — then the index follows traffic.**
- **A consumed cooldown is spent.** Where a re-parse is owner-signed and cooldown-limited, **do NOT
  re-submit to nudge a pending record** — you burn the window and can lock yourself out. Monitor, fix
  the cause, then submit ONCE.
- **"Not listed" and "cannot be listed" are different findings.** A surface walked exhaustively
  (thousands of items, zero of ours) is evidence it has **no self-serve path**, not that we forgot a
  form. A facilitator's search API can return `402` with a **0-byte body** — a refusal is not a
  directory.
- **A marketplace that has never paid anyone is retired, not a target.** Check for lifetime payouts
  before investing in a listing: zero lifetime settlements is zero distribution, however good the fit.
- **The same test applies to a FACILITATOR, and the vendor publishes the number on its own page.** Measured: a
  facilitator advertising **44 payment kinds across a dozen chains** with a live `/supported` and a working
  signer — genuinely functional — displayed **`settled volume $0.00 · settlements 0 · counterparties 0`**
  beside an *"endpoint online · last settlement 10 days ago"* badge that contradicted its own zeros. **A rail
  that works and has never carried money is a demo, not a distribution channel** — so never reroute
  settlements to one on the theory that it will produce a listing. Read the settlement board before the
  integration docs, and say which figure you read.

## Presence follows the FACILITATOR — a manifest advertises you, a SETTLEMENT files you

**Two catalogues, same product, opposite verdicts in one pass — and registration was never the
difference:**

| Catalogue | Size | Us? | Why |
|---|---|---|---|
| **PayAI facilitator catalogue** (`facilitator.payai.network/discovery/resources`) | 24,130 | ✅ **19 entries**, every one our payTo | we settled through **PayAI's** facilitator |
| **CDP Bazaar** (`api.cdp.coinbase.com/platform/v2/x402/discovery/merchant?payTo=…`) | 99,564 | ✅ **15 entries — all 14 services** (was **4**, the subset catalogued via **CDP's** facilitator, before we settled through CDP itself) | both catalogues index us; each holds the subset that settled through **ITS OWN** facilitator |

**⚠️ An earlier pass recorded us as ABSENT from the CDP Bazaar and that was WRONG** — a bounded page
walk (12,000 of 99,564) found nothing, which is not the same as not being there. **Never conclude absence
from a page walk of a large catalogue; ask the merchant lookup.** The walk missed four real entries.

**The same bounded read also manufactures false ALARMS, and those cost more than a missed listing because
they send everyone chasing a delisting that never happened.** Measured: a presence check that read only the
first 1,000-item page reported our facilitator catalogue as *dropped 14 → 10*; paginating to `offset=1000`
returned all ten, intact and repriced. A catalogue grows past its page size, so **a single-page change
detector will announce "we disappeared" the moment it does.**

⇒ **Any "we dropped / were delisted" alert must first re-locate the entry by its own identifier (`payTo`,
resource URL) across pages before it is allowed to speak.** A detector that cannot paginate is only entitled
to report **UNKNOWN**, never a drop. And when a drop is real, say which page range was scanned — "10 of 10
found at offset 1000" and "0 found in 9,000" are different findings and only one of them is news.

**Read the pagination SHAPE before trusting any count — `next` is often an OFFSET, not a URL.** Measured: a
catalogue answered `pagination: {"next": "1000", "total": 18146}`, and a reader that treated `next` as a URL
requested nothing and reported **0 of our rows present** — a confident, wrong absence taken from one page.
Paginating on `offset=N` returned **17**. **Print the pagination object once and read whether the field is a
URL, a cursor, or an integer before building a second request from its name.** And attach the scanned count to
every total: *"0 found in 1,000 of 18,146"* is a bug report about the reader, not a finding about the catalogue.

**A facilitator's catalogue indexes what settles through THAT facilitator.** The x402 FAQ states it
outright — *"Catalog indexing is a facilitator implementation detail… contact the facilitator or catalog
operator you're using first"* — so for any settlement-gated catalogue, the lever is **the facilitator you
point your buyer at**. Correct manifest, correct positioning, resubmission: none of them substitute.

**And a catalogue can hold a SUBSET of you.** Four catalogued entries against fourteen live services is
not visibility; it is a directory describing a quarter of the product. **Compare the catalogued count
against the served count for every catalogue, not just listed/not-listed.**

**So "not listed" is a claim about a facilitator, not about a product. Always name the catalogue AND the
facilitator that feeds it before you report either way** — and check the catalogue of the facilitator you
actually settle through before concluding you are invisible anywhere.

### A facilitator's own catalogue can be SELF-SERVE — settlement routing and publication are two acts

**Do not generalise "presence follows the facilitator" into "arming the facilitator flag publishes us".**
Read the vendor's docs as two separate flows before choosing a lever: **routing settlement** through their
facilitator (a client/SDK config change) and **publishing a listing** in their catalogue (a provider
registration — usually a discovery scan of your origin plus an ownership claim on your domain).

Measured: a facilitator whose `/supported` advertises **44 kinds across a dozen chains** — so the rail
genuinely works — also runs a separately-branded catalogue of **4,710 services from 27 named providers**,
submitted through its own provider tools. Our origin was in **none** of them, and nothing in our gateway had
ever touched that flow. **No amount of settlement would have created the entry.**

- **Search the catalogue for your own brand before assuming either state.** A provider list is usually
  browsable without auth, so "not among the 27" is a checkable fact rather than a mood.
- **A self-serve catalogue needs domain OWNERSHIP** — a DNS record or a file at a well-known path you
  control. Plan it as a real task, not a form fill.
- **Never flip a settlement flag to "enable indexing".** It reroutes every payment on that chain and, if
  publication is a separate flow, buys a listing of exactly nothing.
- **Attest the active rail at BOOT, and refuse to start when the flag names code that is absent.** An env var
  that can be set is not a capability: print one startup line naming the facilitator, whether the credential
  is present, and whether the alternate verifier exists (`code=present|absent`), and exit non-zero if
  `USE_X` is set while the verifier is missing. **Silent fallback to the default rail is how a lane reports
  success against a rail it never used** — the code was committed, the flag was inert, and every layer
  believed the switch had been thrown.
- **Ask the coupling question of the vendor's docs explicitly** — *does a listing require settlement through
  your facilitator?* If the publish guide never says so, that is **UNKNOWN**, not permission to assume it is
  free. Say which reading you are acting on.

### A catalogue's own CRAWLER in your ledger proves AWARENESS, not a listing — and it localises the gate

**Indexers announce themselves in the User-Agent, so your traffic ledger already knows which catalogues are
aware of you.** Grep it before theorising about visibility:

```bash
grep -hoi '<indexer-name>[^"]\{0,60\}' <traffic ledger>* | sort | uniq -c | sort -rn | head
```

Measured on ourselves: a major Bazaar's discovery bot had made **529 hits, 1,092 of them on a single paid
route, most recent the same day** — while that same catalogue's owner lookup returned nothing. The crawler
was reading our prices; the catalogue had no row.

⇒ **Read "their bot visits us" and "we have an entry" as two separate facts with two different levers.**
When the crawler is present and the entry is absent, **the gate is downstream of the crawl** — the settle
path, the facilitator, or the payload that files the row — and no amount of resubmission or repositioning
touches it. When no crawler has ever knocked, the gate is upstream: you are not in whatever list it walks.

- **Report the per-indexer counts.** One grep turns *"we seem invisible"* into *"index A is reading us, index B
  has never knocked"* — which is a work item instead of a mood.
- **Do not let the crawl inflate demand.** Those hits are reads of a price, not interest in a purchase; they
  belong in the crawler bucket of the route-class partition, never in the conversion count.

### Your own settlement ledger's `source` answers "how did I learn", not "who facilitated it"

**A row written by your own on-chain log scan records that a transfer arrived — and says nothing about which
facilitator carried it.** Measured: every settlement row carried `source: eth_getLogs base`, which reads as a
provenance field and is a *collection-method* field. Concluding *"zero settlements through facilitator X"* from
it is unfounded: the transfer may well have gone through X.

- **Before drawing any facilitator conclusion from a ledger, read what its `source` actually varies on.** If
  the only value is your own scanner, the facilitator is **not recorded** — report the count as UNKNOWN and
  name the missing field.
- **Record the facilitator when the row is written** if you intend to answer that question ever. One field at
  write time beats a forensic reconstruction you cannot do later.
- **This is the local-variable-as-wire-field defect applied to your own records:** the name in your database is
  not the name on the wire, and a plausible-looking column is the easiest kind of unmeasured claim to inherit.

### A settled call files you AND republishes your worst surface

**Indexing crawls what you ADVERTISE, not only what you charge.** The settle that files you also causes the
catalogue to read your manifests and your prose files — so **whatever every advertised surface said at the
moment of settlement becomes the copy published under your name.** Measured: a first-ever settled payment
produced a listing within seconds carrying **fifteen services when only nine could be served**, because one
human-readable surface had never been filtered while four others already agreed. The gap was not in the
catalogue; it was in a file we had forgotten was public.

- **Filter EVERY advertised surface before the first real payment, not after.** One unfiltered surface is
  enough for an aggregator to publish a product you cannot deliver — and the payment is the trigger.
- **Enumerate what a crawler can actually reach:** discovery manifest, bazaar document, registry metadata,
  `llms.txt`, `openapi.json`, MCP `tools/list`. **The prose files are the ones forgotten, and they are
  crawled hardest.** Fix them with the SAME servability predicate that decides your refusals — one
  predicate, every surface, or the surfaces will disagree again the next time inventory changes.
- **An advertised count that exceeds your servable count is a defect with a deadline**, and the clock is the
  crawler's, not yours. Nothing about it is cosmetic: a directory now describes a bigger product than you
  sell, in your voice.
- **Re-check the catalogue AFTER the surfaces are fixed** — the published copy only corrects itself on a
  re-crawl, so "we fixed the file" and "the listing is right" are separate claims with separate proofs.

**⚠️ And before promising a facilitator switch, probe whether that facilitator needs CREDENTIALS.**
Measured: one facilitator's entire surface — `verify`, `settle` **and even `/supported`** — returns
`401 Unauthorized` without a key, while a different facilitator serves `/supported` openly. **So "settle
through the right facilitator" can be gated on an API key the requester must go and obtain, and the entire
indexing lever then waits on an account signup that may itself involve identity review.** Probe the target
facilitator unauthenticated FIRST and report the gate before it becomes the plan — **a distribution plan
that silently depends on a signup is not yet a plan, and finding that out after the promise is a broken
one.** Its free browsing/validation endpoints being open says nothing about its settle path.

**And once the credential exists, the switch is ONE SCRIPT — and it is verifiable in the same run.**
Settling through the target facilitator took a catalogue from **4 services to all 14 in a single pass** (the
merchant lookup went **4 → 15**). The proof arrives as a response header: a Bazaar-supporting facilitator
echoes **`EXTENSION-RESPONSES: {"bazaar":{"status":"processing"}}`** — *the discovery metadata was
accepted and is being catalogued asynchronously*. **A facilitator that returns no such header never
ingested the metadata, which is why an identical, correct manifest settled elsewhere produced no listing at
all.** Recipe, credential class, dry-run gate and pacing live in the **`x402-api-compliance`** skill, in its
`cdp-bazaar-indexing` reference.

### A settle files you only if the PAYLOAD names the resource — the last silent gate

**Everything a buyer can see can be correct and the catalogue still learn nothing.** A correct manifest, a
valid `extensions.bazaar`, a top-level `resource.url` on the live 402, six CAIP-2-clean rails and real
settlements through the right facilitator are **all necessary and jointly insufficient**: the catalogue reads
`resource` **inside `paymentPayload`**, and a settle envelope built as
`{x402Version, paymentPayload, paymentRequirements}` omits it. The money moves — settlement never needed the
field — and the listing never appears.

⇒ **When a settle succeeds and no entry appears, grep the settle path for the field before theorising about
the catalogue:**

```bash
awk '/def verify_proof_via_cdp/,/^def /' server.py | grep -n 'resource'   # zero hits = this defect
```

Set it from the request being served (`_pp.setdefault("resource", str(request.url))`) on **every**
facilitator builder, not just the one that complained — the same envelope is spoken by every Bazaar
facilitator, and a field on one path but not another is the rails-not-all-CAIP-2-clean defect one layer
deeper. **Never synthesise the URL**: a settlement attributed to a route that was not called is worse than
no listing.

- **Our payload being wrong is the first hypothesis, not the last.** Before any vendor ticket, prove three
  things in order: the declaration validates against the SDK's own type, the settle went through the
  catalogue's own facilitator, and the payload carried `resource`. Fail any one and it is our bug — and a
  ticket filed for it gets dismissed, correctly, spending credibility in the one repo that owns the index.
  The validator snippet and the exact SDK-type gotcha live in `x402-api-compliance` → `cdp-bazaar-indexing`.
- **"We already settled, so we should be listed" is a reasonable assumption and a false one.** Settling
  proves the payment path; being catalogued proves the *metadata* path. They are separate claims with
  separate proofs, and an operator who has done one will assume the other.

### Control-test the filter before you read a zero

**A query parameter that is silently ignored returns a plausible page, and a page reads as a
measurement.** Two catalogues, opposite behaviour, one session:

- **CDP's `resources?payTo=` is INERT** — filtering by our payTo returned 100 unrelated resources carrying
  71 distinct payTos, i.e. the default page. **The control that proved it: filter by an address you already
  saw in the unfiltered results.** If the set does not narrow to that address, the filter does not exist.
- **PayAI's `discovery/resources?payTo=` WORKS** — returned exactly our 19 entries.

⇒ **Filter by a value you KNOW is present before concluding anything from a zero.** An unfiltered page
and a genuine "no results" are indistinguishable while the filter is dead.

**And when the LIST filter is dead, look for a MERCHANT endpoint before declaring absence.** CDP exposes
`/discovery/merchant?payTo=<payTo>` — a purpose-built payee lookup that works where the list filter does
not. **The generalisation: a catalogue's list endpoint is for browsing, and per-owner verification usually
has its own route.** Hunt for it (read the vendor's discovery docs / SDK surface) rather than concluding
the catalogue cannot answer the question.

### A preflight validator beats every guess about why you are not listed

**Vendors increasingly ship a FREE, unauthenticated validate endpoint that scores your live artifact and
names the failing check.** CDP's is `POST /platform/v2/x402/validate` with
`{"resource": "<url>", "method": "GET"}` — no key, no auth.

**Run the validator BEFORE any of the reasoning in this skill.** It converted a session of inference
(which catalogue, which facilitator, which metadata) into one field name in a single call. Every layer in
the table above has a gate — **the vendor's validator tells you which gate you are standing at**, which is
strictly better than testing layer by layer.

**And read a `parse`-class failure as a WHOLE-document failure, not a per-field one.** One invalid
`accepts[]` entry can fail the entire payload, so you can be rejected everywhere while every field you can
see is correct. **Fix the malformed value; do not delete the rail.**

**Probe with the method the endpoint actually serves.** The validator cross-checks the verb you probed
against the verb the artifact declares (`…bazaar.info.input.method.matches_request`), so a `GET` probe
against a `POST` route returns a FAILURE that is entirely yours, not the service's — and it names the fix
in words (*"declares POST but was probed with GET — re-run validation with method=POST"*). **Expect a
false failure on every non-GET route on the first sweep.** Re-probe with the right verb before reporting a
count, and read an instrument that corrects its operator as working — not as broken.

**And a JS directory has its own validator behind its own form — call it directly.** Read the app's real
tRPC/JSON calls from the page (`performance.getEntriesByType('resource')`) instead of guessing paths, then
post your routes with the shape its schema demands and read the per-resource `warnings[]`.
Mechanics, payload shapes and the market-sizing trick (`buyers vs sellers` on the homepage):
**`references/directory-preflight-apis.md`**.

### Confirm the sort order before treating absence as evidence

**An absence only means something once you know how the catalogue is ordered.** Fetch page 1 and a deep
page, compare their timestamp ranges. Measured: CDP page 1 spanned `10-04 → 10-30` while offset 11,900
spanned `10-18 → 10-19`, so it is roughly recency-descending — which is what makes "we settled today and
are not in the first 12,000" a finding rather than a coin flip.

**Report the ordering, pages scanned, and the total together.** "12,000 of 99,564" is a bounded
measurement; "we are not listed" is not.

### A published UPTIME is a census of your listed ROWS — count the dead ones before calling it a fault

**A directory's uptime score is computed over the resources IT lists, so a template path you once submitted
drags the number forever.** Measured: a third-party score of **0.53** — and the cause was not the gateway. One
catalogue listed **11 resources for our payTo and 5 were dead placeholder shapes** (`/v1/defi/lp/:address`,
`/v1/security/score/:solana_address`, … — every one probed **404**); the other catalogue listed **11 and zero
were dead**. **5 of 11 dead = 0.545, which is the score, to two decimals.**

- **Read each catalogue separately and probe every listed path.** "Both listings are dirty" was the assumption;
  one was spotless. A cleanup plan built on the shared assumption spends a week on the clean one.
- **A dead `:placeholder` row is a submission artefact, not a deploy gap** — a template path advertised as a
  real resource. Fix the ROW; do not restart or rebuild the service to chase a number.
- **Re-type the path from the LISTING, never from memory, before you call a row broken.** Measured: a row was
  reported dead because the probe asked for a path one segment off what the listing carried; the real path
  returned a live **402**. **A 404 you produced is evidence about your typing, not about the row** — so paste
  the resource URL out of the catalogue response and probe that.
- **Classify the status before the verdict: `402` charging · `410` deliberately retired · `404`/`503` a defect.**
  A `410` whose body says *do not retry* and names the live catalogue is a route answering **correctly** — a
  client can act on it, which is strictly better than a silent removal. Measured on one 17-row listing: 15
  charging, 2 honest `410`s, **nothing to fix and no vendor ticket owed**. Retiring loudly is the goal, so a
  `410` is a success state, not a finding.
- **A catalogue you submit to refreshes on ITS schedule** — one held our rows dated weeks apart, across
  several of our releases — **so its accuracy is not yours to maintain.** That is exactly why the surfaces you
  CAN re-run (a self-serve register, a regenerated manifest) must be re-run after every inventory change, and
  why a stale row elsewhere is housekeeping rather than an alarm.
- **Never quote an uptime without naming the denominator** — `6/11 broken (54%)` is actionable, `0.53` reads as
  a flaky server.

#### A settlement-fed catalogue's rows are IMMUTABLE — a correction is a new publish, not an edit

**Check the channel's mutation semantics before planning a correction, or you will plan an edit that cannot
exist.** A catalogue fed by settlements has no update or delete route at all: probe every verb against the
collection and expect `405` on `POST`/`PUT`/`PATCH`/`DELETE`. Rows are written from the payment payload and are
keyed per resource URL, so **a stale `:placeholder` row cannot be edited, retired or overwritten** — it stays
until the resource stops being advertised, and the only route to a clean row is a NEW settlement against a
callable URL.

- **Establish the mutation model with one probe sweep, and say it in the plan.** "The row is immutable; the fix is
  a re-publish on the correct URL" is a different work item from "update the row", and only the first is
  achievable.
- **A re-publish does not delete the old row.** Expect both to coexist, so judge the fix by *what a buyer now
  sees first*, not by the disappearance of the stale one.
- **Before proposing the re-publish, check what generates a row.** If the declaration already carries a concrete
  `resource.url` plus a resolvable `routeTemplate`, the templates are residue from an earlier shape and a single
  probe settle answers whether the generator is fixed. If it carries only parameter NAMES and no template, the
  catalogue has nothing to substitute and will mint another template — that is a code fix, not a catalogue fix.

#### Distinguish REFUSED from SETTLED before calling a dead row a money defect

**A template row that correctly refuses every caller is a reputation defect, not a revenue one — and the ledger
settles which.** Measured on a route carrying a literal `:address`: **1,732 attempts, 0 settled.** The guard
worked every time; the cost was a published uptime score and a wall where a shop window should be.

- **Count `settled` (not `attempted`, not `402`d) on the affected paths before writing "we are charging for
  something we cannot serve".** Refused-by-design and charged-then-failed are opposite findings with opposite
  urgencies, and only the second is an incident.
- **A correct refusal still costs the listing.** Four figures: attempts on the dead paths, how many settled, what
  the published score reads, and how many were refusals. A high attempt count with zero settlements means the
  catalogue is advertising a wall at scale — a distribution finding that needs no incident response.

### A listing EXPIRES — "listed" is not a durable state

**Before treating a listing as permanent, check whether the catalogue delists on inactivity.** A large
Bazaar removes any resource that goes **30 days without a settlement**, from both the catalog and search
results. So a service that was catalogued and then stopped settling **silently disappears**, and that
looks identical to never having been listed.

**Re-registering is the cheapest way to READ your previous listing state — do it before believing either
"we were never listed" or "our listing is current".** A register action against your own base URL reports
what the catalogue already held and what it is retiring: *"Successfully registered 18 of 18 · 5 resources
deprecated — resources previously registered for this origin that are no longer in your discovery document
have been marked as deprecated."* **That line is a measurement you cannot get any other way:** it names the
resources you were still advertising after you stopped serving them.

- **Treat registration as a PUBLISH STEP that rides every inventory change**, not a one-time onboarding. A
  listing made once and never re-run drifts into selling routes you withdrew — a buyer pays and finds
  nothing, which is the same defect as an unservable manifest, published in your voice by a third party.
- **A "deprecated" result is a finding about the past, not a warning about the submission.** Read it as
  *"these N were live in the catalogue and are gone from our manifest"*, then check whether any of them had
  settlements — a withdrawn route that took money is an incident; one that never did is housekeeping.
- **The checker and the page can disagree.** A `checkRegistered`-style endpoint may keep answering
  `registered: []` while the public server page renders every resource. **Verify presence on the public
  surface a buyer would open** (the rendered listing, the search hit, the origin lookup) and record the
  contradiction rather than acting on the checker alone — a contradiction is a finding, not a tie to break
  silently.

- **Turn `last_settlement_at` (or the record's `lastUpdated`) into an explicit deadline**, not a footnote.
  A listing with a stale settlement date is a listing already on the clock.
- **The indexing lever and the expiry fix are the same action** — settle through the right facilitator and
  you are both filed and kept filed. One action, two problems.
- **Distinguish "delisted" from "stale" and from "never listed."** Each needs a different response:
  delisted → re-establish traffic; stale fields → a resubmission (where one exists); never listed → find the
  gate. **A registry entry that says `live` plus `stale in N fields` may be wrong about the stronger thing:
  the record may not exist at all.** Verify existence by the owner/id lookup, not by the note that says live.

### A submitted listing has a STATE MACHINE — read the state, not the UI label

**"Not public yet" on your own dashboard is a STATUS, not a missing setting.** Before hunting for a
toggle, read the record's review state from the API. Measured: a marketplace labelled a project
*"Not public yet"* while its own record already read `isPublished: true`, `approved: false`,
`reviewStatus: "pending"` — **the publish switch was on and the gate belonged to the operator.**

- **Confirm invisibility the way a stranger sees it:** the unauthenticated detail route returning
  *not found*, plus absence from the public enumeration. Those two are the evidence; the dashboard
  label is the hint.
- **"Approved" is routinely not an owner-settable field.** The common shape is four states —
  `draft` → `pending` (submitted, waiting on review) → `approved` (listed) → `declined` — and only the
  first is yours. **So "make it public" can be a request, not an action, and saying so early beats
  hunting for a switch that does not exist.**
- **⚠️ Never toggle publish off and on to "refresh" a pending review.** Marketplaces document that
  unpublishing returns a record to `draft` *while it is in review* — a refresh that silently moves you
  to the back of the queue is worse than waiting. Read the provider's state-transition notes before any
  state-changing call on a listing that has been queued for weeks.
- **A state you cannot set means the lever is a message to the operator, not a form.** Say that plainly;
  it converts a stalled listing from a puzzle into a follow-up.
- **Do not experiment on a long queue position.** Whether an *edit* (as opposed to an unpublish) disturbs
  review is usually undocumented. An unverified mutation is not worth weeks of position — if it is wanted,
  it gets done knowing it may reset the clock, and the risk is stated first.

#### Check which fields the platform DERIVES from links you already supply

**A listing surface often renders cards from URLs you control, and an unused derivation is free
credibility left empty.** Measured: a marketplace builds a repository-activity card — and marks it
**verified** — whenever the website, a product URL, or a team link points at a repository URL. Every one
of ours pointed at a marketing domain, so the slot stayed blank and the page read as text plus an avatar.

- **Enumerate the derivable slots before submitting, and point at least one at the proof.** Repo activity
  and a linked social/credibility profile are usually derived, not configured.
- **Empty galleries are a self-inflicted weak submission.** Where a page allows N images and none are
  supplied, the reviewer judges prose alone — so the cheapest improvement is filling slots that already exist.

### Split a listing's fields into DECLARABLE and MEASURED before proposing a fix

**A listing carries two kinds of field and only one kind is fixable by submitting.** Measured: a
directory's owner-update API accepts name, description, website, category, contact email and endpoint
add/remove/method changes — and its own documentation states that *"measured fields (verified, uptime,
pricing, status, payTo) are read-only for everyone and cannot be updated through this channel."*

⇒ **Sort the wrong fields into the two buckets BEFORE proposing an update.** A `degraded` status, an
uptime figure, a price, a payTo or a verification flag can only move by changing the underlying reality
and letting the publisher recompute — **no submission will touch them, and filing one for a measured field
burns the cooldown on a no-op.** Declarable fields are the ones worth a request. Read the platform's
OpenAPI/schema for the update endpoint: it enumerates exactly which fields are declarable.

- **A bad measured status is often SELF-HEALING — read its clock before calling it actionable.** Compare
the publisher's recompute timestamp against the fix you just made. A status dated *before* your fix, on a
record with zero consecutive failures and a `payment_ready_until` in the future, is **waiting for its next
cycle, not broken**. **Report the recompute date beside the status** so a future reader can tell the two apart.
- **A figure the publisher cannot represent is not your defect either.** Before "fixing" an undercount,
  read the publisher's **supported set**. Measured: one directory's network list held 10 entries and
excluded a mainnet we serve (it carried only that chain's *testnet*) and a whole chain we serve — so our
`3 of 5 networks` was correct and **unfixable by us**. **Check the supported set before reporting an
undercount as a gap on our side.**

### Which endpoints are missing tells you HOW the directory discovers

**When a directory undercounts your endpoints, read the missing list for a pattern before assuming a stale
submission.** Measured: four of fourteen were absent, and **every endpoint the directory listed was `GET`
while both of ours that were missing were `POST`** — a discoverer that only walks GET routes never sees a
POST-only service, however many times you resubmit.

- **Group the missing endpoints by HTTP method and by path family.** A clean method split is structural
  (the crawler's limit, not yours to fix); a scattered split is staleness (yours).
- **Say which it is when you report it** — *"they walk GET only"* and *"we never added them"* lead to
  different next actions, and only one of them is worth a submission.

### Read the traction a directory already publishes before building your own instrument

**Rule: before instrumenting demand yourself, check whether a directory is already measuring it** — the
published floor may be richer and cheaper than a hand-built ledger. Full depth in
**`references/traction-measurement.md`** (~7k chars, read on demand): the stated-floor preference, the
directory-figure-vs-own-ledger reconciliation, per-route payer counts, the search-route owner lookup, and
`last_settlement_at` as the dating check. The same file adds the two rules measured next to it:
**a marketplace's counters may measure the WRONG SIDE of the trade** (prove a counter counts our SELLING
before quoting it; a counter at 0 for every listing incl. probes is unimplemented), and **a periodic
traction report OPENS with the verdict, not the counts** (answer listed / earning / jobs in line one;
numbers support, they never replace the verdict).

### One indexing can reach several channels — choose the facilitator for its DISTRIBUTION

**Before choosing which facilitator to settle through, ask which downstream channels that indexing feeds.**
Measured: one facilitator's own documentation states that being discovered makes the endpoint reachable
*"through CDP APIs, the Bazaar MCP server, and Amazon Bedrock AgentCore, and to people browsing
agentic.market"* — **four surfaces from one registration, free on the entry tier.**

- **The facilitator choice is a distribution decision, not a plumbing detail.** Two facilitators can both
  settle flawlessly and differ by an order of magnitude in who sees you. **Read what the index feeds before
  you pick, and say which channels a given catalogue reaches when you report on it.**
- **MCP is a separate listing type where the catalogue supports it.** Where tools are first-class resources
  (`info.input.type: "mcp"` with a `toolName` + input schema), **every tool on an MCP server is separately
  discoverable** — a slot that can be near-empty. Sample the catalogue to see how many entries are MCP
  before assuming the format is unused, and **report the sample size honestly** ("none in my 2,500", never
  "none exist").

### Before changing a protocol identifier, ask the counterparty's supported-list

**An in-repo comment that says "this exact string is mandatory" is a CLAIM, not a spec — check the
counterparty.** Measured: a code comment insisted a rail's full network string was required *"so proofs
verify"*; the facilitator's own `/supported` endpoint advertised **both** that form and the spec-correct one.
Reading `/supported` turned a risky edit into a safe one.

- **When a spec and a comment disagree: the spec governs the FORMAT, the counterparty governs ACCEPTANCE.**
  Verify both before editing, and never assume an old comment is right because it is old.
- **Check how the value is USED before you change it.** A prefix test (`network.startswith("algorand:")`)
  survives a reference change; an equality test elsewhere does not. Confirm which, then edit every copy
  (live code + tests asserting the old value) — and leave historical backups/snapshots alone, they are
  records, not code.
- **Identifier correctness has its own reference: `references/network-identifiers.md`** — the CAIP-2 format,
  the truncation recipe that a naive value gets wrong, and the trap where one bad identifier fails the whole
  document.

### Quote the WIRE, never your own variable names

**When you document a protocol field, read it off a live payload — not off your own code.** Measured: a
brief told agents to *"read `amountUsdc` from the challenge"*. **That field does not exist** (grep the live
`402` body: zero hits) — `amountUsdc` was a **local variable inside our own settle script**, which reads
the correct field and then renames it for readability. A name from our code had leaked into a description
of the wire format, and an agent following it would grep, find nothing, and conclude the challenge was
malformed.

- **A variable's tag is not a document's key.** Dump the payload, paste the real key path (`accepts[0].amount`,
  a STRING of raw base units), and state the conversion (`÷ 1e6`) beside it.
- **This is the same class as probing a guessed path:** an invented identifier produces a confident, wrong
  instruction. Field names are checkable in one grep — so check them before they reach a reader.
- **Correct it in BOTH directions:** fix the living doc in place, and append a correction to any
  append-only record that carried it. A record is edited by addition; a quick-start is edited by repair.

### A 200 on a JS app shell is not a listing

**Control-test any page URL with a deliberately-invalid slug before reading a 200 as presence.** Measured:
`/agent/<our-slug>` returned HTTP 200, which reads as *"our listing page is live"* — and a garbage slug
returned **the same bytes, byte-identical**. It is the SPA catch-all; the 200 carries no information.

- **Use the API for presence, and read the control before the result.** One 200 can be a cache or a
  catch-all; only **distinct content at distinct paths** proves a thing is real.
- **Find the real route by probing, not guessing.** A guessed `/api/v1/search` returned 404 while
  `/api/v1/services?q=` worked — **the query parameter lived on the collection route.** Two probes beat one
  inferred schema.

### Traffic on a path you do NOT advertise is a census, not demand

**Before building a service to satisfy a caller, name the caller.** Measured: three routes deleted months earlier were
still receiving **~400 requests/day, steady, every day** — 4,065 since the recording began. Read as a total that is
demand for a missing product. Read by UA it is nothing of the kind: every request came from a catalogue monitor or an
uptime prober, and the status pattern was `404` then `503` — **monitors grading the seller as broken, not buyers**.

- **Bucket by UA before you scope any build.** A steady, flat, day-after-day rate with no variance is the signature of a
  crawler: real demand has a shape (bursts, retries, a funded wallet, a settle).
- **`404`/`503` on a path you never advertise is a stale-catalogue artefact**, so the lever is the catalogue or the
  route's own answer — not a new service. **Never stand up a product to satisfy a crawler:** it converts a monthly pile
  of 404s into a monthly pile of 402s nobody pays, and adds a maintenance surface with no buyer.
- **Retire loudly instead of deleting quietly.** A withdrawn route should answer **`410 Gone`** with a pointer to the live manifest: a monitor can act on "gone on purpose" and stop probing, while a 404/503 keeps it re-probing and keeps the seller reading as broken.
  Keep retired names in an explicit set so genuinely unknown paths still `404`. **And put EVERY internal name the path resolves to in that set, not the public segment** — measured: `/v1/deals/deals` stayed `404` after the retire-set was updated, because the segment maps to a service key (`deal_tracker_native`) that was never added. The public name and the key it resolves to are different strings, and only the key decides.
  **Verify the retired path's LIVE status code before reporting the retirement** — `404` after an edit means the wrong alias was retired, not that the deploy failed, and a `410` you did not probe is the same unfounded claim as a health check you did not run.
- **The honest close for an unbuilt service is "retired", with the evidence attached** — absent from the manifest, the
  OpenAPI and the catalogue rows. Rebuilding becomes a decision to make when someone wants it, not a queue row that
  makes the team feel behind.

### Asking a specific counterparty directly — repo issue over DM over form

Recipe, channel-choice table and the "sent is not a conversation" accounting: **`references/direct-outreach.md`**.
When the ask is to a named company or client rather than to a catalogue, read that before writing anything.

## The page that teaches the loop — docs are a discovery surface

**A catalogue entry earns the click; a docs page earns the payment.** Peers that get called publish the same
shape: **the 402 reframed as a quote** (*"that is the quote, not an error"*), **four machine surfaces**
(`skill.md` · `llms.txt` · `openapi.json` · a genuinely free sample route), **runnable copy-paste commands
with a real URL**, and — the highest-trust block of all — **their own per-route failure modes**, which nobody
else volunteers.

- **A page that shows WHAT you sell and no code block is a shop window with no door.** Measured on our own
  services page: nineteen markup blocks, zero `curl`, zero mention of the payment header — a stranger could
  discover and challenge, and then had nothing to send.
- **A missing `skill.md` is a missing surface.** It is the file an agent loads before deciding to pay; generate
  it from the live manifest so a rename cannot leave it behind.
- **Advertise a free route as a SAMPLE, not a text file.** Pointing a listing's free-sample field at
  `llms.txt` satisfies the form and teaches nothing.
- **The page and `skill.md` are OUTPUTS of one generator that reads the live manifest**, so a rename or a
  price change reaches them or the build refuses. Generate, then re-read the output and fail if any live
  service name is missing from it.
- **The docs host and the API host are different processes** — probe which host serves HTML for ordinary
  paths before writing a route, put the page where HTML is served, and make the API host `308` to it.
  A service root advertising `"docs": "/docs"` on a host with no docs route is a promise with nothing
  behind it; make such fields absolute.
- **Add the page to the surface agreement check** (servable names present, retired names absent, the
  load-bearing sentence still there) and prove it by doctoring a copy. A generated surface is still a
  surface, and generation stops drift at the source, not in the artefact.

Playbook, the competitor evidence, the build/ship recipe and the stranger-walk verification:
**`references/buyer-facing-docs.md`**.

## MCP registries — a public repo plus ONE metadata file, and no new repo unless nothing else fits

**Registries index an ARTIFACT, so the first question is "which of our artifacts is already public?" — not
"should we publish a new repo?"** Measured: the registry that matters carried **49,233 remote MCP servers**, so a
hosted `/mcp` endpoint is listable as-is, and one of our repos was **already indexed** with a `glama.json` while
the product we actually sell was not. **The listing existed and named the wrong product** — presence and correct
presence are different findings, so read which artifact the entry points at before reporting "we are listed".

- **The mechanism is: a public repo + a metadata file at its root + a server that really speaks the protocol.**
  Where that repo already exists, adding the metadata file is one commit; publishing a new repo to be listed is
  a maintenance surface you did not need.
- **A path named `/mcp` that returns a static description is worse than no path at all** — every client that
  adds you speaks JSON-RPC and every call fails. Either serve the real protocol there or redirect the host to
  the service that does. **Probe it with `POST` + a JSON-RPC `initialize`** before listing it anywhere; `GET`
  answering `405` is the protocol working, not the surface missing.
- **Check the channel is ALIVE before building for it.** One large MCP registry has been absorbed into another
  product and its URLs are being retired — a submission there is wasted work dressed as distribution. Read the
  deprecation notice on the submission page itself, not the vendor's marketing page.
- **List the product you sell.** A registry entry for a free side-project, while the paid catalogue is absent,
  spends your best-ranked presence on the thing you have decided not to monetise.

Per-registry mechanics (item-URL probing, metadata-file shape, remote vs local, deprecations):
**`references/mcp-registries.md`**.

### The TOOL LIST is the most expensive surface you own — budget it like one

**Every schema in `tools/list` is context the agent pays BEFORE it knows whether it cares about you.**
Discovery cost is not a hosting bill; it is paid by the caller, all the time, whether or not they buy.
Measured on a ten-service catalogue: **~713 bytes per route**, so 10 routes ≈ 1.9k tokens, 50 routes
≈ 9k, and **250 routes ≈ 44.7k tokens — a list no context window can hold.** A large vendor shipping
2,500+ endpoints through two tools (a search tool plus a code-execution tool) lands at a fixed ~1k,
i.e. **~250× cheaper per endpoint**. Discovery is linear in your catalogue size unless you make it fixed.

- **Measure the SERIALISED ARRAY, never the sum of the parts.** Lengths add up short: two schemas of 200
  and 220 characters occupy **423** in an array (200 + 220 + two brackets + one comma). A budget computed
  from summed lengths undercounts and overpacks — assert the overhead explicitly.
- **A budget is a creep-catcher, not a vanity target.** Set it just above the honest current figure
  (measured, not estimated) so an added service trips it, and print the number, the limit and the largest
  single schema every run. A budget that fails on today's honest size gets disabled within a week.
- **The fix that costs nothing: one-line descriptions in `tools/list`, full pitch in a FREE discovery
  tool.** The tool list is for *deciding whether to load you*; the free catalogue call (a
  `list_services`-style tool) is where an agent goes to learn. Measured trim on that basis: **2,297 →
  1,782 tokens**, same information, loaded when wanted instead of always.
- **Prose in a tool description is the wrong instrument, however good the writing.** A 226-character
  description on the largest tool was the single biggest line item — this is the same lesson as a
  company motto in a directory description, one layer down: **the field rewards the shortest text that
  still lets the caller decide.**
- **Re-measure from OUTSIDE the process after trimming.** An in-process measurement can omit blocks the
  live response still sends — measure the served bytes over `POST` + `tools/list` and report that number,
  then set the budget from it.
- **Rendering every schema on every call is the thing that breaks at scale**, and it breaks for the
  buyer, not for you: at ~50 routes the list stops fitting and discovery silently degrades. If the
  catalogue is meant to grow past that, the ranked-and-packed or search-plus-execute shape is a
  design requirement, not an optimisation.

## Filling a listing form that READS YOUR 402 — verify their checks first, paste the route, STOP at the human fields

**Modern x402 directories do not ask you to describe your API; they fetch your paid route and derive the
listing from the challenge.** That changes the order of work: the expensive failures are all before the form.

**1 · Run the platform's own preflight against the live route before opening the browser.** Their checklist
is usually published on the form and is checkable in one probe. The recurring four, all measured:

```
HTTP status         402                      (not 200, not 307 — a redirect means the advertised
                                             resource differs from the route that challenges)
network             the chain they index     (e.g. eip155:8453)
extra.name          the exact asset string   (a stablecoin's name, spelled exactly — "USD Coin")
payTo               the wallet that owns it  (the form reads this; you cannot type it)
price               under their canary cap  (they self-verify with one paid call — often $0.10)
host                durable                (a dedicated domain, not a tunnel URL)
```

**A challenge that is correct for a buyer can still fail their preflight** — a missing `extra.name` refuses
with a message about settlement failing, which reads like a payment bug and is a metadata bug.

**2 · Paste the paid route FIRST and let the form do the rest.** Everything derivable fills itself:
base URL, price, payout wallets per rail. **Verify the wallet it derived against your own `payTo`** before
submitting — that value is the one thing a typo makes unrecoverable.

**3 · Stop at the fields only the owner can supply.** A name and a contact address are the owner's, not the
agent's: fill everything else, then hand over the two fields and the ready-to-submit form. **Never invent a
contact address to complete a submission** — it is the channel the result comes back on.

**4 · Leave the optional settlement-hash field empty when you have no settlement on that route family.**
The form self-verifies with one capped paid call, which costs you nothing and **earns the settlement-verified
badge** — strictly better than spending your own money to pre-fill it. **Never paste a tx hash from a
different route**: it is a false receipt in the one field designed to be checked.

### Driving a JS-rendered form — `fill_input` is a no-op when there is no `<form>`

**Check for a `<form>` element before trying to fill a listing page.** A single-page app renders inputs
without one, and the value setter that a plain `element.value =` assignment uses does not notify the
framework — the field looks filled in the DOM and the app's state stays empty, so the derived fields never
populate and Submit reports the field as blank.

- **Count the forms first**: `document.querySelectorAll('form').length` → `0` means SPA. Enumerate
  `input,textarea,select` with their nearest label to learn the real field set; labels are often rendered as
  sibling nodes, not `<label for>`.
- **Set the value through the framework's own prototype setter, then dispatch the events it listens for**:

```js
const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
setter.call(el, value);
['input','change','blur'].forEach(t => el.dispatchEvent(new Event(t, { bubbles: true })));
```

- **A field you set may take seconds to trigger a network read.** Wait, then re-read the derived fields
  rather than re-typing the input — re-typing usually re-fires the fetch and looks like a stuck form.
- **Read the validation text instead of guessing what Submit wants.** Click Submit and parse the page for
  `Please …` / `must be …` messages: it names exactly the remaining fields, which is how you discover the
  ones only a human can fill.
- **A required checkbox may gate the whole form** ("I confirm these payout wallets"). Check it explicitly;
  an unchecked consent box reads as a missing field, not a missing consent.

## The mistake to never repeat

Solving each surface ad hoc and then forgetting the rule. The expensive part is not the fix — it is
rediscovering the rule every time. **A surface without a recorded gate is a surface we will fail
again.**

## A price on any surface is a CLAIM — check it per route

**The live `402` is the only truth; manifest, spec, prose and catalogue are copies on four refresh schedules.**
Compare `accepts[0].amount` ÷ 1e6 per route, print base units beside the dollars, and classify each divergence by
who can fix it: **ours** → fix the generator, fail loud; **their rounding** → note it; **their stale** → no edit
path exists, request a re-crawl and stop counting that catalogue as current; **dead row** → `410` plus a pointer.
One job after every price or inventory change, silent when clean. Recipe and measured shapes:
**`references/price-truth-across-surfaces.md`**.

## Funnel — measure discovery, not effort

`presence (listed?) → reachability (endpoint answers?) → discovery (do agents find us?) →
conversion (paid calls from non-us) → reputation (feedback)`

Be strict about "non-us": self-traffic inflates every stage above it. A successful submit is not a
successful listing — refresh accepted ≠ re-parsed ≠ fields populated ≠ ranked. Verify each hop
separately.

### Count the PAID tier before blaming the free tier

**"The free tier is eating our sales" is a hypothesis, and one table falsifies it.** Read the key/plan
record and count plans that are **not** free. Measured: 11 issued keys, **all `free`**, **zero paid plans
ever sold**, **8 calls in a month across all eleven** (most at zero). The free tier was cannibalising
nothing — there was nothing to cannibalise.

- **The conversion denominator is non-free plans sold — not signups, not calls, not keys.** If it is zero,
  the finding is **NO DEMAND**, and every free-tier question is unaskable until that changes.
- **No-demand and low-conversion need OPPOSITE work.** Low conversion → pricing, onboarding, paywall. No
  demand → standing in front of buyers who already spend money. Diagnosing the second as the first produces
  a pricing change that moves nothing.
- **Do not close the free tier to "turn the income on" while paid sales are zero.** It is then the only
  usage that exists; removing it leaves zero and destroys the one path that proves the product works.
- **Free-tier call counts are not service calls until you read what they are.** Measured: 22k "free calls"
  were index, manifest, docs and MCP-handshake traffic — a figure that reads as adoption and is
  infrastructure.
- **Price is not the obstacle if nobody reached it.** Sub-cent per-call pricing with zero buyers is not a
  pricing problem; discounting into silence hides the missing demand rather than fixing it.
- **Benchmark against the catalogue's own PRICE DISTRIBUTION, not one headline competitor.** "We are 5x cheaper
  than <famous API>" is an anchor, not a market: that product sells a different thing. Measured over 2,000 live
  listings, the median was **$0.05** with the largest band at $0.01–0.05 while our whole catalogue sat at the
  floor — a service priced like something free is its own kind of invisible, and the correction is **upward on
  the routes that sell judgement**, never downward on the ones that sell data. Pull the catalogue, compute
  median/band counts, and quote the sample size with the number.
- **A catalogue that publishes its own price list also publishes its own CATEGORY mix** — count what the index is
  full of before concluding a gap is a pricing gap. A lane already carrying dozens of listings is saturated, not
  underserved, however empty it feels from inside.

### ⚠️ A revenue figure can be wrong in BOTH directions — check the deflation too

**Self-traffic inflates the stages above conversion. A bad classifier DEFLATES conversion, and that is
the worse failure** — because an inflated number sends you chasing a phantom, while a deflated one
makes you stop looking for customers you already have.

Measured on ourselves: a revenue report said **zero external payments**, with a self-check that agreed
(`balance delta == log sum`) and a bucket labelled *"self/test settlements"*. The chain said **19 real
payments from an address we do not own**, spread over two half-hour bursts. The classifier bucketed them
as self/test **by transaction shape** — a bot buying nineteen small calls in two bursts is
indistinguishable from a test script if you classify by pattern.

- **Classify money by WHO PAID. Never by what the transaction looks like.** Keep an explicit set of every
  wallet you control; anything outside it is external, full stop.
- **A cross-check that compares your own two figures proves arithmetic, not classification.** Both sides
  can be right and both describing only your own wallet.
- **When a report says zero and a human says "somebody paid", go to the chain before defending the
  number.** The dashboard is a claim; the receipt is the record.
- **Report the payer set beside the amount.** *"19 payments from 1 address"* and *"19 payments from 1
  address — ours"* are the same figure and opposite findings.

**Recipe for reading the chain directly (JSON-RPC log scan, per-provider block caps, the funding-transfer
test that proves a payer is a stranger): `references/onchain-payment-verification.md`.**

### Separate OURS / CRAWLERS / HUMANS before saying there is no demand

**"We get traffic but no customers" is not one number, and the traffic ledger will lie by default.**
Measured over 12,108 requests: **78.7% monitors and indexers · 17.1% no-UA · 3.3% a browser · 0.9%
ourselves** — and the paid-call count was zero from all four buckets.

- **Bucket by user-agent against an explicit marker list, and print the buckets, not the total.** A single
  request count reads as demand; the split shows it is a health-check chorus.
- **⚠️ Never classify an ambiguous UA as a bot without a reason it self-states.** `node`, `python-requests`,
  `curl` are exactly what a real buyer's script looks like — **over-classifying erases the only class that
  can become a customer**, so leave them in an `other` bucket and read them rather than sweeping them in.
- **A buyer has a shape of its own:** a wallet funded, then a call, then a settle. Crawlers have none of
  those three. When checking whether demand existed, look for that sequence rather than a UA string.
- **Widen the marker list only for UAs that name their own purpose** (*liveness probe*, *monitor*,
  *collector*, *security scanner*, *directory*). Self-identification is not inference; a hunch is.

#### Read the UA *and* the PATH with it — a UA string alone under-classifies

**Classify on the full UA plus the path it asked for, or the scanner reads as a customer.** Measured in one
7-day window: the cron's own diagnostic hint dumped `ua[:60]`, which truncates the tail that names the tool;
and the rows that looked most human — Safari and Chrome desktop strings — were a vulnerability scanner
probing `/.env`, `/.git/HEAD`, `/wp-includes/wlwmanifest.xml`, `/api/fs/read`. Meanwhile `undici`, `axios`,
`Deno`, `Bun` and `python-httpx` walked **every** route in the catalogue in one pass: a census, not a buyer.

- **A browser UA that requests secret paths is a scanner; a runtime UA that requests the whole catalogue is a
  census.** Neither is demand, and neither is caught by a bot-marker list.
- **A caller that requests the template path itself (`/v1/defi/lp/:address`) never had an address to look up**
  — a directory crawler, not a caller.
- **Dump the UAs before you bucket them, and classify on the full string.** "259 unclassified, not yet
  evidence of demand" is an honest placeholder; the dump is what converts it into a finding either way.

#### Partition by ROUTE CLASS before you read caller SHAPE

**"Single-path caller" is a buyer shape only when the single path is a PAID service route.** Measured in a
20-hour ledger: 199 of 536 callers were single-path, and the highest-volume ones were **all `/mcp` returning
200** — a free handshake/index surface, hit 480 and 127 times by one tool, 168 and 45 by another, plus a
collector, a search bot and a client. A caller with one path and no purchase is exactly what a directory
crawler looks like when the thing it is crawling is the free surface.

- **Split the ledger into public/index routes** (`/`, `/mcp`, `/openapi.json`, `/status`, `/.well-known/*`)
  **and paid service routes, and analyse demand only in the second.** Mixing them lets a crawler of your
  index read as a shopper at your till — and the count is large enough to look like traction.
- **On a paid route, read the UA NAME against the sale.** Measured: every `200` on paid routes came from
  catalogue monitors (`x402-list-monitor` at 550 and 140 calls, a conformance checker at 5 × 12 addresses).
  A UA that names itself a monitor, lister, prober or conformance suite is running a check, not buying —
  **even when it is served.** A 200 there is a *keyed call*, which is a weaker claim than a sale.
- **Arrivals are not demand, and a catalogue layer arriving is a sign you are listed, not bought from.**
  When the visiting set is indexers, probes and comparison bots, the honest finding is *"we are in the index
  and nobody came through the door"* — which is a discovery finding, not a conversion one.
- **A diagnostic hint that says "unclassified caller — read it by name" is an instruction, not a finding.**
  Reading the name is the work; reporting the hint as the result leaves the question exactly where it was.

### A 503 is the opposite of a knock — check capacity before blaming discoverability

**402 proves the price is discoverable. 200 proves it was served. 503 proves it cannot be delivered** — and
a 503 on a route that crawlers are already walking is the worst of the three: the interest existed and the
product failed it. Measured: two services being walked by indexers answered **503** while the inventory read
as live. So before reporting "no customers", read the backend map the gateway publishes about itself
(`/status` → `backends{}`) and name every *sellable* service that is down. "6 of 14 sellable down" is a
distribution answer no crawler count can substitute for.

- **Never sum 402s and 503s into "traffic".** 402 = a knock refused by design; 503 = a buyer we would have
  lost. They are opposite findings about the same route.
- **An advertised-but-unservable service is a lie the crawler will republish** — the same predicate that
  decides refusals must decide the manifest (see "A settled call files you AND republishes your worst
  surface").

### The PAYMENT CHALLENGE is an advertised surface too — list only rails you can settle

**A `402` body is a public claim about how you can be paid, and it is read by every crawler that walks
your catalogue.** Measured: the challenge offered **five networks** (two EIP-155 chains, one L2, Algorand,
Solana) while settlement worked on **two**. A caller holding USDC on any of the other three is shown a
price they cannot pay — and it fails as a *refusal*, not an error, so it looks exactly like a closed door.

- **Enumerate the live challenge against your settle path before adding a rail.** `curl` a paid route and
  read every `accepts[].network`; compare that set with the rails your facilitator actually settles. The
  difference is the number of buyers you are advertising to and cannot serve.
- **The advertised set is the honest one, so shrink it or wire it — never leave it aspirational.** This is
  the same defect class as a manifest naming a service you cannot deliver, one layer down: the challenge
  is the last advertisement a real buyer reads, and it is the one they act on.
- **A missing rail is a conversion finding, not a listing finding.** A desktop-browser UA arriving at a
  Solana-priced route and failing has told you which rail to add; it is not evidence of no demand.
- **Read the field name off the live body before quoting it.** The challenge carries the price in a field
  whose name differs between spec revisions and older prose (`amount` as a **string of raw base units** in
  one, `maxAmountRequired` in another). Cite what the wire returns, and state the divisor beside it.
- **A directory's validator grades the SECONDARY protocol too.** Where a service advertises a multi-protocol
  challenge (an `x402` body **plus** a `WWW-Authenticate: Payment` header), the preflight scores the header's
  own auth-params and reports them as `*_MISSING` warnings even when every x402 field is correct — measured:
  `MPP_CHALLENGE_ID_MISSING` and `MPP_CHALLENGE_EXPIRES_MISSING` on **11 of 18** resources, cleared to zero by
  adding `id="<unique per challenge>"` and `expires="<RFC 3339>"` as header auth-params.
  **The two fields are not cosmetic:** without `id` a client cannot correlate a credential to the challenge
  that asked for it, and without `expires` a challenge never lapses, so a replayed one is indistinguishable
  from fresh. Set the TTL to the same lifetime the primary rails advertise (`maxTimeoutSeconds`) so the
  challenge cannot outlive the rail it accompanies, **mirror both values into readable headers** (a client
  that parses JSON does not necessarily parse auth-params), and re-run the validator to confirm the warnings
  are gone rather than assuming the header now parses.

### Serving a protocol is not DECLARING it — a catalogue reads your OpenAPI, not your headers

**The inverse of "never declare what you do not serve", and it fails just as silently.** A gateway can emit a
perfect secondary-protocol challenge on the wire for days and still be rejected by a directory that reads the
OpenAPI document as the canonical contract. Measured: `WWW-Authenticate: Payment realm=… method=evm intent=charge
id=… expires=… request=…` on every paid route, while `x-payment-info.protocols` carried only `[{"x402": {}}]` —
and a catalogue's discovery scanned all 18 routes correctly and refused with one line: **"None of the discovered
endpoints support MPP."** The header was real; the declaration was absent; to a machine that reads specs, the
capability did not exist.

- **Declare EVERY protocol the wire actually satisfies**, in the field the catalogue parses — for OpenAPI,
  `x-payment-info.protocols: [{"x402": {}}, {"mpp": {"method": "evm", "intent": "charge", "currency": "USDC"}}]`.
- **Check the declaration and the header in the same pass.** One curl of a paid route for the status and
  headers, one read of the served spec for the protocols array. A capability is only published when both agree.
- **Declaring a challenge format does not claim a facilitator.** `mpp` describes how the 402 speaks, not who
  settles it — so declaring it is not the same decision as arming a vendor's settle rail, and the two must not
  be conflated in the reply to the user.
- **A refusal that names the missing DECLARATION is a gift, not a wall**: it converts "we are invisible" into a
  one-field edit. Read the rejection text for the field it names before touching anything else.
- **Declare the INPUTS too, not only the protocols.** A paid route with zero declared parameters earns
  `L3_INPUT_SCHEMA_MISSING` — *listed but not constructible* — and a generator that reads only `{braces}` declares
  **nothing** for a route whose variable is the final path segment with no placeholder. Add an explicit parameter
  table (name · `in: path` · `required` · `enum` of legal values) **keyed by the MANIFEST key**, not the short URL
  segment: the spec builder iterates manifest keys while the lookup helper resolves aliases, so a fix keyed by the
  segment proves itself in a unit call and never reaches the publisher. **Verify on the served `/openapi.json`
  after the restart** — a "verified" fix that missed the live document is worse than none, because the restart
  already happened.
- **Serve `/favicon.ico` at the API origin.** `FAVICON_MISSING` is the one warning that leaves a blank tile beside
  your entry; check the site host too, because API and website are different processes and usually **both** 404.
- **Run a catalogue's own CLI validator before believing any refusal** — `npx -y <vendor>/discovery discover
  "<origin>"` then `… check "<paid-url>"` register nothing and print the exact per-route gate. And read the
  vendor's registration rules: where they require the owner's explicit approval of that exact origin, the move is
  to show routes, prices and audit summary and ask — not to register for him.

### A sign-in wall may have no key to create — name the CREDENTIAL before instructing the user

**"Create a key" is an assumption, and some surfaces have no key at all.** Measured: a catalogue's only control
was `SIGN IN WITH DEXTER` → `dexter.cash/connect` → *"Start the connection inside the app so Dexter can return
your wallet there"* → `dexter.cash/wallet` → *"Open Dexter with your passkey, or create your Wallet"*, while the
credential is a **passkey** (platform authenticator) and the current-generation account is **private beta**.
The user spent real time looking for a key-creation step that does not exist.

- **Walk the flow yourself before writing instructions**, through to the provider's own docs. Name the credential
  type in the reply — passkey, OAuth, personal access token, API key, an app-store install — because that single
  word is the difference between five minutes and an evening.
- **Read the provider's docs page for a beta gate.** *"We're preparing the new … account for private beta"* on a
  page last-updated days ago means the current generation is gated and the flow you are describing may be the
  legacy one. Say which generation you are in.
- **A passkey cannot be created from a headless server.** Say that plainly rather than attempting it; and never
  create or sign into an account in the user's name — the identity step is his.
- **Before spending his attention, price the wall.** What sits behind it — how many providers, what traffic it
  carries, whether its facilitator has ever settled anything — belongs in the same message as the ask. A gated
  catalogue of 4,768 services is worth one form; a gated rail that settles `$0.00` is not worth an evening.
- **Offer the ungated alternative in the same breath.** Where a comparable catalogue registers by pasting a URL
  with no account, that is the surface to try first, and it costs one probe rather than a signup.

### A served manifest can be loaded ONCE at import — a file edit is not a deploy

**Before telling a user to "update the file", establish whether the process reads it per request or at
startup.** Measured: a gateway did `MANIFEST = json.load(open(path))` at module import, so a corrected file
on disk changed nothing until the process restarted — and `curl` kept returning the old bytes, which reads
as a failed edit rather than an un-applied one.

- **Grep the loader before promising a fix took effect**: `grep -n 'json.load(open' <service>.py` — module
  scope means restart, a function scope means per-request.
- **Prefer the deploy path that already exists over a hand-typed restart.** If a repo ships an apply script,
  read its paths first: a script written before a container/host migration can point at directories that no
  longer exist, and it will fail on its own safety check while looking like a permissions problem.
- **Verify from outside after the restart, not from the CLI that reported success.** The reading that
  matters is the one a stranger's `curl` gets.

### A 200 on a paid route is a claim about an INSTANT — re-probe before calling it a leak

**A ledger records history; a leak is a present-tense fact.** Measured: six `200`s on paid routes from
non-monitor UAs clustered in two deploy windows, which reads as "paid routes serve without payment" — and a
live unpaid probe of the same routes at reporting time returned **402**. The gate was closed; those six were
restart-window artifacts (a pre-challenge path still mounted, a warm cache).

- **Re-run the unpaid probe on the same route before reporting a leak**, and give both readings with their
  timestamps: *"six 200s at 13:36 and 22:42; unpaid GET now returns 402 — closed, unexplained history."*
- **Do not delete the anomaly either.** A historical 200 nobody can explain is either a bug that was fixed or
  a live one you failed to reproduce. Say which one you think it is, and that you did not settle it.

### Confirm the free surface is actually free before "closing the tap"

**A 200 on a service root is usually a COLLECTION ROOT, not a paid resource given away.** Measured: a
root served `200` with `{"collection_root": true, "payable": false}` — a signpost telling callers where
the billable path is — while `/<address>` on the same prefix returned a correct `402`. Closing the root
would have broken discovery and earned nothing.

⇒ **Read the body before recommending a policy change.** Probe the bare route AND a fully-parameterised
route; if the bare route answers with a `payable: false` marker and the parameterised one challenges, the
tiering is correct. **Check every paid route challenges before claiming a leak exists** — a claim of "free
money leaking" that turns out to be a signpost costs credibility you will need for the real finding.

#### …and then measure whether anyone CROSSES the signpost — it is the cheapest conversion instrument you own

**A correct collection root that nobody walks through is a conversion defect, not a clean bill of health.**
Measured over three days: **420 hits on one collection root, zero paid calls traced back to any of them.**
The root was honest, the gate was closed, and the traffic was real — the signpost simply told an agent to
*"call `resource_template` with its parameters"* in prose, which is an instruction a JSON-reading client has
to translate. **An agent wants a URL it can call and pay, not a description of one.**

- **Put the concrete payable example in the root response** — method, full path, price, asset, rail:
  *"GET /v1/price/ETH/ → 402, $0.003, USDC on Base"*. One field, and it is the difference between a browser
  and a buyer.
- **Then count the crossing:** root `200`s from a caller followed by a paid `402` from the SAME caller inside
  ~60 s. That ratio is the conversion rate no catalogue metric can give you, because it is measured on your
  own ledger between arrival and the paywall. **Report the numerator and the denominator.**
- **Do not "close" the root to force the crossing.** The root is discovery infrastructure; removing it trades
  a measurable near-miss for an unmeasurable absence.

**And partition the ledger by NAMESPACE before reading any of these counts.** Measured on one window: of
~6,000 unauthenticated `200`s, **~3,900 were free surfaces** (`/mcp`, `/openapi.json`, `/llms.txt`, `/robots.txt`,
the site root) and ~2,080 were inside the paid namespace — of which almost all were collection roots, and only
a handful carried an actual payment header. **Summing them produces a number that reads as adoption and is
infrastructure**, and it is the same route-class partition rule below, applied to the 200 side rather than the
402 side.

### Two routes can share a NAME — a 402 on the name is not a 402 on the service

**Before believing any claim that a dead service is still charging, resolve the path to its BACKEND.**
Measured: a senior seat reported a real, payable `402` from a service the manifest had already declared
unservable — a customer paying for a `ConnectionRefusedError`. It was not. The dead route (`/v1/score`)
answered **`503` with no challenge**; the `402` came from `/v1/security/score/<address>`, a **different
service on a live port** that has every right to charge. Two products were both called *score*, and the
one note conflated them.

- **The discriminating control is the path that SHOULD be dead**, not one that should be live. A `404` on
  `/v1/zzz/qqq` only proves the gateway is not 402-ing everything — it says nothing about the dead route.
  Probe the dead route itself: a `503` (or a gated refusal) is the finding; a `402` is the alarm.
- **Read the route table before the challenge.** The path segment maps to a service key, and the service
  key maps to a port; a name that looks familiar can belong to a sibling backend.
- **Two products sharing a display name is a measurement defect before it is a buyer defect.** Report it
  as a naming collision, fix the display strings — your own fleet will keep mis-reading it otherwise, and
  a buyer reading the manifest has less context than your own agents do.

### A clean spec does NOT cure a stale cached copy — answer the template path server-side

**Fixing your OpenAPI removes the template routes from what YOU publish; it does not reach the copies already
in directories.** Measured after a spec cleanup verified at **0 literal-template paths**: over the next ~4,000
requests, **1,250 were 404s**, and **747 of those were crawlers calling the placeholder itself**
(`/v1/wallet/portfolio/:address`, `/v1/security/score/:solana_address`, `/v1/defi/lp/:address`,
`/v1/defender/classify/8453/:address`). The publishing surface was correct; the CACHED copies were not.

- **Do not re-open the spec looking for the bug.** If `openapi.json` has zero `:`/`{` paths and the 404s
  persist at a steady rate, the caller is reading someone else's copy. Re-editing the same file is a no-op
  that will be reported as a fix that "didn't take".
- **The only fix that reaches those callers is an answer at the path they asked for.** Serve a **`402` whose
  body shows the correct example call** (or `410` with a pointer to the live manifest) instead of `404`.
  A 404 is a dead end for an agent mid-task; a 402 teaching the right shape is the same request recovered.
- **Count it as a conversion defect, not hygiene.** These are strangers who already arrived. Report
  "N of M requests were template-path 404s — that is traffic we paid for and dropped", with the paths and
  their counts, never as a total 404 figure.
- **`/robots.txt` 404 is in the same bucket and costs nothing to serve.** A crawler that cannot read it may
  throttle itself against you.

### Probe MCP with POST — a GET returning 405 is not "not served"

**An MCP endpoint is POST-only, so a GET probe answers `405` and reads as a broken or absent surface.**
Measured: `/mcp` was the single most-requested path in the gateway's traffic (~646 hits) and `GET /mcp`
returned **`405`**; `POST /mcp` with a JSON-RPC `initialize` returned **`200`** with `protocolVersion`,
`serverInfo` and a tool list. Reporting the 405 as absence would have retired the highest-intent free surface
the service has.

```bash
curl -s -X POST -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}}' \
  https://<host>/mcp
```

- **Re-probe with the protocol's own verb before any verdict**, and then `tools/list` — a server that
  advertises a `list_services`-style discovery tool is the clearest "buyers can shop here" evidence you have.
- **A high free-surface hit count is listing evidence, not demand.** Keep it out of the conversion count
  (see the route-class partition above) while still counting it as proof the surface works.

### Instrument the NEAR-MISS, or it is gone forever

**On-chain settlements are permanent and unlosable. Traffic that looked and did not buy leaves no trace
unless you write it down** — and it is the only signal that separates "nobody is looking" from "people
look and bounce." Measured: a gateway answered `402` to every caller and forgot them the instant it
replied; there was no access log, no counter, no state file, so "how many are knocking?" was unanswerable
and the demand side of the funnel was simply blank.

**Build the ledger as a middleware keyed on the RESPONSE STATUS, not as per-endpoint counters.** A status
-keyed hook captures every 402/200 regardless of which handler produced it and **cannot drift out of sync
with the route table** — a route added and forgotten is still seen. N hand-placed counters rot the first
time someone adds a route.

Rules that make it safe and useful:

- **Exclude your own monitors on BOTH write and read** (`/health`, `/.well-known/*`, favicons). A monitor
  counted as a `200` inflates "served" — the number the business is judged by — and the defect is invisible
  because the total still looks plausible. Filter at the reader too, defensively.
- **Store a HASH of the caller, never the raw address.** The ledger answers *"how many, from how many
distinct callers, asking for what"* — never *"who"*. Salt with the day so buckets do not become a
permanent cross-day fingerprint.
- **Record the served PATH, not just the status.** That one field gives per-service demand (and per-service
  sales) for free — the thing you would otherwise build a separate instrument for.
- **Make every write best-effort inside a `try/except`.** Telemetry must never be the reason a paid call
  fails; an unwritable path degrades to a no-op.
- **Bound the file** (rotate on size) so an unbounded ledger cannot fill a disk.
- **A MISSING ledger is "not recording", not "no traffic"** — different findings, and the reader must not
  confuse them. In practice it usually means the process has not been restarted since the middleware
  landed (most app servers do not hot-reload), so say that in the output rather than reporting a quiet
  zero. *This is the same rule as everywhere else: an unreadable instrument reports UNKNOWN.*
- **Report knocks against sales, not knocks alone.** `402 count` and `200 count` per path, with distinct
  callers for each, is the funnel stage the ledger exists to fill. Conversion is the derived number — print
  both inputs.

### Did the knock come BACK? A 402 is interest; a retry is intent; a retry on a FREE path is neither

**The most useful thing a status+path+caller ledger can answer is what a caller did NEXT.** Group the
ledger by caller, sort by time, and for every `402` look at that same caller's next request inside a short
window (two minutes is a reasonable line — longer is a new session).

```python
by = collections.defaultdict(list)
for r in rows: by[r['caller']].append(r)
for b, rs in by.items():
    rs.sort(key=lambda x: x['t'])
    for i, r in enumerate(rs[:-1]):
        if r['s'] == 402 and rs[i+1]['t'] - r['t'] < 120:
            print(b, r['path'], '->', rs[i+1]['path'], rs[i+1]['s']); break
```

Measured on ourselves over 7 days: **3,884 callers, 397 of whom retried within 120s of a 402 — and every
single one retried a FREE path** (`/openapi.json`, a different unpaid route). **Zero paid retries, zero
`402 → 200` with a payment header.**

- **Read that as three different findings, and never merge them.** *Retried the same paid route and got
  served* = a conversion. *Retried a different PAID route* = it is shopping and the first price was wrong.
  *Retried a FREE path* = it is looking for something free, which is a discovery problem wearing a
  conversion problem's clothes.
- **A paywall with zero paid retries and a healthy 402 rate is NOT a pricing problem.** The obstacle sits
  upstream of the price — the client has nothing to sign a payment with, or has never been taught that the
  paywall is payable. **Do not discount a price nobody reached for;** fix which clients arrive, and check
  that the advertised challenge names an asset and rail those clients actually hold.
- **This instrument only exists if the ledger hashes the caller.** Status and path alone cannot tell a
  retry from a different stranger, which is the entire question — so the caller hash is not a privacy
  nicety, it is the join key for intent.
- **State the denominator.** "397 of 3,884 callers came back" is a measurement; "people retry a lot" is
  not, and the two lead to opposite decisions.
