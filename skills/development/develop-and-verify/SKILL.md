---
name: develop-and-verify
description: "Use when building, fixing, or changing ANY code or asset — and whenever you find a bug while working. The Jr/Sr default (DeepSeek V4 writes, Kimi K2.7-code audits), the fix-it-don't-ask rule for bugs found in scope, and the silent-wrongness checklist. Fleet standard, <the user> 2026-09-21."
version: 3.0.0
author: gentech
tags: [build, audit, workflow, jr-sr, bug-discovery, silent-wrongness, fleet-standard]
---

# Develop & Verify — Consolidated Pipeline

## Media Pre-Publish Verification (Video/Audio/Images) — added Aug 31, 2026

**<the user>'s directive:** "make sure everything is being verified before we put it out for the final" — applies to animated/demo videos, narrated content, thumbnails, and any media shipped publicly (hackathon judges, YouTube, X). Same DONE-means-verified bar as code.

### Frame-level encoding audit (caught live: em-dash mojibake in 0G demo v1)
Every rendered frame/card gets a vision-model readback BEFORE video assembly:
- [ ] **Mojibake scan** — vision_analyze each rendered frame asking for ANY special characters, mojibake (â€", â€™, Ã©), tofu boxes (□), or U+FFFD. Em dashes, smart quotes, and arrows (→) are the repeat offenders.
- [ ] **Pure-ASCII rule for rendered text** — generated HTML/SVG frames MUST declare <meta charset="utf-8"> AND use ASCII-only copy (hyphens not em dashes, '>' not →). The demo runbook rule now applies to video frames.
- [ ] **Font-glyph check** — verify the rendering font actually contains every glyph used (DejaVu covers →, most terminal fonts do NOT).

### Fact/number verification against live sources (claims in frames)
- [ ] Every number rendered in the video is re-checked against the LIVE source in the same session (not memory): chain IDs, balances, prices, versions, amounts.
- [ ] Every claim ("4/4 tests pass", "TEE-verified") is traceable to a real captured artifact (log file, API response) stored alongside the project.

### Audio verification
- [ ] Duration check with ffprobe (>3s, matches intended length ±10%).
- [ ] Voice = intended voice (correct voice_id used), no truncation of the final sentence.
- [ ] Cloned voices: segments ≤35s, model eleven_multilingual_v2 (see elevenlabs-voice-generation skill).

### Assembly verification
- [ ] Final render watched end-to-end (or ffprobe duration == expected sum of cards).
- [ ] Audio/video lengths reconciled (-shortest artifacts checked — no abrupt cut).
- [ ] File delivered to ALL required surfaces: repo (raw 200 verified), vault commit, chat MEDIA delivery.
- [ ] Prior-version cleanup: superseded files removed or explicitly marked deprecated in README/repo.

### Pipeline placement
Media builds run the same 5 phases: PLAN (storyboard + fact list w/ sources) → BUILD (render frames/audio) → **REVIEW (vision-audit every frame + audio check — the AUDIT gate is where mojibake gets caught)** → FINISH (assemble, mux) → VERIFY (numbers re-checked live, raw URL 200, file sizes match).

## Core Pattern — Three Tiers

| Phase | Model | Provider | Cost | What |
|-------|-------|----------|------|------|
| **DEV (Jr)** | **the FREE model on the `nous` rail** — `meituan/longcat-2.5:free` (<the user>, 2026-11-25: *"we'll treat the free model we use as the Jr by default"*) | `nous` | **$0** | Draft code, mechanical work, classify/extract/rewrite |
| **AUDIT (Sr)** | **resolved at call time from the ladder** | **the OTHER rail** (resolved at call time) | ~$0-2/M out | Code tracing, bug hunting, security, architecture review |
| **BIG BOY** | Kimi K3 | either rail | ~$15/M out | Architecture decisions, security audits, design reviews, full-codebase analysis |

**Jr-by-default, measured before it was adopted.** Four free models were probed with two live completions each on
2026-11-25: `meituan/longcat-2.5:free` (17 tokens for a one-word reply — cheapest), `tencent/hy4-flash:free` (42),
and `stepfun/step-3.7-flash:free` **which returned HTTP 400 twice and was rejected**. The alias we had been
pointing at for months, `upstage/solar-mini4:free`, also returns **HTTP 400** — a configured fallback that had
never worked. **Prove the tier before you assign work to it.**

**Two tasks are deliberately NOT Jr, and the reason is a failure, not a preference:**

- **`compression`** writes the summary a future session reads *instead of* the transcript. A small model that
  compresses badly destroys context for every later turn — the saving buys amnesia.
- **`vision`** needs an image-capable model; none of the free set is proven for images.

Both stay on the capable aux model (`glm-5.3-flash`). **Everything mechanical — approval classifier, triage
specifier, curator, session search, skills hub, MCP, web extract, background review — runs free on all four seats.**

**DUAL-RAIL ROUTING (<the user>, Sep 21 2026 — this is the rule):**

> *"We need to be able to switch between providers depending on our situation. Last night we were
> using opencode-go but as soon as Ollama Cloud is back, we are back to our original and no longer
> using our fallback. So this rule needs to go for both providers that we use, so that when we
> switch between the two it just works."*

We run on **two rails, and we switch between them by circumstance** — not by editing docs:

| Rail | Role | Notes |
|------|------|-------|
| `ollama-cloud` | **primary / original** | the default. When it is healthy, we are here. |
| `opencode-go` | **fallback** | used while ollama-cloud is capped/degraded. NOT retired. |

**The auditor is ALWAYS resolved at call time on the rail the worker is NOT using.** That is what
makes verification genuinely cross-provider. Never hardcode the auditor to one provider — a
hardcoded rail is exactly the bug fixed on Sep 21 (see below).

### ⚠️ INTENT is the constant; MODEL NAMES are the variable (<the user>, 2026-10-31)

> *"As models get upgraded or they launch new models, there are models that get deprecated, or
> maybe the provider just has a limited-time thing. So we can't have a definitive model — but
> **we always provide intent, and that's our basis for the audit, and that's how we choose the
> model based on the intent.**"*

**A hardcoded ladder of model names is a guess about the future, and it rots.** Models are added,
renamed, quietly retired, or put behind a limited-time allowance. Any list we write in a skill
file is **wrong within a quarter** and gives no signal when it goes wrong — it just starts
silently picking a worse auditor, or a dead one.

**Intent does not rot.** *"Find what would make this print a confident wrong answer"* is a valid
instruction on every model that will ever exist. So:

**1 · WRITE THE INTENT FIRST — it is the audit, not a preamble to it.** The intent is
**one question + the number that answers it** (§The AUDIT INTENT below). No number, no audit.
The prompt is *evidence + intent*; the model is a substitutable executor of that intent.

**2 · CHOOSE THE MODEL *BY* THE INTENT, not by a name list.** Ask what the intent demands:
does it need long-context source reading, deep reasoning, cheap volume, or a specific modality?
Then pick the strongest **currently-offered** model that satisfies it. **The requirement is
derived at call time; only the requirement is durable.**

**3 · DISCOVER THE CANDIDATES FROM THE RAIL AT CALL TIME** — never from this file. Ask the
endpoint what it offers (`GET /v1/models`) and choose from *that* answer. A model named in a
doc is a hint about tier, not a fact about availability.

**4 · RANK BY CAPABILITY TIER, NOT BY PRODUCT NAME.** Tier is the durable property: *frontier
reasoner · strong code model · cheap worker flash*. A new frontier model should slot into the
ladder automatically, without an edit here. This is why the resolver's ladder is a *tier
preference with named examples*, not a canon.

**5 · FALL THROUGH ON FAILURE, AND SAY WHICH MODEL ANSWERED.** Timeout, 0-char response, or
HTTP error → try the next. **Record the model that produced the audit in the report** — an
audit whose provenance is unrecorded cannot be re-run or trusted later.

### STAFFING — an employee is a SEAT, not a model name (<the user>, 2026-12-31)

**An employee is a SEAT with an intent and an honest roster.** Three seats, **each resolving its
model at call time** from what the rail actually offers:

| seat | what it does | chosen for |
|---|---|---|
| **WRITER** | drafts | phrasing, instruction-following |
| **READER** | reads cold for what the draft cannot support | skepticism, reasoning |
| **AUDITOR** | reads code for what it would get wrong | code tracing, bug hunting |

**The roster is not the rule.** *"Kimi is the reviewer"* rots in a quarter — that is the exact trap
this skill warns about (*a hardcoded ladder of model names is a guess about the future*). **What we
keep is the seat, not the name.** Today that seat may be one model; the day a better reader is
offered, we swap it and **the report says which one read.**

**Prefer a different PROVIDER over a different model** — cross-model on one rail is still one
household, and same-provider must never be reported as cross-provider.

**Always name who sat in the seat** in the report — a verdict whose provenance is unrecorded cannot
be re-run or trusted later.

**The cost rule, said out loud:** hire by seat when the work is worth it, and say when you did not.

### When a second provider does not exist — SEARCH THE SAME PROVIDER (<the user>, 2026-10-31)

**A single rail is a real constraint, not permission to skip the audit.** When only one provider
key exists on the host, the rule is:

> **Exhaust the same-provider Sr ladder before declaring a downgrade.** *"Different provider" is
> the ideal, not the only bar.*

**Same-provider-but-different-model is a genuine verification step** — it removes the
**shared-model** blind spot even though the shared-rail blind spot remains. Declaring that
honestly is strictly better than refusing to audit.

**The ladder, strongest first** (`kimi-k3.1-pro` → `kimi-k3` → **`glm-5.3`** →
**`kimi-k2.7-code`** → `qwen3.8-max` → `grok-4.7`). `glm-5.3` and `kimi-k2.7-code` are the
named same-provider alternatives — `kimi-k2.7-code` is the fleet's established Sr auditor,
`glm-5.3` is a different model family and therefore a genuinely independent read.

**Two requirements, or the search is theatre:**

1. **SHOW THE LADDER AND ITS VERDICT** — every candidate printed with why it was or was not
   chosen (`CHOSEN` / `available (fallback)` / `not offered` / `excluded — worker tier`).
   The difference between *"we could not find one"* and *"we did not look"* is the printout.
2. **STILL DECLARE THE DOWNGRADE.** Same-provider must never be reported as cross-provider.
   Say **"cross-model on one rail"**, and name the missing key. An undeclared same-rail auditor
   called *"cross-provider (strongest available)"* is the Sep 21 false green verbatim.

**Never let "only one rail" silently escalate to "no audit".** If the ladder is truly empty,
say `UNRESOLVED`, exit non-zero, and label the work **unaudited** — that is a known state.

**Resolve it, never assume it:**
```bash
python3 ~/.hermes/profiles/gentech/scripts/audit-model-resolve.py            # worker -> auditor
python3 ~/.hermes/profiles/gentech/scripts/audit-model-resolve.py --explain  # full candidate table
python3 ~/.hermes/profiles/gentech/scripts/audit-model-resolve.py --selftest # prove BOTH rails work
```
It reads the **active provider from the profile's own config.yaml**, picks the best auditor
against it, and **declares the downgrade when it cannot get a different provider**. If nothing is
available it exits non-zero — so no caller can claim a verified result on nothing.

> **⚠️ BUG FIXED Sep 21 2026 — the auditor rail was silently single-rail.** The resolver read
> `^provider:` **anchored at column 0**, but our configs nest the key under `model:` indented two
> spaces. The regex **never matched** and the function fell through to a **hardcoded default of
> `opencode-go`**. While we ran on opencode-go it was *coincidentally right*, so nothing looked
> wrong. The moment we switched back to ollama-cloud it was **wrong**: it believed the worker was
> opencode-go, excluded opencode-go from the candidates as if it were the worker's own rail, and
> then labelled a **same-rail auditor** as *"cross-provider + cross-model (strongest available)."*
> A false green in the one place whose entire job is to not produce false greens. Fixed to parse
> the YAML properly; now correct on **both** rails with no edit when we switch, guarded by
> `--selftest`. Related: the config is not the only column-0-anchored reader we have had — prefer
> a real parser over a regex for nested keys.

**Provider status history:** GLM-5.3-flash via **Z.AI is DEAD** (`1113 Insufficient balance`) —
**do NOT route to it or name it as the auditor.** Ollama Cloud previously hit a weekly cap (429,
resets weekly) — that cap is why the fallback rail exists and must keep working.

**Rule of thumb:** Start with Flash. If it fails or output is wrong, retry on K2.7. Only reach for K3 when the answer is worth $15. <the user>'s directive (Jul 27, 2026).

## Modular Build Strategy

Build every component as a **pluggable module** — not a monolithic project. This lets us enter multiple hackathons without rebuilding from scratch.

**Core principle:** Each piece (x402 gateway, ERC-8004 identity, AgentEscrow, Agent Credit Score) is a standalone module. To enter a new hackathon, we swap the settlement layer (Arc, Solana, Base) and keep the agent logic. Config changes, not rewrites.

**Proven pattern (Jul 2026):**
- Arc Programmable Money Hackathon: x402 contracts deploy to Arc with config change + new deploy script. Agent logic unchanged.
- XPRIZE ($50K Circle Prize): Same stack, add Gemini API call + Google Cloud product. No rebuild.
- Future hackathons: Same modules, new chain config. Days, not weeks.

**Hackathon qualification shortcut:** When <the user> asks "do we need to build something or do we already have it?" — the answer is usually "we have it, just needs a config change." Our existing live infrastructure (x402 gateway, ERC-8004, AgentEscrow, Agent Credit Score) qualifies directly for agentic payments / agent economy hackathons. Don't plan a new build unless the specific track requires it.

## Big Brother Audits — Model Strategy

You don't need every model to be the best. You need a **cheap coder + a powerful auditor**.

| Pattern | Coder | Auditor | Cost vs using auditor for everything |
|---------|-------|---------|--------------------------------------|
| **Current** | DeepSeek V4 Flash (Jr) | Kimi K2.7-code (Sr) | Both free on Ollama Cloud |
| **Local fallback** | Nemo Tron 12B (free) | K3 (BlockRun — $3/M in, $15/M out) | ~90% cheaper than K3 for everything |
| **Emergency** | Mistral 7B (free) | Claude Opus (pay-per-call via Gata $20/mo) | ~95% cheaper than Opus for everything |

The auditor doesn't run every call — it spot-checks the important ones. The **AUDIT phase** in the build pipeline is where the expensive model goes. The **DEV phase** uses the cheap model for the bulk of the work.

For audits that need a frontier model (Opus 4.8, GPT-5):
- Use **blockrun_chat mode="coding"** or mode="powerful" for one-off reviews
- Use **Gata Starter ($20/mo)** as a fallback if OpenCode Go is down — gives access to Opus 4.8, GPT-5, Gemini 2.5 Pro with automatic failover

**Total infrastructure:** ~$62/mo ($20 Ollama Cloud Pro + $42 VPS) — OpenCode Go retired, Hermes portal (Nous) is the free fallback

## Fast-Track Rule

When <the user> provides a clear task list from prior context (status report, build queue, green-lit design doc), skip brainstorming. Jump straight to plan or build. **Karpathy gates still apply.**

## Build Pipeline (5 Phases)

**PLAN** (bite-sized tasks with testable success criteria, not "make it work") → **BUILD** (failing test first, then the minimal code; touch only what you must) → **REVIEW** (the senior reader hunts what the author cannot see) → **FINISH** → **VERIFY** (mandatory, in that order — a successful command is not a successful task).

**★ THE TEST STAPLE (<the user>, 2027-01-01): a build is not done until the whole thing runs end to end, start to finish — and if that run fails, it re-enters this pipeline rather than being patched in place.** *"anything we build we need to test to make sure it runs properly or it works from start to finish … and if it doesn't, we run develop-and-verify."* A build that was only compiled, or only exercised on its happy path, is **not built**.

**Full checklist — all five phases, the Karpathy gates, the specific audit checks that catch real bugs (error-detail leakage, log injection, and the rest), and the restart/scratch-instance rule — lives in `references/build-pipeline.md`, read on demand.**

## Pre-Publish Audit Checklist

Run through **Kimi K2.7-code** (Ollama Cloud) before pushing to public repos:

### 1. Hardcoded Secrets
- [ ] Any hardcoded API keys, tokens, or passwords?
- [ ] Any wallet addresses (0x...) that shouldn't be there?
- [ ] Any personal names, emails, usernames?
- [ ] Any absolute paths (/root/, /home/, /Users/)?

### 2. Security
- [ ] API keys read from env vars, not hardcoded?
- [ ] Error messages sanitized (no raw exception leak)?
- [ ] Input validation present (regex, bounds, charset)?
- [ ] Startup failure if required config missing?

### 3. Code Quality
- [ ] Syntax errors checked?
- [ ] Proper HTTP client management (shared, not per-call)?
- [ ] Resources cleaned up in `finally` blocks?
- [ ] Unused imports removed?
- [ ] Type annotations complete?

### 4. Open-Source Readiness
- [ ] LICENSE file present (MIT)?
- [ ] README with install + config instructions?
- [ ] `.gitignore` excludes `__pycache__`, `.env`, `.venv/`?
- [ ] `.env.example` with placeholder values (no real secrets)?

## Anti-Temptation Rules

1. **No building beyond the plan** — If it's not in the plan, it doesn't get built
2. **Build easy to hard** — Quick wins first, they build momentum
3. **No optimizing before it works** — Make it work, then make it fast
4. **No refactoring without tests** — If there's no test, you can't refactor
5. **No skipping audit** — Every build gets a **Sr** pass (Kimi K2.7-code) before moving on
6. **No "just one more feature"** — Scope creep kills submissions
7. **No silent assumptions** — State what you're assuming in the log and keep going
   > The trailing "or ask" was removed on <the user>'s directive (Sep 21, 2026). It sat there as
   > written permission to stop, and it produced ask-creep: 50 questions where the answer was
   > already obvious. An assumption is not a question.
8. **No drive-by improvements** — Touch only what you must
9. **No declaring done without proof** — Verify persistence before stopping

## Sr IS A TOOL, NOT A HABIT — it gates anything said to a stranger (<the user>, 2026-12-03)

> *"we should be using the develop and verify method with a lot of our processes… and maybe we should use it for our
> github cron jobs whether we're answering people or we're helping fix developer issues so that way we have our senior
> model always taking a look at what our junior is doing."*

**The call is one command, from any script or cron:**

```bash
python3 ~/.hermes/profiles/gentech/scripts/sr_review.py --code FILE     # silent wrongness
python3 ~/.hermes/profiles/gentech/scripts/sr_review.py --prose FILE    # a draft a stranger will read
cat draft.md | python3 …/sr_review.py --prose /dev/stdin
# exit 0 PASS · 1 CAUTION · 2 BLOCKING · 3 UNAUDITED (never a pass)
```

**It resolves the auditor at call time from `audit-model-resolve.py` and PRINTS the downgrade when auditor and writer
share a rail** — cross-model is not cross-provider, and a gate that hides that is flattering its caller.

### When it is mandatory

1. **Any code that ships** — a PR, a deployed route, a script a cron depends on.
2. **Any prose a stranger reads under our name** — a GitHub reply, an issue comment, a PR description, a spec review.
   **This is the case that produced the rule:** a draft passed the fact-proofreader and still overstated what we
   measured; Sr returned **BLOCKING** on an 800-byte draft with six unsupported claims, including two counts that did
   not reconcile.
3. **Every GitHub-facing cron** — the stuck-developer scanner now calls `--prose` on each CANDIDATE REPLY it prints, so
   the senior read happens on the DRAFT, not on our reputation.

### The two modes ask different questions, and that is why both exist

| mode | the question Sr is asked |
|---|---|
| `--code` | *what would make this print a CONFIDENT WRONG ANSWER?* — swallowed exceptions, empty-vs-unknown, the refusing direction, a comment promising what the code does not do |
| `--prose` | *what here is NOT SUPPORTED BY EVIDENCE IN THE DRAFT ITSELF?* — a number with no source, a claim about another project, a promise we cannot keep |

### What it cost the day it was written — the cost is the argument

**A verifier passed five of its author's own tests. Sr cold-read it and found five defects: a `SERVFAIL` reported as
`absent`, swallowed CNAME errors, a signature labelled `invalid` when unverified, a malformed file accepted, and a
comment promising a behaviour the code did not implement. A second pass found five more** — redirects followed
despite a "MUST NOT follow" comment, a multi-label public suffix walked as if it were a name, a 5xx with a stale
header trusted as a live 402, an oversized file parsed on its prefix, and `Status: null` read as "no record".
**Every one was in an ERROR PATH. The tests were green because the happy path was the only path tested.**
**The author cannot find that class: they check the code against what they meant.**

### Calling it honestly

- **Report the verdict in whatever you send.** *"Sr: CAUTION, two defects, both fixed"* is a credential. Silence reads
  as "checked and clean" when the truth may be "nobody looked".
- **`UNAUDITED` is a result.** Exit 3 means the ladder failed — say it, do not round it up to a pass.
- **Do not run Sr on everything.** It costs a frontier call. Gate what ships and what speaks; skip throwaway probes,
  and say you skipped them.
### Running Sr repeatedly does NOT converge on a complex file — and the loop itself becomes the risk

**Measured 2026-12-03, on one 420-line verifier: fifteen passes. 21 defects. Two PASSes. Every finding real.**

```
pass 1-5   16 defects   genuine, all in error paths, all invisible to the author's own tests
pass 6     PASS         ← the version that was shipped and reported
pass 7-15  9 MORE       found AFTER the pass I had already treated as final
```

**Why it does not converge: each fix adds a branch, and a branch is a new error path.** **Sr reads capable code and
finds something true every time — it is not "finding more because there is more", it is finding more because there is
now MORE SURFACE.** **A long fix loop on a complex file is a productivity trap disguised as diligence: the seventh
revision of a script is safer than the fifth and worse than the first rewrite.**

**The rule that stops it:**

1. **Two PASSes on different code is not convergence — a PASS on the SAME bytes after a fix round is.** **The signal to
   stop is a PASS whose SHA-256 matches the file you are about to ship, not a PASS followed by a fix.**
2. **Past three rounds, STOP PATCHING AND REWRITE.** **If round four is fixing a defect that round two's fix created,
   the design is the defect.** **Say so, rewrite the branch, and re-review that branch alone.**
3. **Say how many rounds it took, every time.** *"PASS on round six"* and *"PASS"* are different claims; the first one
   tells the next reader that five earlier versions were wrong.
4. **A reviewer that never passes is not proof the code is bad — check ITS failure mode too.** **One of these rounds was
   the auditor writing 25,876 chars of line-numbering and never reaching a verdict; another was 160 chars and no
   conclusion.** **`UNAUDITED` and `BLOCKING` are different results and must never be added together.**
5. **Bound the loop before you start:** decide the round at which you rewrite or ship-with-a-known-defect, and write
   that decision down before round three. **An unbounded review loop on a cost-bearing auditor is how a two-hour task
   becomes a night.**

**The honest read on that file: the first rewrite would have beaten the fifteenth revision.** **The defects are real and
worth fixing — but the loop found them at a cost that a better first structure would not have charged.**

### `--focus` — name where THIS CLASS of code lies, before the senior reads it

**<the user>, 2026-12-03: *"the senior needs to know what it's looking for… It should look for where the junior is weakest,
cover the blind spots, before looking over the work."***

```bash
python3 scripts/sr_review.py --code FILE --focus money|dns|cron|daemon|prose
```

**An unknown profile exits 3 — never a silent fall back to the generic list**, because a review that asked for the money
blind spots and got the general list has not done what it was asked.

**Measured on ONE deliberately weak polling loop, same model, same file:**

| | findings |
|---|---|
| **no focus** | 2 — a blanket `except` returning `""`, and empty-vs-failed-read |
| **`--focus daemon`** | 3 — the same two **plus wall-clock elapsed time that a clock adjustment breaks, and a PID file whose mere content is trusted as liveness without checking the process** |

**The two generic classes were already found by the default intent. The profile added the two defects that ONLY a
person who knows what daemons break would think to ask about.** **That is the whole value of the profile: it is not a
longer checklist, it is a DIFFERENT one.**

**Profiles live in the tool, written once by class, never retyped per call and never invented at review time.**

### The record: every review writes to `10-Labs/reviews/`

**Full rule in `references/review-record.md` (11,289 chars), read on demand.** **One file per artifact named by its SHA-256, an append-only `LEDGER.md`, the reviewer writes the verdict and the author may only append a `## Response`.** **Repeat a class three times and it earns a `--focus` profile — that is how the pair gets faster.**


### ⚠️ The same defect wearing an allowlist: an exemption with no expiry

The stale-`READY`-file version above is one shape. The other is an **out-of-service allowlist**: a
monitor that holds a dict of "known-down, do not alert" entries.

**Measured:** a backend-liveness job ran every four hours for a night and reported `silent — empty
output` on every run. It was **correct every time**. Three routes were down, and all three were in
its `OUT_OF_SERVICE` dict, written months-to-days earlier with the reason *"router not started"*.
The router had never been started at all — a service that was never started is a hole, not a
decision.

**The rule:**

> **Every allowlist entry MUST carry an OWNER and an EXPIRY. Past its expiry it alerts like any
> other fault.** A permanent exemption is a blindfold with a written note.

**Why it fails silently:** the list only grows. Each addition is locally reasonable ("we know about
that one, stop nagging"), and the aggregate is a monitor that cannot report the exact class of
outage it was built for. **A keyword match is not a fact** — the entry says "not started", and
nobody re-reads whether not-started was ever true or ever meant to be permanent.

**Two mechanical checks that catch it:**

1. **Diff the excuse list against the live failure set.** For every entry, ask *when was this
   written, by whom, and what would have to be true to remove it?* No answer → delete the entry and
   let it alert.
2. **Ask what the entry SUPPRESSES, not what it declares.** An entry naming three routes suppresses
   three routes forever; if one of them is load-bearing, the monitor has been off for that service
   since the day the line was typed.

**Corollary — "down, advertised, excused" is not a state.** For each failing component the only
outcomes are **RESTORE · REBUILD · REMOVE**. A component that is dead, still advertised, and
carries a written excuse is the configuration version of the false-value family.

## ⚠️ INVESTIGATE THE ROADBLOCK — a blocker is a lead, not just an obstacle (<the user>, 2026-11-01)

**The rule above covers bugs found in scope. This is the sibling rule for what you CANNOT fix.** A roadblock lies outside the work you were sent to do — a missing permission, a tool that lies, a rail that returns nothing. **The instinct to route around it and get back to the task throws away the most valuable finding available.** Investigate it in parallel, while you are already standing in the failure.

**Full rule, the measured cases where a roadblock led to a bigger find, and the reporting shape: `references/roadblock-investigation.md`, read on demand.**

## The Permanent-Fix Rule — fix the CLASS, not the instance (<the user>, Sep 23 2026)

> *"Whenever we're fixing something, we want to look for permanent solutions to the bugs and the problems
> that come up. So instead of fixing something in its temporary, we want to verify that it's a permanent
> solution. That should be how it is going forward — for everybody and all the groups."*

**Fleet-wide. Every seat, every fix.** A fix is not done when the symptom stops; it is done when the defect
**cannot recur** — and you can say **why**.

### The case that produced the rule (Treasury, Jun 30 2026)

A monitor reported the wrong LP shape and a stale price. **Fixing the numbers would have been the temporary
fix, and it would have come back the same day** — because the defect was not the numbers:

- **three** copies of `.lfj-aae-config.json` existed with different data (one correct, **two stale**);
- `HERMES_HOME` resolves differently in cron than in a shell, so scripts silently read a **stale** copy;
- **two** cron jobs wrote the same dashboard JSON, so a correct write was **overwritten seconds later**.

The permanent fix was `lp-monitor-v2.py`: hardcode the one true path, read only from config + live API, and
**delete the shared intermediate file entirely** so there is nothing left to race over. The old jobs were
**removed, not patched.** *"File locks and read-only flags are band-aids; removing the dependency is the
cure."*

### The test — run this before calling ANY fix done

| Temporary (a band-aid) | Permanent (the fix) |
|---|---|
| Corrects the value | Removes the path that produced it |
| Adds a lock / retry / flag around the race | **Removes the shared dependency** so no race exists |
| Patches the one call site reported | Patches the **transform**, then greps for the transform |
| Syncs the copies | **Deletes the stale copies — they ARE the bug** |
| Works in this shell, this context | Works in cron, in a shell, and **after a restart** |
| "Fixed" | "Fixed, **and here is why it cannot recur**" |

**The highest-value move is almost always: delete the duplicate.** A second copy is not a backup when
nobody knows which is authoritative — it is a coin-flip the code takes on every single run.

### Prove it, do not assert it

1. **State the class, not the instance.** *"This was not one wrong number; it was N readers of one file."*
2. **Kill the recurrence path, then search for the shape again** — `grep` the old read, the old path, the
   old helper. A fix one call site short of the end is the normal failure.
3. **Guard it.** Add a regression check to the selftest so the defect fails **loudly** if it returns —
   that is the step that converts "fixed" into "cannot silently recur."
4. **Verify BOTH directions** — it fires when it should, and stays silent when it shouldn't.
5. **Ask what a restart / update / redeploy would undo.** A fix that evaporates on the next deploy (an
   uncommitted live patch, or a vault-only edit while cron runs the *deployed* copy) is temporary no matter
   how correct it looks today.
6. **Say "permanent" only with the reason attached.** "Permanent" is a claim, and an unfalsifiable claim is
   the exact class this pipeline exists to catch. Write *why* it cannot come back — **if you cannot write
   that sentence, you have a temporary fix; label it one.**

**Boundary — what this must NOT be read as.** Permanence is a property of the *fix*, not a licence to
rebuild. Rewriting a working subsystem to make it "more permanent" is scope creep (anti-temptation rule 1).
The only question is *"will this defect return?"* — never *"could this be nicer?"*

## The Jr/Sr Default (fleet directive, Sep 21 2026)

**Every agent, on any build — not a Labs speciality.** Junior produces; senior distrusts. **The author of code is the worst person to audit it** — they check it against what they *meant*, not what they *wrote*.

**What the senior reader is for is SILENT WRONGNESS, not style** — code that passes a linter and a happy-path test and still prints a confident wrong answer. **Full directive, the six bug classes, the workload split and the cost argument: `references/jr-sr-default.md`, read on demand.**

## The AUDIT INTENT — what to look for

**An audit without a stated intent is not an audit, it is a look around.** Before any audit, write down the
**ONE question** it answers and **the number that answers it**. **No number, no audit.**

### The ten failure classes, each with the question that finds it

1. **The EXEMPTION / bypass audit — do this FIRST.** Every bypass is a hole. Ask what feeds it, and whether the
   action it permits can **CREATE the condition that justifies the next one**. *A leak lives in an exemption.*
2. **The TRIGGER audit** — which condition actually fired, not which rule the docs describe. **A category
   present in 100% of runs is a HEADER, not a cause.**
3. **The NECESSITY test** — for any "it does X too much", reconstruct **per event** whether the stated condition
   was met.
4. **The COST decomposition** — mechanism cost vs external change vs income, and **report the RATIO**.
5. **The READER audit** — a sample taken mid-rewrite is a **frame, not a state**; a write is verified by its
   **receipt**, not by a number read afterwards.
6. **The RESERVE / limit audit** — a limit must cover the operation's **full step count**; ask whether the
   guarantee comes from the **ORDER** (provision-then-spend) rather than the **SIZE** of the reserve.
7. **The CONSTANT-vs-MECHANISM test** — did we move a number, or change a mechanism? *A fix that has to be
   re-applied is evidence, not progress.*
8. **The RECORD audit** — does the record carry the values **at the moment of decision**? Is there a writer for
   every reader? Is the published number the number the system acts on?
9. **The BANNER-OVER-A-NO-OP class** — a confident success line over an action that did nothing. **Read the
   POST-STATE, never the banner.**
10. **The FALSE-VALUE family** — a failed or unreadable read printed as a real value, **especially as ZERO**.
    "Unknown" is valid; "zero" is not unless measured.

### The two rules that make it an audit rather than a walk

- **Prove the direction it should REFUSE.** A guard never tested in the direction it blocks is decoration.
- **Re-audit after the fix — round 2 finds the regression round 1 introduced.**

### The order

measure first → **exemption audit** → trigger audit → necessity + cost ratio → readers/record → fix in the
**canonical copy** (never a side copy a sync reverts) → syntax check → sync → **verify the deployed copy by
hash** → **watch one full cycle.**

### The case that produced this (Treasury, 2026-10-04)

A book lost ~$7/day; the question was *"is it the rebalances or the market?"* The answer came from the checklist,
not from opinion:

- **42 re-actions in 24h against a cap of 2 — and 0 of 41 justified by price** (median move **0.19%** against a
  **1.20%** band). The book was in range and earning the whole day.
- **Cause: an exemption.** An idle-capital trigger written `(>25%) OR (>= $10)` fired on **change the loop's own
  last rebuild left in the wallet** — and that trigger **bypassed the churn cap**. Rebuild → change → "idle" →
  rebuild, forever. **The cap was never broken; it was bypassed, so the budget was never consulted.**
- **The fix that did NOT work:** raising the gas floor $1.00 → $1.50 — *a number, not a mechanism* — and the
  same failure returned the same day (class 7, in action).
- **The rule broken while writing the tool meant to enforce it:** the new watcher read a state file from the
  wrong path, failed silently, and printed **`0 re-centers`** on books that ran **31** and **42** (class 10,
  exactly).

## Parallel Subagent Builds

When the build plan has **independent module groups** (e.g., engine + UI), delegate them to parallel subagents. Each subagent gets a self-contained prompt with exact file paths, API contracts, and acceptance criteria.

**When to parallelize:**
- Engine/logic and UI are independent
- Two unrelated features that share no code
- Test suite and implementation can be written simultaneously

**When NOT to parallelize:**
- Module B depends on Module A's internal implementation
- Shared state or configuration between modules
- Subagents would need to coordinate

- `scripts/pdf_text_probe.py` — **prove what a generated PDF literally SAYS**, by reading its own
  text layer with no external tools. *"A PDF renderer prints a success message, and a success
  message is not the document."* Catches two real failures: a render that **never read the input**
  (identical byte count to the previous render is the tell), and prose claims that are **not in the
  shipped file**. Usage: `pdf_text_probe.py FILE.pdf "phrase" [--absent "phrase"]`; exit 0 = every
  assertion held, 1 = failed, 2 = no text layer. **The same discipline as every other check here:
  assert on the artifact, never on the tool's own success message.**

## Prose is an artifact too — proofread what we SEND, not just what we build

**The same Jr/Sr split applies to a message as to a code file: one model drafts, a different model reads it
cold for claims the text cannot support.** A sentence can be perfectly spelled and still be a lie about our own
system, which is why a spellchecker is not the check.

**Run the DETERMINISTIC half first — it is free and a model's opinion is not:** any `0x…`/base58 address that
appears in none of our records · a URL on our own domain answering 000/404/410 · a claimed count compared
against the LIVE source (manifest, a real 402 body) rather than against memory · hedge words (*probably, should
be, we believe, hopefully*), each of which hides an unmeasured claim.

**The three tools (all in `<agent-home>/scripts/`):** `prose-write.py` — writer drafts from a FACT BLOCK, reader
resolved at call time from the audit ladder (never hardcoded) · `proofread.py` — the model-free fact-checker,
`--selftest` proves both directions · `gh_compliance.py` — the façade every GitHub-touching cron imports
(`gh_get` delegating to the one guarded transport, `gh_write` requiring `allow_write=True`, `prose_gate()`).

**Give the writer a FACT BLOCK and forbid anything outside it**, with an explicit `DO NOT CLAIM:` line. Without
one, the writer invents numbers that sound like ours; with one, the worst it can do is word our own measurements
badly.

**The failure every naive check passes is the NON-REPLY** — *"we have not encountered that problem, that is all
I can report"*. True, on-topic, useless, and it costs credibility. Rule: a message whose substance is "we have
not seen this" is a FAIL, not a pass; the writer must emit `NO REPLY` instead.

**Never template one remedy across every draft** — the reply to a schema question then carries the remedy for a
recorder question, which is the exact generic text maintainers filter out. Key the remedy to the specific claim
and say *"no written remedy for this one yet"* when there is none.

**A 0-char model response is `UNRESOLVED`, never a pass.** And a reasoning model may return its thinking in
`reasoning_content` with a clean answer in `content` — read `content` first and label any fallback as a
deliberation transcript.

**Scope the reader's reasoning or it will do the writer's job.** Unscoped, a reasoning proofreader spends its
budget proposing better phrasing and returns style findings; state that it reasons on ONE question only — *does
this draft accurately represent FACTS* — and send its effort level explicitly rather than inheriting the seat's
setting, which is tuned for different work.

**Drafts are ours; sending is the user's.** A tool may write the reply and stamp it `CLEARED` / `DO NOT SEND`;
nothing in the pipeline posts under his name.

**A LEAD SCANNER'S NUMBER IS `CONTACTED`, NOT `FOUND`.** A job that surfaces good candidates and ends at a
notification has a yield of zero however sharp its filter is — measured: nine runs surfaced three real, recent,
almost-comment-less issues from a target field, and not one reply was ever sent. The filter was working; the
pipeline stopped one step short of the only step that counts. **Report found-vs-contacted side by side** (3 found ·
0 answered), and when the gap is total, the fix is not a better filter — it is making the reply one paste away
(draft attached, fact-checked, verdict stated). A scanner that keeps finding and never speaks is spending
attention every day and returning nothing.

Full procedure, verdict/exit mapping, selftest fixtures and the non-reply trap: **`references/prose-proofreading.md`**.

## Scheduled jobs are artifacts too — tier them, do not blanket-harden them

**A cron job shares the failure classes but not the treatment.** The parts of this method that apply depend on
**what the job reads**:

- **Tier A — reads a network or a shared external quota.** Needs an identifying `User-Agent`, a throttle treated as
a **boundary** (`403`/`429` → INCOMPLETE, never a finding, never a retry), and the words to say *"I could not look"*.
- **Tier B — local only, but prints numbers a human acts on.** Needs one rule: a missing input prints
`UNKNOWN`/`NOT RUN`, never `0`.
- **Tier C — local, mechanical, self-verifying** (backup, sync, sweep). **Needs nothing; leave it alone.** A UA
and a throttle guard here are decoration, and 20 acts of theatre dilute the standard until it means nothing.

**Measure the file that actually runs before judging a job** — half of a mature fleet's cron scripts are two-line
wrappers that exec a canonical `.py`, so a grep of the wrapper reports "no network, no UNKNOWN" about the wrapper
and the reader believes it about the job. **And follow imports**: a job calling a shared transport inherits that
transport's `User-Agent`; a per-file grep calls it a gap and manufactures a finding. **Fix the instrument before
accusing the code** — a checker that invents gaps trains its reader to ignore it.

**The class that hides in every monitor: a failed read entering a comparison.** `live = ""` on a fetch failure then
`local != live` reports **DRIFT** — and an `--apply` flag redeploys a page that was never wrong. Keep an
`unverified` bucket and print it as its own column.

**Scope an instrument to the principal that RUNS it — and keep the fleet view as an explicit flag.** A measurement
job that swept every seat and spoke only about whichever one crossed the threshold made all four seats print the
same line about someone else, twice a day, while each seat's own near-threshold value stayed invisible. Resolve the
subject from the runner's own environment (`HERMES_HOME`, else the wrapper's path), keep `--all` for a rollup, and
say which scope was used so a wrong one is visible rather than silent.

**An unattended `--apply` may act only on what it can PROVE wrong; a rule that judges STYLE may only propose.**
Measured: a writer that applied its own "long entry" heuristic archived and cut the one entry holding a live
operational fact — the rule was working exactly as written. Split the rule set: defect rules (wrong subject,
superseded value, a pointer with no fact) may write; judgment rules may only propose. Whatever the split, the
writer archives first, caps how many entries one run may remove, and **compares the post-state against the plan
rather than against its own output** — restoring the original and saying `REFUSED` when they disagree.

**A detector that declines should also LEARN — the refusal is the payload.** A job that surfaces candidates and
ends them at *"no evidence of ours — do not reply"* discards the failure modes we have never paid for. Give it a
companion output that classifies every surfaced item against the **same evidence table** and keeps a durable
register (mode · first seen · times seen · do we have evidence?). Wake a human only on a **new** mode. And when
that companion is built, audit it as an instrument: a record carrying only an ID cannot be classified (printing it
as `UNCLASSIFIED` turns an **absence** into the loudest number of the run), and an accumulating register must
**recompute totals from a dated ledger** rather than `total += n`, or every rerun doubles it.

**When the platform exposes a repair command, the watcher fixes and reports the action — but if the repair is
asynchronous, say "requested, not yet observed" and name the proof.** A request is not a result.

Full tiers, the wrapper/import resolution, the shared-quota ledger, the refusal register and the honest cost of
turning these on: **`references/cron-conformance.md`**.

## Reference Files

- `references/prose-proofreading.md` — Proofreading published prose: deterministic checks, the FACT BLOCK, the non-reply trap, template-remedy drift, cross-model declaration, and the six-case selftest. — Three-way scan pattern for evaluating and contributing to open-source ecosystems. Covers forking workarounds, execution flow, and repos scanned.
- `references/upstream-fix-proof.md` — Proving a fix to someone ELSE's code: toolchain from the manifest, behavioural tests over field assertions, why `[build failed]` is not a red test, root cause as a TYPE rather than a condition, and re-proving your own counter-example.
- `references/pitfalls.md` — **INDEX** for 143 accumulated failure-mode lessons, the ledger behind this skill's silent-wrongness rule. The items live in `references/pitfalls-1.md`, `-2.md` and `-3.md` (**part 3 is the LIVE one — append new lessons there**); the index carries the part list, their counts and digests, and the stated census rule for checking an extraction. **Read on demand.**
- `references/audit-findings-catalog.md` — Real bugs caught by Kimi K2.7 / Claude Opus 4.8 review sessions. CWE-338, CWE-1333, CWE-117, and exception isolation patterns with fixes and provenance.
- `references/scrubbing-secrets-from-history.md` — A credential turned up in a published repo: prove it live-or-dead with one read-only call to the issuer, then scrub the CLASS across every file and commit. The four rewrite defects (sed's first-match; `python -c` dying inside `--tree-filter`; hunting a string an earlier pass already renamed; a cached clone re-measuring the old state), why `git log -S` cannot answer "is it gone", and the report table that keeps "scrubbed" and "rotated" as separate claims.

## Secret & PII preflight — run it BEFORE you claim "verified" (standing rule, 2026-10-17)

**<the user>'s instruction:** *"During our auditing phase or our develop-and-verify phase, we want to make
sure we didn't put any personal information or anything like this here."*

**Match CONTENT, never filenames.** A filename-pattern sweep of **68 repos** reported *"no key material
anywhere."* It was wrong. A **live private key to a funded wallet** sat in a file called
`celo-rail-key` — which matches **no** key-shaped NAME pattern (`private[-_]?key`, `*.key`, `keystore`,
all missed it). A content scan found it on the first attempt.

**Second miss in the same pass:** five `*config*.yaml` backups each assigned a real `HIVE_API_KEY`.
Invisible to a hex test — the value wasn't hex. The credential-ASSIGNMENT test caught all five.

```bash
python3 tools/pii_secret_preflight.py <paths...> --fail-on-find   # exit 1 => do NOT commit/sync/ship
python3 <agent-home>/scripts/publish-preflight.py <paths...>        # fleet-shared gate, selftest-proven
```

**Both run before a publish. They are not alternatives — they fail differently.** `pii_secret_preflight` is
broader (four classes, PII opt-in); `publish-preflight` is tuned so that the shapes we publish *on purpose*
stay silent: a `0x…` contract address, a placeholder, a documented insecure default, a PEM block inside
`tests/`. **Measured 2026-11-25 across 150 public repos: 168 secret-shaped hits, 147 fixtures, and 6 of the
remaining 7 were token CONTRACT ADDRESSES.** A gate that calls those secrets gets skipped, and a skipped gate
is worse than none. `--selftest` proves both directions on every run.

**Every exemption needs a reason, and it lives in `<agent-home>/shared/` — never in `~`.** Each seat has its own
HOME (`~/.hermes/profiles/<seat>/home`), so a per-seat allowlist is invisible to the rest of the fleet and the
same benign shape gets re-litigated seat by seat. An entry with no `reason` is refused at load.

### A prefix is not a status — prove the credential, then remove it

**`sk_live_` versus `sk_test_` names the bucket the issuer put the key in at creation; it does not say whether the
key still authenticates.** Only the issuer answers that, with one read-only call (`GET /v1/balance` → `401` for a
dead Stripe key; a `grant_type=refresh_token` exchange → `invalid_grant` for a dead refresh token). **A 400 that
names a missing field (`client_id`, `tags`) is a payload error, not a verdict** — send the field and retry once
before concluding anything.

**Do the liveness check BEFORE the history rewrite, not after.** A rewrite of a public repo cannot reach anyone who
already cloned, so it is cleanup; rotation is the fix. Scrubbing a dead key is tidying; scrubbing a live one and
calling it fixed is the worse error.

The four rewrite defects that each cost a pass, and the only test that settles "is it gone":
**`references/scrubbing-secrets-from-history.md`**.

**A clone made BEFORE the rewrite must never be pushed — rebuild on a fresh clone and copy the tree.** The push is
refused ("remote contains work you do not have"), and the tempting fixes are both wrong: `--force` republishes the
old ancestry, and a pull-and-merge keeps it as a parent. **What ships is the working TREE; what stays behind is the
history.** So: fresh clone of the scrubbed remote, `cp -a` the prepared tree over it, re-run the gate, commit, push —
then verify the artefact anonymously (`raw.githubusercontent.com/...` → 200 plus a content assertion), because a
local `git log` cannot see what a stranger receives.

Four classes, and **the second is the one that fools people**:

1. **KEY MATERIAL** — PEM blocks, 64-hex appearing with private-key language, **a bare 64-hex alone on a
   short line**, mnemonic wordlist runs.
2. **CREDENTIAL ASSIGNMENTS** — `NAME=value` where NAME is credential-shaped and the value is real.
   **A sha256 in a doc is fine; an ASSIGNMENT is not.** Placeholders (`${…}`, `<REDACTED>`, `xxx`,
   `your_`, `getenv`, `_env$`) are excluded — or the gate cries wolf and gets ignored.
3. **KNOWN TOKEN SHAPES** — `github_pat_`, `gh[pousr]_`, `sk-`, `sk-ant-`, `AIza`, `xox[baprs]-`,
   `AKIA`, JWTs, `sk_live_`.
4. **PERSONAL INFORMATION** — emails, phone numbers, US SSNs, Luhn-valid card numbers.

**Two rules that make it an audit rather than a walk** (same ones as §The two rules that make it an audit):
**a name-pattern sweep is not a content sweep**, and **"I looked and it seemed fine" is not a finding.**
If you report a sweep as clean, state the method — *"filename patterns at HEAD"* is a narrower claim
than *"no key material exists"* and it would have been true where my sweep was false.

### ⚠️ A gate that fires on everything gets ignored — tune it against a KNOWN-CLEAN corpus

The first working version of the preflight reported **6,338 findings on a corpus that held one real
key.** A gate at that volume is not a gate; it is noise that trains people to skip the check — and it
would have **buried the one true finding**. Every rule below was a measured false-positive class, not a
guess, and the tool now carries a **6-case regression suite** (key file → FAIL, mnemonic vector → FAIL,
prose → PASS, sha256-on-its-own-line → PASS, python import block → PASS, clean → PASS):

| rule | false positives | why |
|---|---|---|
| seed-phrase heuristic: *"a BIP-39 word followed by 9+ words"* | **732** | `about` and `able` are BIP-39 words **and** among the commonest words in English. It fired on prose — including the fleet's own docs. |
| same rule, tightened to *"12+ lowercase words, ≤1 function word"* | **459** | `import argparse import csv import json import sys from datetime import date` is twelve lowercase short words with one function word. **Every Python file with an import block fired.** |
| credential name matched any field containing `token`/`seed` | **1,075** | matched `tokenizer` (330), `tokens`, `token0_balance`, `credential_type`, `PARAMS.seed`. Name the fields that *hold* secrets, and deny the ones that merely contain the word. |
| Luhn over any 13–19 digit run | **496** | block numbers, timestamps, JSON numbers. Also require a real card-network IIN prefix and a bounded/separated run. |

**Three lessons worth carrying to every heuristic you build:**

1. **Tune against a corpus you believe is clean, and validate against fixtures you know must fire.**
   Both directions, or you only learn half of what is wrong.
2. **Separate the classes by their failure cost.** Secrets are never acceptable → always fail. **PII in
   a private vault is expected → make it opt-in (`--pii`).** Mixing them is what made the first version
   unusable.
3. **Precision beats recall in a gate.** A missed detection is bad; a gate nobody obeys is worse,
   because it converts "we check" into "we check and then ignore it" — and that is indistinguishable
   from not checking, except that it feels covered.

## Pitfalls

> **The ledger lives in `references/pitfalls.md` — an INDEX since 2026-09-28** — 143 accumulated silent-wrongness lessons, in three part files (`references/pitfalls-1.md`, `-2.md`, `-3.md`; **part 3 is LIVE and takes new lessons**). Read the part you need with `skill_view(name='develop-and-verify', file_path='references/pitfalls-1.md')`, or grep the three. The index carries each part's count, digest and the stated census rule.
> Extracted from this file 2026-09-28 to restore headroom (SKILL.md had reached 103,752 chars against the 100,000-char platform cap, which makes every write refuse), then SPLIT into parts the same evening when the single ledger reached 93,842 chars against the same per-file cap. **The cap is enforced PER FILE, not per directory** — so the parts, not the directory, are what must stay under it.
> **Nothing was deleted — the section moved.**
## A read that stopped early is a FLOOR, never a total — and measure in the unit the limit enforces

Two reporting errors from one family. Both produce a confident, wrong number that nothing in the output flags.

**① A paged or capped read counts as a total.** A sample of a deep collection reports only what fitted.
Measured: an inbox paged to its cap yielded `779` messages in one year, and a query the source itself bounded
(date filter, not enumeration) returned **2,472** for the same period — 32% of the truth, reported as the truth.
**Before reporting any count from a paged source, ask whether the last page carried a continuation token.** If it
did, the number is `>= n`. Prefer the count the source can bound itself over one you truncated, and state which
one you used.

**② The unit you measured is not the unit enforced.** A limit expressed in CHARACTERS refuses writes by
character; a filesystem reports BYTES. Multi-byte glyphs (em dash, section sign) cost 1 char and 2-3 bytes, so a
byte-based headroom figure drifts in the **permissive** direction — it reports room where the enforcement will
refuse, or an alarm where there is none. Measured: two files reported as `-31` and `-75` (over cap) were actually
`+99` and `+13`; the whole remediation that followed was fixing a problem that did not exist.
**Read the constant off the code that ENFORCES it, then measure in that unit.**

**③ A successful write is not a change.** Removing a label, setting a flag, or clearing a field on rows that
already lacked it succeeds and alters nothing. After any bulk mutation, capture the pre-state or re-run the
query the user would run — the API's success means the call was accepted, not that the world moved.

**④ A timestamp compared across zones manufactures a failure that never happened.** A schedule stored
`…T07:35:00-05:00` read against a UTC clock is "19 hours late", and a job that ran on time is reported as broken.
**Convert both sides into the zone the SCHEDULE is defined in before you compare**, and report times to the user in
their own zone rather than the host's — a UTC reading presented as local time is off by the offset every time, and
the reader has no way to catch it. The tell is a gap that is a round number of hours: 4–6 hours of "lateness" is a
clock, not a cron.

## The CANDIDATE-vs-FINDING rule — time it before you name it

**A list of what a thing COULD be is not a finding. If you cannot say which one it IS, the answer is `UNKNOWN`.**

Measured over one investigation (peer-mesh, 2026-10-05/06), where the same finding needed **three** corrections:
a rate that was a snapshot, a trigger hypothesised then falsified, and a cause hypothesised then falsified. **Every
correction came from measuring again; none came from thinking harder.**

The rules that would have prevented all three:

1. **A count is not a rate.** Before writing `%`, check the events' TIMESTAMPS. Five calls that all land inside one
   minute are one event, not 3% — and the count staying flat while the denominator grows is what a fixed cluster
   looks like. *The number was one command away the whole time.*
2. **A correlation is not a cause, and SHARED PATH is not SHARED MECHANISM.** Two anomalies on the same code path
   looked like one bug. Timing the path showed **0.15 s against a 30 s ceiling** — two hundred times under the
   limit the theory blamed. **A limit cannot cause a timeout on a call that finishes in a fraction of it: check the
   LATENCY before blaming the CEILING.**
3. **Falsify your own hypothesis before handing it over.** Adding a deliberately mis-configured input and watching
   it reproduce the exact symptom (including the same record id) is what turned a guess into a finding — and the
   same method is what killed the two guesses that were wrong.

**Corollary for handoffs: report the DISTINCTION, not the tidier story.** *"This is a real correctness bug AND it is
not the explanation for the failure you saw"* is worth more to the next person than a single confident cause that
happens to fit both.
