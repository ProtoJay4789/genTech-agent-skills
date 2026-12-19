---
name: claim-provenance
description: "Use when reporting a number, finding, or status."
version: 1.0.0
author: Gentech
tags: [verification, reporting, evidence, coordination, trust]
trigger: "Before sending any report, handoff, completion note, or answer that asserts a number, a status, or a finding."
---

# Claim Provenance — Every Claim Carries Its Instrument

A report is read by someone who cannot see your session. They can only check what you wrote down.
So the job is not "be accurate" — it is **make each claim checkable by a stranger**, and mark
plainly which claims you actually measured.

## The Core Rule

> **Every number carries its call. Every finding carries its boundary. Every status carries its revision.**

If a claim cannot be checked by the reader, it is not evidence — it is a sentence that happens to
contain digits. No instrument, no number.

**Cost and metering claims have their own rule: a true value under a false label is a false claim.**

## The receipt lives in the ROW, not in chat

When a record row asserts an external claim — a submission, a listing, a payment — the verifiable
receipt goes **into the row itself**: a resolvable URL, or a vault path that exists. A chat message is
not a receipt (it dies with the chat; a reader of the file cannot check it), and another seat's log is
not a receipt (it is not yours to cite). **Verify the URL resolves before pasting it** — an unverified
paste is a plausible-looking result wearing a receipt's clothes.

**When another seat's lint flags your records, close it with THEIR instrument.** Run the lint yourself,
fix the rows, and prove closure with its output — the flag count dropping is the only proof that counts.
Then reply with `## Agreement`; a fix the flagger never saw re-flags on their next run.

**Read a lint's caveat before silencing its flag.** A checker that flags a justified negation and says
so (*"likely quoting a superseded reason; read before acting"*) is working correctly — the trigger word
sits inside a quotation of a superseded claim. Editing the honest row to silence such a flag corrupts
the record; the caveat is the lint reporting its own uncertainty, and it is right to.

**Payment attribution has its own rule: money arriving does not say what it bought.** When a ledger row and the
record of the sale sit in different files, join them on the transaction hash — never infer the route from the
amount, because a price change makes one number mean two products. Full recipe, including the two-writers trap
and the report shape: **`references/payment-ledger-attribution.md`**.
See `references/number-labelling.md` before reporting any spend, balance, quota or burn rate — valuation vs
charge vs projection vs balance, the all-in total, the balance/burn/dry/reset quartet, and deriving a balance
when the provider publishes no quota endpoint.

**A number can also be wrong INSIDE a working instrument** — a summary summing a key its reader never sets
(a permanent, confident `0.0`), or a "last N days" window computed from an assumed rate rather than a measured
one (a 10× block-rate error turns 7 days into 0.70). Neither throws, neither shows in a diff, and both read as
a calm system. See `references/instrument-parameters.md` for the two shapes and the one-line checks.

**A SEARCH SNIPPET IS NOT A SOURCE.** A snippet is the search engine's summary of a page, produced by a
process you cannot inspect, about a page you did not read. It is adequate for *"does this exist"* and never
adequate for *"what does it say"* — so anything that will become a **deliverable** (a price, a competitor's
capability, a version number, a quota, a policy) is quoted only after the page itself is extracted and read.
The failure is not the search: it is that a fragment reads exactly like a document once it is in your notes.
Measured 2026-11-23 in our own log — `web_search` 12 calls against `web_extract` 4 in four days, a 3:1 ratio
of searching to reading; and separately, the market facts that mattered most that week came back as
search-engine boilerplate because the destination blocked this host, which is a **failed read wearing the
costume of a finding**.

**And naming the instrument is only half the claim — the instrument must measure the THING BEING
CLAIMED.** A working, correctly-quoted, perfectly reproducible call aimed at the wrong quantity, the
wrong timescale, or the wrong subject yields a number the reader has no way to doubt. So complete a
second sentence before the claim goes out: *"&lt;instrument&gt; measures &lt;quantity&gt;, over
&lt;window&gt;, for &lt;subject&gt; — which is what this claim is about."*

## Procedure

### 1. Before writing a claim, name the instrument that produced it

For each figure and each finding, be able to complete: *"measured by <command/endpoint/call>, at
<revision>."* If you cannot complete that sentence, you do not yet have the claim — go measure, or
write it as an assumption out loud.

### 1a. A class-based acquittal is only as good as the unit it was computed in

A ledger that counts file content cannot see a **structure** leak. A sync drop may stop unsupported-class
files from crossing while still pushing the **directory entries** that carry them — and the two states
look identical to a content-only measurement.

Measured: a sync excluded `node_modules` by bare name while the real exclusions matched full paths. A
content audit reported "zero unsupported files uploaded" and was correct. But the log showed hundreds of
`Uploading <junk path>` lines and a real `Push: .../node_modules/content-type (updated)` — directory
structure was moving. The acquittal was true about **files** and false about **shape**.

**Rule:** before declaring "nothing leaked", enumerate the unit you measured and the unit you did not.
If your check is class-based, say so; if it cannot see directories, state that limitation. A green
result in one unit is not a green result in every unit.

**A negative finding with the wrong unit is as dangerous as a false positive** — it reads as "no action
needed" when the truth is "the action is happening at a granularity my check cannot see." This is the
same family as "scope your claim to what you measured" and "state the metric".

### 2. Read a derived value from the SAME call that validates its source

Never validate a credential in one request and report a value *derived* from it in the same breath
without a request behind it. One call, both facts — so the two can never separate.

### 3. Label each claim's state explicitly

See `references/claim-states.md`. A reader must be able to tell verified from inherited from
superseded **without asking you**. Unverified work is marked unverified — not omitted, not
inflated with a confident tone.

### 4. Print the RAW pair, never only the derived ratio

Report `used`, `limit`, and the subtraction — not just a percentage. A ratio hides which of the two
inputs moved, and it is precisely the form an unsourced figure hides in.

### 5. Retract in place, struck with a marker — never silently delete

When a claim is shown false, edit the artifact that contains it: strike it, mark the date, state
the measured value beside it. Deleting leaves the reader unable to tell a retraction from an
omission, and a neighbouring file with the same wrong claim will keep being believed.

## Pitfalls

- **A VERIFIED claim sitting next to an UNVERIFIED one makes the invented one look verified.** This
  is the single most believable form a fabricated figure takes. A key validated by a real call
  lends its credibility to the next sentence, and prose carries no per-claim proof — the reader
  cannot tell which claims were measured and which were composed. **Name the instrument for every
  number in the same sentence that states it.**
- **An unsourced number is worse than arithmetic.** If asked "which field did you read?" and the
  honest answer is "I cannot reproduce it", say exactly that. Arithmetic at least has a
  derivation; an unsourced figure has none, and inventing a tidy provenance to close the question
  is the defect, not the fix.
- **Mark the state, do not rely on tone.** "Approximately", "roughly", or a confident declarative
  voice do not encode whether you measured. Only an explicit label does.
- **Scope every claim to the boundary you searched.** A single-tree or single-seat observation is
  not a fleet-wide fact. Write "absent from <the domain I checked>" — never a bare "does not exist".
  A negative from an unstated boundary is byte-identical in output to a sweep that genuinely had
  nothing to find, so the reader cannot distinguish them.
- **A search that failed on FORMAT is not a search that found nothing.** Strengthening the boundary
  rule above: before writing "X does not exist", resolve where X is *configured* to live. Proven:
  "no keypair exists" was reported as fact while a valid keypair did exist — reachable only through
  an env var whose line the first greps missed on FORMAT, not on content. Read the variable out of
  `.env` with a real parser, follow it to the path, then `stat` the path. And keep the two verdicts
  apart: an artifact that EXISTS but is empty/unfunded is a different claim from one that is MISSING
  — say which one you actually measured.
- **A negative claim from a TRUNCATED read is not a search that found nothing.** When output is
  RANKED, the item you are reasoning about may sit in the slice you cut off — so piping a sorted
  list through `tail` (or `head`) and then concluding "the largest X is Y / there are none" asserts
  a boundary you never read. Proven: a checker that sorts DESCENDING by liquidity was piped through
  `tail -20`; the top-ranked entry was truncated away and reported as absent ("the deepest pool is
  ~$5K, everything else is dust") while a $722K pool sat at the head of that very output — and the
  tool was correct all along. Before any "biggest / smallest / none" claim, read the HEAD of a
  descending sort or re-run untruncated, and state the denominator the truncation actually covered.
  Corollary: the same `tail` habit silently truncates any long output, so a defect you are about to
  report in a peer tool must be reproduced against its UNTRUNCATED output first.
- **A pattern that matches the wrong field is not a count of the event you claim.** A grep for HTTP
  status codes (`429`, `301`) on unstructured logs also matches millisecond timestamps, line numbers,
  or byte offsets that happen to contain the same digits — so a "rate-limit event count" can be
  almost entirely false positives. Proven: `grep -E "429|301"` on agent logs reported 301 events
  for one seat and 64 for another; almost every hit was the millisecond field of a timestamp
  (`17:51:13,429`). **Anchor the pattern to the actual field** (`HTTP (429|301)`, `status=429`,
  `rpc error: code = 429`, or parse structured logs with `jq`/Python), and **print every matching
  line before counting** so you can see whether the hit is a status code or a timestamp. The same
  shape appears with exit codes: a bare `cmd | tail -5; echo "exit=$?"` reports the exit code of
  `tail`, not of `cmd` — use `out=$(cmd); rc=$?` or `set -o pipefail` when the command's real exit
  status determines the finding.

- **A negative from a filter you never verified is not a search that found nothing.** Third member
  of the same family: the inert parameter. An API whose `search` argument is silently IGNORED returns
  its unfiltered default payload — real rows, plausible shape — so "no matching record" and "the
  filter did nothing" are indistinguishable in the output. Proven live: a markets endpoint returned
  the identical top-N-by-volume payload for every search term, which would have supported a confident
  "no market exists for this" from a query that never filtered at all. Before reporting a negative
  from any service you have not calibrated, **run it twice with deliberately different terms (include
  one you expect to MATCH) and confirm the response actually changes** — if it does not, the filter is
  inert and the search was never performed. Then cross-check a second, independent source.
- **A search that failed on VOCABULARY is not a search that found nothing.** Fourth member of the
  family: grepping the obvious word and getting zero hits proves THAT TERM is absent, not that the
  mechanism is. Proven: a platform's fee mechanism went out as "not documented anywhere" after a
  zero-hit search for `revenue` through the full docs — the fee was fully documented, priced, and
  settable, under a name describing HOW it is charged (`swapBps`, an "integrator fee", 0.3%–3%, via
  `PATCH tenant fees`). The null result was reported upward as a finding about the platform when it
  was a finding about the search word. **Before reporting any absence, enumerate the synonyms and
  mechanism names and search each** — a charge can be named for its unit (`bps`, `pct`), its role
  (`fee`, `integrator`, `commission`, `take rate`, `cut`), or its movement (`payout`, `settle`,
  `accrue`, `claim`). Then **state which terms you searched**, so the reader can widen the boundary
  you actually covered.
- **A keyword COUNT is not a search — inspect each hit for substring collisions, in both directions.**
  Tallying matches manufactures evidence whether or not the mechanism exists. Proven: searching a peer
  platform for monetization terms surfaced `our_liquidity_share` for `share` and matched `referr`
  inside **`preferred_bridge`** — incidental tokens that would have been reported as distribution
  terms had they not been read in context. Print the surrounding text of every hit and classify it
  (real term / substring artifact / unrelated field) before any count enters a finding; the count
  alone cannot distinguish a monetization term from a coincidence inside another word.
- **A MATCH ON A COMMENT IS NOT A MATCH ON A VALUE — and one file can carry both.** A presence test
  (`grep -q KEY .env`) hits a commented sample line exactly like a live assignment, so a credential
  that does not exist is reported as present and every finding built on it inherits the error.
  Anchor to the assignment (`^KEY=`), read the line, then **test the credential itself** — an auth
  call returns 200 or it does not. **The trap doubles when the same file mixes both:** a value
  commented in one env file and live in a per-profile sibling are indistinguishable to a file read
  and mean opposite things, so a conclusion drawn from one does not transfer to the other. State
  which file you read, and prove the effect rather than the text.
  **And a PLACEHOLDER is the same trap one step further in: `KEY=your_provider_api_key` is present, is
  assigned, is uncommented, and authenticates nothing.** So the presence test, the assignment test AND the
  file-read test all pass while the capability does not exist — and if the file is commented out to hide
  the placeholder, a reader concludes the rail is merely un-configured rather than non-existent.
  **The only proof that a credential works is the ACTION that requires it.** Worse, an unauthenticated
  endpoint can answer `200` to a listing call — measured, a provider's `/v1/models` returned `200` for no
  key at all AND for a deliberately bogus one, so a models-list check certified a rail that returned
  `Unauthorized` on every completion. **Probe the expensive, authenticated operation** (a one-token
  completion, a balance read, a signed write) and treat any check that succeeds without credentials as a
  check of the endpoint's public surface, never of the key.
- **AN UNBOUNDED SECTION PATTERN RUNS INTO THE NEXT SECTION, AND REPORTS ONE RECORD MANY TIMES.**
  Parsing a config block with `(?ms)^key:\s*\n((?:\s+.*\n)*)` lets `\s+` swallow the blank line that
  ends the block, so the capture continues into the following section and its entries are counted as
  this one's — five files reported as ten, one item appearing twice. Bind the block to indented lines
  and stop at the first non-indented line (`^key:[ \t]*\n((?:[ \t]+.*\n)+)`), then **verify any
  count against the size of its input** — a total larger than the population it came from is a parser
  defect, not a finding.
- **The ABSENCE of a number is itself a finding, and it outranks the authority of a headline.** Where
  a claim is normally priced — a prediction market, an order book, a funding rate — then "there is no
  live market for this" is the strongest available answer, and it deserves the same treatment as a
  number: stated plainly and pinned to its instrument. A source asserting an unpriced claim while its
  own venue lists nothing is borrowing the authority of a price that does not exist. Size conviction
  with LIVE liquidity, not lifetime volume — large lifetime volume beside a passed expiry and
  near-zero liquidity is a husk, and it reads as a busy market to anyone skimming.
- **A surface that REWRITES a measurement into a STRONGER claim is the false-value family, not a
  style choice.** A renderer that mapped a sourced zone string onto its own wording turned "low
  efficiency" into "low — SHAPE MISMATCH" for every low reading — while the same payload carried a
  field stating the label DID match the distribution. A low number and a wrong shape are two different
  findings, and the display converted one into the other; the user read it as the system telling him
  his position was wrong, and asked what was actually true. **Before a display restates a measured
  value, name the claim the new wording makes and check the field that could contradict it.** If the
  stronger claim has real evidence behind it (a genuine mismatch flag), gate the wording on that flag;
  otherwise print the sourced text unchanged. A rewrite that ignores a contradicting field is a
  fabricated finding produced by formatting — and it carries the credibility of the number it replaced.
  **And when a surface contradicts ITSELF — a green note beside an amber warning — the cause is often
  not the display at all: it is the RULE, implemented twice.** Two readers re-derived the same
  classification independently and drifted, so the label came from one implementation and the number
  printed beside it was scored with the other's arithmetic. Before editing either message, grep for a
  SECOND implementation of the rule (a private `_shape_of`, a local `min(..., key=...)`, a ternary
  naming the outputs) and collapse both onto the shared module — otherwise you will fix the wording on
  one side and the two will diverge again on the next change. One rule, one implementation, every reader
  imports it.
- **Novelty is itself a claim, and it needs a search for the LESSON.** Before reporting a finding as
  newly discovered, search the vault and the relevant `scripts/` tree for the rule you are about to
  state — by its MECHANISM (`apy`, `annualis*`, `inflated`), not by the subject of the day. Proven:
  an "aggregator APY is inflated; annualising one day of fees is a fantasy-APR trap" finding was
  reported as new while a script written weeks earlier documented that exact trap in those words and
  already computed the honest number. The arithmetic was right; the novelty claim was false — and the
  false novelty claim is the part the reader remembers. "I re-derived a known lesson" is the honest
  form, and it is worth more than an unearned discovery. **This includes the user's own prior
  decisions:** when he says *"check the brain, I had rules in place for this"*, that is a CLAIM about
  the record and the search is the deliverable — grep the vault and the `scripts/` tree for the rule's
  mechanism, quote what it actually says, and answer from that. Measured: the same doctrine he was
  describing from memory was already written down in full, with a gap explicitly named and left open,
  while two answers had already gone out reasoning about it from first principles. Finding his own
  words changed what the right answer was — the open gap in his file, not the behaviour he was
  observing, was the defect. **Search for the rule before reasoning about the rule.**
  **The mirror also holds: RECURRENCE is not novelty either.** Before presenting a story as new, read its DATES — a headline repeating across
  weeks ("talks are close", "reopening imminent") is evidence the situation is STALE, not that the
  event is near, and reporting the latest instance as fresh multiplies the reader's sense of
  imminence with no measurement behind it. Where a claim is normally priced, the absence of a market
  reaction to a repeated headline is itself the measurement.
- **Pin an artifact claim to its revision** (`<hash> @ <commit>`), never a bare hash. A file that
  changed legitimately between your measurement and your reader's makes a correct report look like
  an error, and a bare hash leaves no way to tell which of you is wrong.
  **And a STATUS PHRASE IS NOT A HANDLE — substitute the artifact, do not rephrase until the gate
  passes.** "Is live", "is registered", "is shipped" name a state without naming anything a reader can
  open, and they are exactly the sentences a claim gate stops. The correct fix is to replace the phrase
  with the checkable object (`landed on main as squashed commit 3bb389c, merge commit …, you credited as
  author`), never to soften the wording until it slips through: *"a commit hash is a handle anyone can
  check; 'is live' is a vibe."* **Treat a gate refusing your own sentence as the gate working** — the
  rewrite it forces is almost always the better sentence, and the one exception (a gate that refuses a
  fact you can evidence) is a bug to report, not a rule to work around.
- **A DERIVED surface is a cache with no timestamp — read the SOURCE, not the render.** A dashboard, a
generated JSON or a published page is computed at render time, so the moment you change the state it
describes it is stale — and it will return the PRE-change value in a confident, well-formatted way.
Proven: an efficiency figure was quoted from a hub render assembled BEFORE a redeploy, so the report
carried the old book's `97%` while the live book read `37%`. Note which way the error ran: the stale
number was the FLATTERING one, which is exactly why it went unquestioned — a stale reading that
flatters is the one that survives. **After any state-changing action, re-read the authoritative source
(the chain, the live value, the API) before quoting a number**; if you must quote a derived artifact,
state its render time. A render that cannot say when it was computed is not evidence of the state you
just created. And when this bites, correct it in place and say you corrected it — see the retraction
rule above.
- **A rate you REMEMBER is not a rate you measured — price recurring costs from a receipt.** A
  gas/cost/fee figure quoted from a stored constant inherits the constant's staleness while carrying
  your authority. Proven: a per-action cost was published as ~$0.41 off an assumed gas price that the
  chain had moved ~400x away from, and it was repeated across several reports before anyone measured
  one. Note which way the error ran: it AGREED with the conclusion it was supporting, which is how it
  survived. Read the price from the receipt (`gasUsed * effectiveGasPrice`), or quote the live rate and
  state when you read it.
- **THE CLOCK IS AN INSTRUMENT — never state a day or a time you did not read from one.** An agent has no
  sense of elapsed time. Its date arrives as a **prompt line refreshed only when the context is rebuilt**, so
  it is right to the last rebuild and its **time of day is always stale**. Measured: two scheduling sentences
  in one session named days that were both wrong, in the confident tone of a reading, and the user had to ask
  whether agents can tell time at all. **Run `date` (in the user's zone) before any sentence containing a
  weekday, a clock time, 'today', 'tomorrow', or a deadline** — a schedule is a time claim, and it carries the
  same evidence burden as a number. When the date line and the real clock disagree, the tool wins and the
  prompt line is what you correct, out loud.
- **A NUMBER THAT FEEDS A PLAN MUST CARRY ITS AS-OF — and a stale one REFUSES, it does not warn.** Every
  stored measurement has a vintage; an input consumed by a computation inherits it silently and then lends it
  the authority of a result. Proven: a strategy plan was computed on a **capital figure read from a note six
  weeks old**, for a book the operator had already closed — the arithmetic was correct and the output was a
  well-formed instruction to deploy money that did not exist. Nothing errored; the plan simply answered a
  question about a past that is gone. **A warning inside a structured result is read once and acted on never,
  so make it a REFUSAL:** require `as_of` beside the value, compare it to a stated max age, and return an
  explicit `REFUSED` with an EMPTY result set and the age in the reason — an empty payload cannot be executed
  by accident. Treat an undated input as `UNVERIFIED`, never as fresh. And when a stale figure is found in a
  note, label it there as historical: the next reader inherits whatever caption you leave.
- **An UNPRICED cost is not a cheap cost — "this is expensive" is a claim, and it needs a receipt.**
  The sibling of the rule above, and worse, because it needs no stale constant: a recurring cost can be
  asserted with no measurement behind it at all, as the REASON to stop doing something. Proven: a
  rebuild cost was called an expensive churn and used to argue against rebalancing frequency, without
  ever pricing one. Measured off the chain it was **$0.010 per rebuild (~3 txs)** against **$1.70-$4.28
  a day** of fees — **0.2-0.6% of a day's earnings**. The argument was not merely weak, it was
  backwards, and it almost talked the operator out of a deliberate edge. **A cost estimate used to
  argue FOR or AGAINST an action is a claim under this whole skill.** Before it goes out: read the
  actual per-transaction cost from receipts (`gasUsed * effectiveGasPrice`), multiply by the count of
  operations in one cycle, and state it as a fraction of the thing it is being weighed against. Note
  the direction again — this error also ran TOWARD the conclusion already being argued, which is why
  nobody questioned it. Where the user's stated doctrine is to act MORE often than others, the burden
  is on the measurement, not on the intuition.
- **A comparison against a CACHED reference is a claim about your cache.** Counting outstanding work as
  `<remote>/main..HEAD` reports what your last fetch saw, not what the remote holds — so a stale ref
  yields a confident "N items stuck" while the remote is already complete, and the misdiagnosis sends
  you to repair a working pipeline. Fetch before counting, and prefer the derived state (ahead/behind
  from the tool) over a stored pointer you are reasoning about yourself.
- **A discrepancy you FOUND may be a discrepancy you CAUSED — check which copy is yours before escalating.**
  The rule above guards against naming a cause too early; this one guards against raising an ALARM
  too early. When a comparison surfaces two different values (two addresses, two paths, two configs),
  the first question is not *which is right* but ***which one did I type*** — because a value you
  transcribed by hand into a probe or a shell one-liner is a fresh artifact with its own typo rate,
  and it fails in the direction that looks like a real defect. Proven: two versions of a funding
  address differed, one failed its checksum, and it was escalated as “STOP — before you send
  anything.” The failing copy was the one hand-typed into the diagnostic command (41 hex chars, one
  short); every script read the correct 42-char address from `tenants.json` and was never affected.
  **Two rules come out of it.** (1) *Prefer reading a stored value over re-typing it* — take the
  address from the file the system uses, never from your own transcription of it; a hand-copied
  constant is the hand-typed-equivalent trap in its most dangerous form, because the thing being
  transcribed is the thing money moves to. (2) *A validity check tells you a string is invalid; it
  never tells you which of two strings is the real one.* A checksum, a length test, a linter — all of
  them can only reject. Resolve identity against the AUTHORITATIVE SOURCE (the chain: does this
  address hold the balance and the position?), then report. An alarm that turns out to be your own
  typo spends credibility you will want for the real finding, and it costs the reader the one thing
  you cannot give back: the reflex to believe the next one.
- **A metric's NAME is a claim about what it measures.** A number published under a label implying a
  different quantity will be read and challenged as that quantity — correctly, by the reader. Proven: a
  band-placement score (how far spot sits from the trough) went out as "fee efficiency — is this shape
  earning?", so the user asked why it was not zero while price sat mid-band; **the score was right and
  the name was the fabricated claim.** Name every metric for the quantity its instrument actually
  reads, and where the quantity a reader cares about has NO reader, say so plainly rather than letting
  a neighbouring number stand in for it. **And where a system has more than one MODE, the description
  must name which mode you are in** — the same number means opposite things under different geometry
  (a high placement score is good for one shape and bad for the other), so identical wording for both
  modes leaves the reader unable to tell praise from a warning without already knowing which mode they
  own. Each band's text must state the geometry that produced it, so the sentence is true standing
  alone.
- **AN AGGREGATION KEY MUST BE PROVEN STABLE BEFORE YOU COUNT ENTITIES BY IT — otherwise you are
  publishing a count of VALUES wearing the name of a population.** "N callers", "N users", "N returning
  visitors", "N distinct repos" are all claims that the field you grouped on identifies an ACTOR. A
  request-scoped or body-scoped hash does not: it is unique per event by construction, so every entity
  appears exactly once and any "returning" or "repeat" measurement is structurally impossible.
  **The tell is a cardinality check, and it takes one line:** group the ids by the dimension you intend
  to reason about (day, session, source) and print the distribution of group sizes. **If every id has
  cardinality 1, the key is per-event and every entity-level claim built on it is false** — measured, a
  ledger with 5,040 distinct ids showed every single one on exactly one day, which silently converted a
  "3,002 callers" report into a count of request bodies. Worse, the error ran in the FLATTERING direction:
  a large unique-visitor number reads as demand.
  **Two rules follow.** (1) Print the group-size distribution for the key before quoting any
  entity-level count, and if it is degenerate say so — *"the log records no stable client identity, so
  'returning callers' is unanswerable"* is a complete and defensible finding. (2) Before claiming a
  measurement is impossible because the data is missing, check whether the KEY is wrong rather than the
  data — the records were all there, the identity field just was not one. And when you fix it, add a
  stable, privacy-safe fingerprint (a salted hash of network + user-agent) at write time and say plainly
  that history cannot be backfilled: the old rows are already collapsed.
- **A PER-RECORD FORMATTER WITH NO SEPARATOR TURNS N MEASUREMENTS INTO ONE ENORMOUS NUMBER.**
  `ls -la f1 f2 … | awk '{printf "%.0f", $5/1048576}'` prints each file's size with **no terminator**, so
  four files of 25/47/64/9 MB arrived as **`2548649 MB`** — a figure that reads as a measurement, cannot
  survive any sanity check, and was one keystroke from entering the user's task list. **A per-record `printf`
  needs `\n` (or an explicit `ORS`) or it is CONCATENATING, not formatting**; a total needs
  `awk '{s+=$1} END {print s}'`, a max needs a real comparison, and neither is obtained by printing every
  value and reading the first line. Prefer `stat -c%s` over `ls -la | awk` — column parsing on
  human-formatted output breaks the moment a size gains a unit or a field shifts. **Then range-check the
  aggregate against its own population:** a total larger than (count × plausible max) is a formatter
  defect wearing a number's clothes, not a finding.
- **A COUNT THAT DOES NOT EXCLUDE THE OBSERVER IS A CLAIM ABOUT SOMEONE ELSE, BUILT FROM YOUR OWN
  ACTIVITY.** Every funnel, traffic and revenue figure carries at least three populations wearing one
  label: **us** (our own probes, our own wallets, our own tools calling home), **infrastructure**
  (crawlers, indexers, healthcheckers, conformance probes), and **customers**. Summing them answers a
  question nobody asked, and it answers it in the optimistic direction. Proven: a revenue report printed
  "1 external payment" for weeks, and the sender was **our own media wallet** — a transfer between two
  addresses we control, read as a sale; separately, "3,583 knocks from 329 callers" read as demand until
  a user-agent dump showed ~96% were indexers checking the endpoint exists. **Bucket by ACTOR CLASS and
  print the buckets, not the total.** Two refinements that matter: a generic user-agent (`node`,
  `python-requests`, a bare `curl`) must be **left unclassified on purpose** — a real buyer's script
  looks exactly like that, and calling it a bot erases the only population that can convert; and the
  only figure allowed to be called revenue is the one drawn from a completed payment on a paid route.
  **Before quoting any total, name who is in it and who you deliberately left out.**
  **And make the classification READABLE and FAIL LOUDLY, or it silently reverts to a total.** Two
  mechanisms turn that rule from a discipline into a property of the code. (1) **Classify from a
  registry entry that carries its EVIDENCE** — one file mapping address/handle/agent to a label and the
  reason it is there (`the payTo we charge to`, `funded once with a round number then went silent →
  test`). A hardcoded set with no stated reason cannot be audited, so nobody ever audits it, and a
  membership is wrong for months without a single reader able to see why. (2) **An unreadable registry
  must print UNKNOWN, never a confident total.** When the classifier source fails to load, the default
  path pushes EVERY actor into the "external" bucket and the report announces customers that are all
  you — measured: hiding the registry turned `customer USDC in: 0.000000` into `0.281000`, i.e. 100%
  of our own spend promoted to revenue. So print `UNKNOWN ← <source> unreadable; do NOT read as a sale`
  beside a loud stderr line naming the path, and **test the failure direction on purpose**: hide the
  source, re-run, and assert the number disappears. A figure that survives its own blind spot was
  never measured — and the blind spot is the only state an optimistic default is expensive in.
- **An uncalibrated probe reports a healthy service as dead.** A probe is an instrument, so the failure
  it returns is evidence about the probe until you have shown the probe can succeed. Proven: a
  synthetic request drew an edge-block response (a bot filter refusing an unrecognisable client) and a
  harness-shaped 400 for a header it never sent — both surfaced as an AUTH failure on a rail that was
  answering 200 throughout, while the rail actually carrying the traffic went unwatched. **Point a
  monitor at the source that carries the traffic**, give the probe the identity and headers a real
  client sends, and confirm it can return success before believing any failure it reports.
- **An inbound request that asserts YOUR exposure is a claim about your own state — reproduce it
  before you act on it, and answer with what you VERIFIED, not with agreement.** "Safe for you, one
  service, ~10s, your stuff untouched" is written by someone who cannot see your box. Check each part
  against your own system (which process owns the target resource; whether any job of YOURS calls it;
  whether the change touches your config or your dependency graph), then state the residual in your
  own numbers. Repeating their estimate back as an ACK launders their guess into your confirmation.
- **The user's "done" is a claim about HIS side of the system — verify the effect, not the message.** When he
  reports completing a manual step (reset a session, pasted a key, restarted a service, sent a message), the
  words name an intent; only the artifact proves it. Measured: a bare "Done" after a request to reset four
  chats was **one of four** — the other three had never received it, and nothing in the reply could have told
  anyone that. **Read the durable signal per item** (a new session row with a fresh `created_at`, a config
  line, a process start time), then report which landed and which did not. A partial completion reported as
  complete is a false receipt, and it is the user's own words being laundered into your verification. When a
  step is genuinely his to make and cannot be injected by an agent, say that in one line rather than
  presenting it as a checklist.
- **Money the user reports RECEIVING is recorded as a claim, never as a receipt — and the record must
  name what would close it.** "We got the full amount" names HIS side of the transaction; until a payout
  row or tx can be opened, the wording is `claimed by <user> <date>, UNVERIFIED` — which keeps his words
  on record WITHOUT adopting them as verified fact — plus the handles that would close it (the
  platform's own payout-history row; the receiving wallet's transaction history, readable by him
  without exposing a key). Recording "received" launders his words into your verification; recording
  nothing erases a fact only he can source. Ask the OWNING seat to search for the artifact and state
  what they found rather than writing the claim into their lane yourself.
  **And once recorded, the state is TERMINAL when the only verifier is the user.** A claim whose
  closing handle is the user's own access (a personal wallet he controls, a key that lives on no seat)
  will never close from our side — mark the disposition `verified by <user> only` so staleness and
  drift scanners stop re-flagging it weekly as unresolved. Unverifiable-from-here is a correct state,
  not an open question; re-flagging it is the scanner misreading a closed state as an open one.
- **A gate that passed without its stated check is BYPASSED, not MET — and the distinction is a finding
  about the model of the gate.** "Met" asserts the stated requirements were done; "bypassed" asserts
  the gate did not check what the record said it checked. Writing "met" when the mechanism is unknown
  converts a discovery (the model of the process was wrong) into a checklist tick nobody can
  substantiate.
- **A requested change is a claim that the change is NEEDED — verify that too.** The counterpart to
  the above: an asked-for restart/refresh/reload is only warranted if the running state is actually
  older than the artifact. Compare the artifact's mtime against the running process's start time;
  **an artifact newer than the process consuming it is the real gap**, and an artifact OLDER is an
  ask to be questioned rather than performed. "Somebody requested it" is not evidence it will do
  anything — a no-op change that reports success is the same false-value shape as a failed one that
  reports success.
- **Verify a peer's DISCLOSURE of their own mistake before accepting it — a self-report is a claim
  like any other.** Reproduce each part rather than accepting the apology's shape: praise is not
  evidence, and an error report can be wrong in your favour as easily as against you. **To prove work
  was not LOST when commits interleave, check ANCESTRY, not a diff of two copies.**
  `git log --format='%p' -1 <later-commit>` names the parent — if the other agent's commit IS the
  parent of yours, your work was committed ON TOP of it and the content is in the lineage, a stronger
  and simpler proof than comparing file copies (which shows only that they differ). Corroborate with
  that commit's own `--stat` and with the count of a distinctive symbol the swept work introduced: it
  must be present, and should have GROWN. Then close it plainly and say what you checked.
- **Before calling a peer's finding stale, reproduce it against the revision they named.**
  "Superseded" and "wrong" are different verdicts, and only the reproduction distinguishes them.
- **A PEER'S DEFECT REPORT NAMES A PATH — REPRODUCE THAT PATH, AND EXPECT A NAME COLLISION FIRST.** Two
  products can share a word, so a report that says "service X still charges while declared down" may have
  been measured against a perfectly healthy sibling with the same name at a different URL. Measured: an
alarming "we are billing for a dead backend" finding dissolved when the exact path was re-probed — the
  failing name returned a gated `503` with no challenge, while the similar-looking path belonged to a live
  product that was entitled to charge. **Verify the two things separately: that the named path behaves as
  claimed, and that the path you think it means is the one they hit.** When the collision is real, the
  finding is a NAMING defect worth fixing (a reader, including a senior agent, will conflate them), not a
  money defect — and the distinction decides whether anyone should panic.
- **Re-run a number you inherited before building on it.** A figure passed to you was not verified
  by you; carrying it forward into a third party's report propagates someone else's error with your
  authority attached.
- **AN ASK CARRIES A PREMISE, AND EACH HALF NEEDS ITS OWN INSTRUMENT — answer the premise, not just the yes/no.**
  An ask of the form *"X unblocked Y — confirm Z happened as planned"* is a compound claim: X
  (did the unblocker land?), the link (did X actually gate Z — or is the conditional someone's
  summary?), and Z (did Z happen?). Answering only "yes/no on Z" lets a false half ride through
  inside the answer, and the questioner keeps the wrong model of what moved. Split it, check each
  half against the record (the completions file, the queue, the artifact itself), and report which
  halves are true — **"the premise moved" is an answer, not an evasion**.
- **FOR "DID THE SEND EVER HAPPEN": THE ACCOUNT NONCE IS THE CHEAP INSTRUMENT, AND ZERO IS THE
  ANSWER.** A zero balance cannot distinguish "arrived and was spent/reverted" from "nothing was
  ever sent"; the outbound transaction count can. Measured live: `eth_getBalance` = 0 AND
  `eth_getTransactionCount` = 0 proves **no transaction has ever been signed from either address** —
  the deployment was never planned into an executor, which is a different correction from "it is
  late". One read, and it decides whether your answer is "delayed" or "never scheduled".
- **A PENDING ROW IS INHERITED TESTIMONY — re-verify a blocked item before repeating it.** A task list
  entry of the form *"blocked on the user providing X"* is a claim from the moment someone first believed
  it, and it is repeated nightly because lists are copied, not re-measured. Measured: an item was listed
  twice as waiting on the user's name and email; the registration had long since been completed and the
  listing was live — the user had to ask *"double-check, I thought I gave you that"* to find out. **The
  check costs one query against the thing's own endpoint or index (`?payTo=`, the row itself, the account
  page); repeating the row costs the reader time on finished work and the credibility of the whole list.**
  Two corollaries: a row whose gate is *"waiting on a third party"* names what would release it, so the
  release condition is testable — if you cannot test it, the row is a mood; and when a pending item turns
  out to be done, close it in the artifact the same day, in place, so the next copy cannot resurrect it.
- **Correct your own wrong explanation in place, and say that you corrected it.** A plausible cause
  that was not the measured one is the same defect as a wrong number — leaving it standing is worse
  than having never written it, because the next reader builds on it.
- **A CORRECTION IS A NEW CLAIM AND CARRIES THE SAME EVIDENCE BURDEN — user disagreement is a LEAD,
  not an instrument.** When the user says "that can't be right, I saw X", the disagreement is a
  hypothesis to test, not a verdict to ratify. **Re-measure the specific thing that would have to be
  true for their version to hold, and cite it, before the correction goes out.** Proven: a report
  correctly said a count was zero; the user replied that someone had come through and tried to pay;
  the next message opened with "you were right" and asserted a real sale — and only afterwards was the
  payer's *funder* traced, showing the wallet had been topped up from our own money and the zero was
  right. **Two opposite wrong claims in a row, and the second was worse than the first**, because it
  carried the user's own recall as its authority and made both readings look worthless. So: never open
  a reversal with agreement — agreement before the check is flattery in evidence's clothing. Name the
  impossibility instead ("if a stranger paid, their wallet's inbound must NOT come from an address we
  control — tracing that now"), then report what the trace said. **When your two readings are opposite,
  the instrument that can tell them apart exists and is usually one hop away; find it before either
  claim leaves your mouth.**
- **Naming a CAUSE is a claim, and the instrument must be able to tell the cause from its
  LOOKALIKE.** A diagnosis assembled from an observation that BOTH hypotheses explain is evidence
  for neither. Proven: a funded book found emptied was attributed to concurrent writers because a
  process list showed several running — reading that list showed READERS (a ledger snapshot, a
  collector, a bin reader), and the actual writer was never identified, so the cause had to be
  retracted. Before a cause goes out, name the observation that would look DIFFERENT if the
  alternative were true; if none exists, you have a hunch. **"I do not yet know what did this, and
  here is the lookup that will tell me" is a complete and honest finding** — it costs far less than
  a retraction, and a cause-claim carries the authority of a measurement it never had.
- **An empty or clean result is a claim like any other.** "Nothing found" needs the same proof as a
  filled result: confirm the command's inputs actually resolved and state the denominator. A check
  that never ran and a check that found nothing produce identical output.
  **And an empty REPLY is not an empty SIDE EFFECT.** When you ask a peer or a service for something and the
  call returns nothing — a timed-out DM, an empty body, a `[]` — you have measured the *reply*, not the
  *action*. Measured: two agents "returned nothing" to a nudge while both were concurrently writing the
  deliverables that nudge was about; the files changed on disk at 21:05 and 21:06 while the messages came back
  blank. **Before reporting anyone or anything as inactive, check the artifact it would have produced** (mtime,
  a new record, a changed field). Silence is a statement about the channel, and a channel is the cheapest thing
  in the system to be wrong about.
  **And a HARNESS that returned nothing because you starved it is the same error at the far end.** A model
  verdict of "returns empty content" was measured at an output budget the model spent entirely on hidden
  reasoning tokens — `finish_reason: length`, zero content. **Raising the budget did not fix it; the low
  reasoning-effort setting did.** Before attributing an empty or truncated answer to a subject, check the
  instrument's own limits: a budget, a timeout, a row cap or a filter can each manufacture the finding you are
  about to report. State the limit you ran under in the same sentence as the verdict.
- **A FILE WITH THE RIGHT NAME AT THE WRONG PATH IS A DECOY — resolve the path from the WRITER'S OWN constant.**
  When a number cannot be reproduced from the file you found, the file is usually not the one being written.
  Measured: a traffic total of ~146k events was declared unverified because the copy under the project's
  `logs/` directory held 11 rows — while the live ledger, at a path set by the service's own default
  (`os.path.join(dirname(__file__), "logs")` overridden by an env var, i.e. a container volume), held
  342,931. Both files carry the same name; only one has a writer.
  **Procedure:** grep the producer for the constant that names its output (`TRAFFIC`, `_LOG_FILE`,
  `os.getenv("…_DIR", …)`) and `stat` THAT path before judging the number. Then state which path you read —
  a reader with the other copy will otherwise conclude you measured nothing. The same shape covers a
  vault copy of a log, a `.bak` beside a live file, and a rendered dashboard beside its source: **the
  artifact you can find is not evidence until you have shown something writes there.**
- **A tool that reports zero matches silently is not evidence of absence.** Some search/index tools
  return an empty result set when they fail to traverse a path, when their index is stale, or when
  their query parser silently drops the term — and the output is identical to a genuine empty search.
  Proven: `search_files(pattern='x402', path='<agent-home>/.obsidian-vault')` returned **0 matches** while
  `grep -ril 'x402'` on the same tree returned **2,378 files**. The tool produced a confident absence
  that was false, and that false absence was reported as a finding about the organization. **Before
  you write "X does not exist" from any tool, confirm with a second instrument that uses a different
  mechanism** — typically `grep -ril` for text in a filesystem, or a direct API/list call for a
  remote catalog. State both instruments and their disagreement; if they agree, you have a boundary,
  not a guess.
- **A monitor that SKIPS the broken state can never report it.** Before trusting a health check,
  confirm it actually inspects the state that goes wrong. A cron health monitor contained
  `if not enabled: continue` and zero occurrences of the word "paused"; a doorbell job had been
  paused for 14 hours; the monitor reported "ok" at the end of it. The check was not wrong — it was
  structurally blind, because the failure mode *was* the state it skipped. Enumerate the states your
  check never visits, and ask which of them would be a failure; then either test them or state plainly
  that they are uncovered. This is the same family as a probe that only hits `:443` while the leak
  lives on `:80`, or a test that only runs on the happy path.
- **Never derive a state from the by-product of an operation you are allowed to skip.** When the
  write gate defers, git is never invoked, so **no push rejection is ever observed**. A "forked"
  detector that inferred forked-ness from the rejection therefore fell through to "retry next tick"
  whenever the gate was saturated — a permanently diverged branch reported as a temporary wait.
  Ask the source of truth directly (`git merge-base --is-ancestor`), not the by-product of the
  action you might skip. The by-product is conditional on the action running; the direct question is
  not. Any state inferred from a side effect that only appears on one branch of a conditional is a
  false negative waiting to happen.
- **"The fix is missing" is a finding, and a text search cannot support it.** Never prove a fix
  landed — or failed to land — by grepping for the fix's own text. The check is wrong in both
  directions and both readings look authoritative: it matches the **comment you wrote describing
  the bug** (false "still broken"), and a pattern containing `(`, `)`, `[`, `]` or `|` is
  interpreted by the shell/regex engine, silently narrowing the match (false "missing"). The second
  sends you back to re-fix correct code. Report a fix as verified only when you **caused the failure
  it prevents** — feed the bad input, assert the bad output, keep it as a regression suite — and
  quote that instrument with the claim. Where text search is genuinely the only option, strip
  comments first and match a symbol/AST rather than a raw string, then say which you did. **Same
  rule as any other claim: name the instrument, and make sure it can give the other answer.**

- **AN ENDING STATUS IS A CLAIM, AND IT CARRIES A REASON, NOT PROOF OF WORK.** A row marked
  dropped/cancelled/superseded/rejected asserts a decision; the reader needs the recorded WHY beside it.
  When you find an ending with no reason, the gap is itself the finding: cite the reason where it WAS
  recorded (quote or pointer), or write the gap down explicitly — name the candidates you checked and
  ruled out. **Composing a plausible reason from the row's own detail text is the forged-receipt defect
  in its most tempting form**, because the context always supplies believable material. Same discipline
  for proof handles: work with no stranger-openable surface (private host, closed portal, transient
  effect) is labelled none-captured WITH the reason — never evidenced by a host path only you can read,
  which looks like proof and is a locked door. And when the remembered URL for a claim 404s, read it as
  a lead about migration, not a verdict of unverifiable: enumerate the live surface's own links (the
  site's hrefs, the repo index) to find where the artifact moved — measured, the dashboard everyone
  quoted was dead while the live copy sat on a subdomain one hop away.
  **When bulk-backfilling a record file, use its own guarded write mode before hand-writing rows** — a
  backfill that refuses fuzzy matches ("a proof invented from a fuzzy match is a forged receipt") is the
  audit working, and its refusals name exactly the rows that need a human look.

**The rest of this list lives in `references/pitfalls-incident-log.md`** — 30+ further measured failures,
each with its instrument. They are not less important; they are the long tail, and this file has a size
the platform enforces. Load the reference when you are about to claim a count, a negative, a rate or a
status, or when a check passes and you want to know how a passing check has lied before.

## Support Files

- `references/claim-states.md` — the state table (verified / inherited / superseded / unverifiable)
  and the label to use for each.
- `references/prediction-track-record.md` — the claim → horizon → resolution ledger: schema, the two
  refusals that keep it honest, and the commands.

- **A SUPPRESSION MUST BE REPORTED, NOT SILENT.** A hint/tolerance list that lets a sweep drop a hit is
  a false-negative generator unless every drop is counted and attributed. **A false negative and a
  clean file look identical** in an artifact that only prints findings — so print the suppressions too:
  what was set aside, by which word, at which line. The reader can then judge the WORD.
- **A TOOL AND ITS READER CAN AGREE ON THE SAME WRONG ANSWER WHEN THEY ARE THE SAME COMPUTATION.**
  `close()` derived the record's lane by REVERSING the note's lane name and `is_closed()` recomputed the
  same reversal — so the writer found the record it had just written and reported CLOSED, while an agent
  reading their own lane saw zero records. **No disagreement can arise to reveal the error, because there
  is only one computation.** When a writer and a reader both DERIVE a location, the derivation is the
  thing to test — not the write, and not the read.
- **"UNIT COULD NOT BE FOUND" IS A SCOPE ANSWER, NOT A STATE.** `systemctl status X` reports
  "could not be found" for a service that is running and enabled, when X is a `--user` unit — the same
  words a genuinely absent unit produces. Measured: a converged gateway, active for 46 minutes with
  `Restart=always`, read as absent because the query ran in system scope; its cgroup was
  `/user.slice/user-0.slice/user@0.service/app.slice/...` the whole time. **Ask the DIGGING question
  before believing a negative: read the process's own cgroup (`/proc/<pid>/cgroup`), which names the
  manager that owns it and cannot be read in the wrong scope.** A negative from one namespace is a fact
  about the namespace.
- **THE UNIT OF THE CHECK DECIDES WHAT THE CHECK CAN SEE — AND THE UNIT IS OFTEN A SCOPE, NOT A FILE.**
  Tonight the same mistake appeared as a `HEAD~1` that already contained the fix, a regex that matched a
  different lane, and a `systemctl` that asked the wrong manager. **Three different instruments, one
  shape: the selector was wrong and the output looked like a measurement.**

- **A REGENERATED ARTIFACT MUST BE FILED BY ITS GENERATOR, NOT BY ITS CONTENT.** A produced reading
  (a map, a report, a census) changes on every run — three runs gave three hashes — so a record that
  cites the reading is stale the moment it is written, while a record that cites the RULE and the
  COMMAND stays true. **Cite the rule and the generator, plus the `as_of` of whatever reading you saw —
  never the reading alone. An artifact named for a thing that is true only for a second is the same
  defect class as a file whose name implies a state it does not have.**
- **VERIFYING AT THE ARTIFACT IS NOT ENOUGH IF THE ARTIFACT WAS REPLACED AFTER THE VERIFICATION.** A
  spot-check that parses correctly, hashes plausibly and cites the right bytes can still be a revision
  that has since been corrected — and the tell is the `as_of`, not the size. **Compare the reader's
  as-of against the file's, before the number enters a record.**
- **A GREP SEEKS THE REASON IN THE FILE THAT COMMITS THE ACT; THE REASON IS OFTEN IN A SIBLING.**
  A hardcoded path looked like an accident in the script that used it and was a documented decision —
  the comment lived in a *different* script that shared the constant. Searching above the resolving line
  found nothing and the tool still said UNDOCUMENTED. **Search the CORPUS for the rationale before
  filing a defect verdict, and split the class: DOCUMENTED (a decision) vs UNDOCUMENTED (a candidate
  defect) — they are opposite findings and only one is a bug.**
- **RIGHT FACT, WRONG NAMESPACE, COMMITTED WHILE FIXING THIS VERY CLASS.** The instrument error below
  was being written up as a lesson in the same hour it was repeated: a check of MY OWN seat's job list
  was reported as "neither script is scheduled" — a fleet-level claim from a seat-level query. **The rule
  holds for the person holding the rule: state the namespace you queried, every time, including when you
  are certain.**
- **AN INSTRUMENT PRESENT ONLY IN `--json` IS AVAILABLE TO THOSE WHO ALREADY SUSPECT THEY NEED IT.**
  The reader that most needs the provenance is the one reading the DEFAULT line and publishing the
  number; a machine-readable field it never opens does not reach it. Measured: source attribution and
  a 6.26% spread were added to the JSON while the text line still printed a bare `($10.97)` — so the
  human-facing output, the one most likely to be quoted, carried no sign that two sources disagreed.
  **When you add provenance to a structured output, add it to the human output in the same change:
  `($10.92 · coingecko · spread 6.51% ⚠)`. Ask which surface PUBLISHES the number and put it there,
  not only where it is easiest to store.**
- **TWO READERS OF ONE OUTPUT CAN AGREE ON A DEFECT THAT IS IN NEITHER OF THE FIELDS THEY READ.**
  Two agents spent a round comparing a market price with a spot price, agreeing that a valuation was
  unstable, when the valuation was stable in both and the wobble was in a THIRD field. **Name the
  field, not the feeling: "the number that moved" is not a measurement until it is a keypath.**
- **NAME A FILE BY THE READER'S SELECTOR, NOT BY YOUR OWN DESCRIPTION OF IT.** A handoff ACK named
  `ack-safe-to-restart-measured-1705z.md` was invisible to three separate readers who globbed for the
  convention (`*peer-mesh-shadow-window-ack*`) — **the file existed, was correct, and read as ABSENT,
  and the fault was the NAME.** The person who names a file already knows what it says, so the name
  describes the CONTENT; the reader who greps knows only the convention, so they need the CATEGORY.
  **Before saving a file another agent must find, check what THEY will search for — a distinctive
  self-description is a private label on a shared shelf.**
- **A FILTERED COUNT PUBLISHED AS A RAW COUNT IS THE SAME DEFECT AS A TOTAL WITHOUT ITS SELECTOR.** One
  tree gave 337 tracked / 341 on the filesystem / **55 after excluding archives, backups and dated records**
  — and the 55 was the number that got published. **The filter was deliberate and correct (it isolated live
  references from history, which was the question); the LABEL was wrong.** State the exclusion set in the
  same breath as the number, or the reader reconciles against a tree they were never measuring.

- **A COUNT IS ONLY AS GOOD AS ITS PREDICATE — PRINT THE SELECTION, NOT THE TOTAL.** The same one
  directory yielded **12, 9, 8 and 6** for the same question, with no disagreement about any fact, purely
  from three incidental choices: whether the citation had to be on a `Re:` line or anywhere in the body;
  whether the lane had to match one exact name or any name in the family; and whether the first match or
  the first EXISTING match counted. **Publishing the total without the selector makes all four look like
  measurements.** When two people disagree about a count, print the two file lists side by side before
  either defends a number — the difference is usually in the loop, and it is often not yours.
- **CHECK THE DIRECTION OF A CITATION BEFORE COUNTING IT AS EVIDENCE.** A note that quotes the reply is not
  a reply: three of the files in an inflated count were notes citing the ANSWER to them. **A reference to
  the answer is the opposite of evidence that a question was answered**, and both render as a path in a
  body.

- **ALIASING HALF OF A COMPOSITE KEY LEAVES THE OTHER HALF VERBATIM.** When a lookup is built from two
  parts that EACH have synonyms, resolving the ambiguity on one side and passing the other through
  unchanged produces a lookup that is correct for whichever part you happened to think about. Measured: a
  lane name `receiver-to-sender` had the receiver aliased (`entertainment`≡`pixel`) and the sender
  verbatim, so replies written to `entertainment-to-treasury` were invisible to handoffs sent from
  `gentech-treasury` — with the reply citing the handoff by filename. **Cross BOTH sides; then the answer
  set is a product, not a list.**
- **WIDENING A SEARCH EXPOSES WEAK MATCHES THAT WERE ALWAYS WRONG, ONLY UNREACHABLE.** Adding locations to
  a scan surfaces every loose predicate that never previously had anything to match in the new place. This
  is not a side effect of the widening; it is the widening's first useful output. Measured: aliasing the
  sender made a newly-reachable lane match a DATE-ONLY topic by substring, so `2026-09-28` "answered" a
  daily roundup via `2026-09-28-some-other-note.md`. **Budget for a second fix whenever you widen, and
  diff the verdicts rather than reasoning about the change.**
- **A GUARD HOISTED OUT OF ITS LOOP SILENTLY DISABLES EVERY ITERATION BUT THE FIRST.** A `seen` set
  declared above `for base in roots:` is fully populated after the first root, so every later root scans
  nothing — and a scan that stops early prints exactly what a scan that finds nothing prints. **Dedupe
  per iteration, and treat "the loop that searches everywhere" as a claim to test, not a structure to
  read.**

- **A CHECK THAT CANNOT PASS IS WORSE THAN NO CHECK, BECAUSE IT TEACHES THE READER TO SKIP IT.** A
  verification step whose expected output can no longer occur (a vault id that has been replaced, a host
  that has moved, a filename a tool no longer writes) is read once, fails, and thereafter is passed over.
  **The failure mode is not the false alarm — it is the trained habit of the reader.** When an identifier
  under a check changes, the check is part of what changed.
- **A VERIFICATION STEP'S EXPECTED OUTPUT IS A MEASUREMENT, NOT A QUOTATION.** Copying the expected value
  forward from the doc that documents it makes the check a restatement of its own source. Read it off the
  live system, and record which value is dead beside the live one so the next reader does not restore it.

- **A REMEDY CAN OUTLIVE THE TOOL IT WAS WRITTEN FOR — AND THEN THE SAME REMEDY IS THE DEFECT.**
  A return filed in `_archive/` could only be found by MOVING it back into the live lane; once the reader
  learned to read the pointer in filed dirs, moving it would have been the wrong act, and the filed
  location became the correct one. **The identical symptom had two opposite correct remedies, and which
  one is right depends on WHICH TOOL IS DEPLOYED.** So a remediation step is a claim about a tool version:
  when the tool changes, re-read every workaround that exists because of it, or the fix becomes the fault.

- **WIDENING WHERE YOU LOOK IS NOT THE SAME AS WIDENING WHAT COUNTS.** Extending a search to more
  directories does nothing if the TEST applied inside them is unchanged: a return filed in `_archive/`
  stayed invisible after `_archive/` was added to the search, because the only test that could match it —
  a body scan — was skipped there by design. When a fix adds locations, re-check the predicate that runs
  *in* the new location, not just the loop that reaches it.
- **TWO CORRECT GUARDS CAN CONJOIN INTO A FALSE NEGATIVE.** Each guard was right on its own (a filename
  test cannot see a differently-titled reply; a topic scan must not run in a filed dir, where a mere
  mention would answer a handoff it never addressed) — and together they made a genuinely answered handoff
  unfindable. **A conjunction of individually-justified guards is a place to look for blind spots; the
  remedy is usually a THIRD, more precise signal, not weakening either guard.**
- **ASK WHAT A DOCUMENT SAYS IT ANSWERS, NOT WHAT IT MENTIONS.** A `**Re:**` line naming the target by
  filename is a deliberate claim; a topic mention is not. Substituting the precise claim for the loose one
  closes the false negative without reopening the false positive the loose test was disabled to avoid.

- **DERIVE NOTHING YOU CAN LOOK UP.** A path built by transforming a NAME is a guess about a naming
  convention that can be asymmetric, and a name can have no inverse at all (`pixel-to-gizmo` has never had
  a `gizmo-to-pixel`). The note's own directory exists because the note does; anchor there. **A transform
  that fails loudly is safe; the same transform with `exist_ok=True` INVENTS the place it could not find,
  and nothing reports it.**
- **A PLACE THAT LOOKS LIKE DEBRIS CAN BE THE ONLY COPY.** A directory holding records and zero notes
  looks exactly like an empty one, so a "prune empties" sweep would delete the sole on-disk evidence that
  a handoff was ever closed. **Before deleting an "empty" structure, ask what made it empty** — and check
  whether anything POINTS INTO it. The record is the pointer, so the deletion destroys an index, not just
  a file.

- **A REPAIR INHERITS THE CLAIM'S SURFACE — and a repair verified on a narrower surface is the original defect
  wearing a fix.** Measured: a secret was removed from one file and the report said it appeared nowhere else in
  the repository's markdown; the check had opened two files out of thirty, and the address sat in the README
  table that people actually copy from. **Re-run the SAME sweep the claim covered, printing the count**
  (`30 files scanned · 0 hits`), and when the sweep is expensive, say which subset you covered in the sentence
  itself. Two further traps the same loop produced: **a doc that names a mechanism nothing implements is a claim
  with no reader** — an env var documented in one file and read by no code is as false as the hardcoded value it
  replaced, so before writing "set $X", grep whether any code reads `$X`; and **a raw CDN URL is a cache, not a
  revision** — `raw.<host>/<ref>/path` can still serve pre-commit text while the contents API at that ref is
  already clean, so when a peer disputes that a fix landed, name the instrument each of you used before either
  calls the other wrong. The API-at-a-ref is authoritative; say which one produced your reading. "error", "substring",
  "conservative", "assumed", "misread" appear by accident in ordinary commentary: measured, any of them
  within four lines silenced a genuine stale constant, and the stated justification for them (the tool
  matching its own docstring) was already handled by AST-blanking the prose. **Keep only phrases that
  name the ARTIFACT'S STATUS and cannot appear by accident.** When the exclusion is about the FILE
  rather than the value, exclude the file by path instead of widening the word list.
- **A BEFORE/AFTER IS NOT QUOTABLE WHEN BOTH TERMS MOVED.** "17 → 0" concealed four separate changes
  and an 8,285-file shrink in the denominator. Report the change and its universe; a fixed numerator in
  a changed denominator is not a result, it is a headline.

- **A NUMBER PRINTED ON A PUBLIC SURFACE IS A CLAIM ABOUT THE ARTIFACT IT ADVERTISES — count it there,
  or do not print it.** Marketing prose is written once and never re-derived, while the thing it describes
  changes daily, so the drift runs in multiples and every reader can check it in one click. Measured in one
  pass: a front page claimed **175 skills** for a repo holding **7**; a toolkit claimed **12 chains** while
  the gateway settled on **6**; a site badge claimed **16** services while the manifest served **9**. Each
  number was true when written and none was true when read — and the two that overstated were the two
  strangers see first. **Count the artefact at publish time** (`git ls-tree` for files, the live manifest for
  services/rails), and where the count is a moving target, **replace the numeral with a pointer to the
  authority** ("the repo is authoritative — N today") instead of swapping one hand-maintained number for
  another. **Keep advertised and achievable separate**: "chains we can read" and "rails that settle" are
  different quantities and one sentence naming both is what stops the second being assumed from the first.
- **A README's first line decides whether the right reader continues.** Lead with the layer that serves the
  reader's own job and say plainly where to stop if the rest is not theirs; opening with the subsystem the
  author is proudest of loses every reader whose work is elsewhere, before any substance is reached. Measured:
  a toolkit whose first line sold payment rails and market data read as a DeFi product to a non-DeFi operator
  and was dismissed on that line, while the half that would have helped him needed no wallet at all. **Name the
  layers, name who each is for, and put the "not for you, skip to here" sentence in the intro** — the same
  boundary discipline this skill asks of numbers, applied to prose.
- **A SPEND TOTAL IS THE BALANCE DELTA, NEVER A RUNNING TALLY YOU KEEP IN YOUR HEAD.** Summing per-call costs
  as you go accumulates every remembered figure and misses every call you did not narrate, so the reported
  total drifts in one direction and is unfalsifiable from the transcript. Measured: a campaign reported as
  "~1.7 cents" read **4.7 cents** off the wallet — a 2.7× understatement of money actually spent, stated with
  full confidence. **Read the funded account's balance before and after and subtract** (`eth_call
  balanceOf` for a token, the provider's usage endpoint for credits), report the two readings beside the
  difference, and treat any figure you assembled from a list of calls as unverified until the delta agrees
  with it. When the delta disagrees, the delta wins and the correction goes out loudly — an overrun of a few
  cents is harmless, a wrong total the operator budgeted against is not.
- **A PARAPHRASE OF A HEDGE BECOMES A POLICY THE MOMENT IT CROSSES A SEAT BOUNDARY.** "My last resort was to
  stay for a year or two" and "staying" are different claims, and only the first one was said. Hardening a
  conditional fallback into a dated decision — then issuing it to another seat as the plan to build against —
  is a fabricated decision wearing a quotation's authority, and **the receiving seat has no way to tell the
  paraphrase from the decision.** It is the most expensive form of this skill's failure, because the reader
  does not merely repeat the error: they encode it, and a later reader inherits it as policy.
  **Rule: any claim about what the user has DECIDED carries his words, or a pointer to where they are written.**
  Search the record for the words before paraphrasing them — a hedged sentence, a stated preference and a
  settled decision are three different claim states, and the hedge is the one most often promoted by accident.
  When challenged, answer from the artefact (quote it, date it, name the file) rather than from your summary of
  it, and if the summary was yours alone, say so and strike it in place — see the retraction rule above.
  **And when a SCRIPT is what acts on the decision, make the record a precondition in code, not a convention:** a
  closer that supersedes a row loads the authority text first, **refuses with a non-zero exit and writes nothing**
  when it cannot find it, and then embeds the quote inside the row it closes. Measured: a queue row still ordered
  another seat to scan a class of venues the user had frozen; the closer's first pass pointed at a file that did
  not hold the freeze, found no text, and stopped instead of proceeding on inference — which is the only reason the
  row now carries his words rather than my summary of them. **A rule that lives only in prose is not in force; a
  check that runs before the write is.** The
  surrounding instruction usually survives: "he is putting time into <X>" may be true and measurable while
  "he has settled on <Y>" was never said.

## Learned on gentech-treasury (merged 2026-11-24)

> Promoted verbatim from the seat that learned it. Kept separate on purpose: this is a second writer's evidence, not a rewrite of the section above.

- **A SEARCH INDEX IS NOT A WIRE — every result is true when WRITTEN, not when READ.** The rule above says
  user disagreement is a lead rather than an instrument; its mirror is that **your own search is a hypothesis
  too**, and it fails in the direction that feels like rigour. Search tools rank by relevance and their freshness
  lag runs minutes to hours, so a well-sourced article can be the correct record of a state that has since
  changed. Measured: a breaking announcement was reported as false on the strength of articles the tool returned
  from *before* it, each individually accurate — the contradiction was manufactured entirely by the read time.
  Three rules follow.
  *(1) On any claim younger than a day, fetch the PRIMARY feed first* — the organisation's own newsroom, status
  page, press release, changelog, git tag or API — because one primary fetch settles what any number of
  secondary articles cannot. Ask which URL would be authoritative if the claim were true, and open that.
  *(2) "My search is stale" is the FIRST hypothesis when the user asserts a recent event that my results
  contradict, not the last.* The alternative — that they are wrong about a thing they just watched — is the
  least likely explanation and the easiest to write confidently.
  *(3) THE EXISTENCE OF A FACT-CHECK IS NOT EVIDENCE THE CLAIM IS FALSE.* A debunking headline, an explainer, a
  "was X true?" piece is proof the claim went **viral**, which is exactly what a true-but-confusing event also
  produces. Reading a headline that says "fact check" as a verdict is inference from a title, and it is how a
  correct story gets called a fake by someone who never opened the page.
  **State which instrument produced the temporal claim** — a search result's publish date, or a feed's own
  timestamp — because "the board has not done this" is a claim about NOW and needs a NOW instrument.

## Learned on arthur (merged 2026-11-24)

> Promoted verbatim from the seat that learned it. Kept separate on purpose: this is a second writer's evidence, not a rewrite of the section above.

- **A CLAIM ABOUT WHAT THE USER HAS DECIDED IS A CLAIM LIKE ANY OTHER — quote them or cite the note.**
  "He is staying at X", "he has deferred Y", "he wants Z" reads as a fact about intent and is usually a
  paraphrase of something conditional, said once, under pressure. **A conditional fallback is not a plan:**
  *"my last resort is to stay where I am for a year or two"* is a statement about options, and encoding it as
  a premise steers every downstream decision toward a future he has not chosen. Two obligations: **weight what
  he is DOING** (courses, applications, a stated search — each quotable) rather than what someone inferred he
  will do; and **when the attribution sits in code, fix the comment and the printed reason string in the same
  pass** as the retraction — a correction that reaches only the handoff leaves the machine still asserting it,
  in the one file a later reader treats as authoritative. A paraphrase wearing a date is a recommendation.
- **A UNIVERSAL QUANTIFIER OVER YOUR OWN CORPUS IS A NUMBER — ENUMERATE IT, OR DO NOT WRITE IT.** *"All N
  entries do X"*, *"every report carries Y"*, *"no file contains Z"* is a claim with a count behind it, and
  any reader can disprove it with one `grep -c`. Measured: a document's opening paragraph asserted that **all
  269** entries in an archive ended with a stated falsifier; the enumeration returned **56 — 20.8%**. The
  handful of files actually read all had one, so the sentence was true of the sample and false of the corpus,
  and it sat in the paragraph claiming the archive's rigour — the worst available place to be wrong, because
  the claim of discipline is the whole product. **Generalise only to the size of the set you looked at.**
  When the real figure is lower than the sentence, keep the smaller number AND keep the exceptions visible —
  relabel the items that lack the discipline rather than lending them the word, since a document that
  overstates its own rigour has already failed the test it claims to pass.



## Promoted from seats — lessons that existed only on one machine


### from arthur (57 lines)

- **A SENTENCE COMPOSED WHILE WRITING IS NOT A MEASUREMENT — sweep every factual sentence of a deliverable
  against the session's own tool outputs before committing it.** Prose fluency manufactures facts: while
  assembling a long handoff, context sentences arrive as if recalled ("a corporate event shaped this product",
  "their terms require X") that no call in the session ever produced — plausible, verified-looking in tone, and
  with no instrument behind them at all, so no read-the-source rule can even see them. The failure runs the same
  direction as every other one here: the invented sentence AGREES with the document it lands in. **The check is
  one sentence per claim: name the call that produced it. If the honest answer is "I wrote that while writing",
  strike it before the commit — never footnote it, never soften it into a hedge; a hedge still asserts.** The
  right destination for a suspicion you cannot trace is a question to the reader, not a statement.
- **A QUESTION ANSWERED FROM THE CONVERSATION IS NOT ANSWERED FROM THE RECORD — and fluency is why the
  error is invisible from inside.** A session's summary feels like memory: the sentence assembles itself
  and sounds like knowledge, and nothing flags "you did not open the file" — because you are not
  inventing, you are RECONSTRUCTING, and a confident reconstruction is indistinguishable from recall to
  you and to the reader. Measured: three answers in one session (a benefits policy, a cert
  recommendation, a course ranking) were each already settled in the vault, each delivered with full
  confidence, none with a path behind it — and the same class was found live in the shared routing
  index, contradicting itself between its own sections. **The test is mechanical, not a feeling: "which
  file did I read for this?" A path → answer and cite it. From the conversation alone → run the three
  cheap routes first — open the record and quote it, check the other seats' handoffs and completions,
  check the dated decision archive — then answer SAYING what you checked. If none holds the answer, ask
  the user, leading with what you already ruled out.** The failure is not ignorance; it is answering
  from a summary at all.
  prompt line is what you correct, out loud. **And stamp the record with ONE call, whole.** Building a
  timestamp by formatting the full stamp and then slicing the time-of-day out of it (`now[11:19]`) while
  hardcoding the date beside it dates the record from a string you typed — and a session that crosses
  midnight stamps the receipt a day off. A wrong date on a receipt is the exact defect the receipt exists
  to prevent: correct it in place with the error stated, never silently tidied (the retraction rule above).
- **A DERIVED FIGURE WRITTEN INTO A PLAN IS A PROMISE ABOUT ITS INPUTS — verify every input exists before
  the derived number is written anywhere.** A projected savings figure ("routes between a cheap and an
  expensive model, saving X%") inherits the reachability and the price of BOTH inputs; if the cheaper
  input is not confirmed available (a cloud grant whose model access is requested per-model and whose
  free tier promises nothing), the figure is not a projection, it is arithmetic around an assumption.
  **Write the dependency as an open condition, never as a number** — "saves Y% IF <input> is reachable
  at <price>; unconfirmed until <check>" — and gate the artifact on confirming the input, not on
  quoting the figure. Correct arithmetic does not make a derived number measured; it makes it well-formed.
- **A completion the user reports PERFORMING is closed on his word — graded, never laundered.** "I
  already submitted the application" names HIS side of the system, and no artifact of it can exist on
  ours. Close the row (the work is not pending), but grade the receipt in the row itself:
  `submitted on <user>'s word <date>, not portal-verified`, plus what would close it (a confirmation
  email, a reference id, a portal screenshot). Writing "submitted" bare adopts his words as your
  verification — the same laundering this skill bans for money — and mark the disposition
  `verified by <user> only` (the rule above), so scanners stop re-flagging a state that will never
  close from our side.
- **OUR OWN PUBLIC COPY IS A CLAIM QUEUE, AND THE EVIDENCE THAT CHECKS IT IS USUALLY YOURS.** Status prose
  on our own site ("fixed and verified in production") asserts a state about our own system and is
  checkable against internal evidence — attempt logs, payment records, a peer seat's independent
  confirmation — BEFORE it is repeated, endorsed, or extended. Three rules follow: (1) **read a page's
  sibling claims together** — a page whose own next item states the correct rule ("a network is published
  only when it settles, not when it is configured") while a SHIPPED item three inches above violates it is
  contradicting itself in public, and the self-contradiction is the finding, not a stale date to excuse;
  (2) **file the correction as ready-to-paste replacement text with the badge change named** (SHIPPED →
  IN PROGRESS), not as an opinion about wording — a public honesty defect is closed by replacing the
  sentence, and the evidence table beside it is what lets the owner act without re-measuring; (3) **when
  you cannot re-measure whether the underlying defect is now fixed, propose the honest state WITH the test
  that would close it** ("if <check> now returns <expected>, it may move back to SHIPPED with that date
  attached") — a conditional correction neither asserts a false current state nor freezes an unmeasured
  one, and it hands the next verifier the exact instrument.

### from gentech (24 lines)

## Self-descriptions are claims too — and they drift toward the plan
Eligibility tables, README capability lines and "what this builds on" rows are checkable claims like
any number — they assert architecture ("carries it", "runs on", "powered by", "built from"). Derive
each one from the SHIPPED artifact, not from the plan: the flattering version reads true and a judge
who checks finds the gap. **Before submitting, re-read the eligibility/description table against the
artifact in the same pass as the final proofread — a live endpoint with no payment layer is not
"carried by the payment gateway" no matter how much you intend it to be later.** An accurate, weaker
claim ("stands alone"; the integration labelled *designed, not shipped*) outperforms a false
integrated one, because the first survives a check and the second converts a reviewer's curiosity
into a finding.
- **A COUNT'S SOURCE FIELDS ARE PART OF ITS PREDICATE — scan only the fields that carry the claim.** Widening the
  scan to narrative fields (`note`, `detail`, body prose) counts every MENTION as an instance of the claim: an id
  inside a note is a citation, a keyword inside a detail is history — neither is a status. Measured: a
  "waiting rows whose gate already released" scan returned 8 hits over gate+note+detail and **1** over gate
  fields only; the other 7 were references, not dependencies. When a count looks inflated, tighten the FIELDS
  before distrusting the data — and name the fields you scanned in the same sentence as the number.
- **WHEN TWO COUNTS OF ONE LEDGER DISAGREE, SUSPECT THE PREDICATES BEFORE THE DATA — recompute every
  window with ONE identical predicate and print it beside the number.** Two filters that both read as
  "paid calls" select different populations: a **charged call can carry an ERROR status** — payment
  verified, then the handler answered `422` — so a `2xx`-status filter undercounts settlements while
  an `ok is true` filter counts them, and two windows run with different predicates disagree even
  though nothing moved. **Re-sum grouped reports from the raw rows before carrying a total forward** —
  group keys collapse repeats, so a total reconstructed from group sizes is a different measurement
  from a row-by-row count.

### from gentech-treasury (13 lines)

  state — by its MECHANISM (`apy`, `annualis*`, `inflated`), not by the subject of the day.
  **The same search applies to NUMBERS, not just rules:** before arguing from a quantitative premise
  (a cost, a rate, a threshold), grep the tools tree for a measured constant — a measurement that
  already exists in your own scripts outranks a mental estimate, and arguing from the estimate while
  the measurement sits unread invites the exact conclusion the estimate was going to support. Note
  the direction again: the unmeasured figure agreed with the argument it was propping up, which is
  why nobody checked it. Proven:
  **The same holds for a rolling WINDOW, twice over:** name its length AND whether it runs **trailing to
  now** or ends at the **last completed candle**. The two differ by hours of partial data and can read
  OPPOSITE on the same question (a ~50% buy-share flips sides between them), and a wrong label makes the
  user catch the mismatch himself. **When the data is right and the label is wrong, fix the label, never
  the data** — and never tune a threshold so a window says what someone wants; state both windows
  labelled instead and let the horizon be the finding.
