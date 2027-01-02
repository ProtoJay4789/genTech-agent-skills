---
name: public-repo-lifecycle
description: "Use when publishing to or pruning a public GitHub repo."
category: git
version: 1.0.0
author: Gentech
license: MIT
tags: [github, publishing, deletion, forks, compliance, resume]
---

# Public Repo Lifecycle — what may go out, what may come down

## When to Use
- A repo is about to get a **remote** — anything published is a public claim.
- A repo is being curated as a **portfolio / resume surface** a stranger will land on.
- Large repos or **forks are being pruned** from a bloated account.
- You are **mirroring content into a visible account** and deciding which copy is canonical.

For the API-rate-limit and account-flagging rules that also apply here, see
`agent-kit/github-account-compliance`.

## Before a remote exists — MEASURE, then create it
A repo is measured *before* it gets a remote, because everything published is a claim on a public page.
- **A NAME MATCH IS NOT A PROJECT MATCH — read the repo's file tree before you push into it.** Pushing a
  local directory into `owner/<same-name>` because the names agree is how one project overwrites another.
  Measured: a vault folder and an existing repo shared a name, and the repo was **Rust** (`Cargo.toml`,
  `src/`) while the folder was **Python** (`server.py`, deploy scripts) — two different products, one
  filename. **`GET /repos/{owner}/{repo}/contents/` first and compare the shape** (language, top-level
  entries, presence of *your* entry point). If it differs, create a new name; never "push over" — a force
  push is the only way this ends well and it never is.
- **Decide the audience before the first push: public if another builder could use it, private if it only
  makes sense with our keys.** The two benefits are separable and do not need to ship together — a private
  repo already buys the thing that matters most (**a second copy with history**, instead of a service
  living only in a synced note folder), while the reputation half can wait for one read-through. Publish
  when a stranger could clone it and run it; that means a README and a working demo, because **published
  is not findable** and a bare public repo is worse than a private one.
- **Size**, **count of binary/media files**, and **secret-shaped filenames** — in that order.
- **Scan the CONTENT of anything template-named, not just the name.** A file called something like a
  password-gate template is usually inert, but the check is cheap and the failure is unbounded.
- **Use the shared gate before any publish — do not write a new scanner.**
  `<agent-home>/scripts/publish-preflight.py <paths>` · ten secret classes + opt-in `--pii` · `--selftest` proves
  **both directions** (four classes must fire, five benign shapes must stay silent) · allowlist at
  `<agent-home>/shared/publish-preflight-allow.json` — **shared, never `~`**, because each seat has its own HOME and
  a per-seat list is invisible to the fleet; **every entry must carry a `reason`** or it is refused at load.
  It scans what git would publish (`git ls-files`), so a staged deletion does not crash it and an untracked
  scratch file is not counted.
  **Tune it so the shapes you publish ON PURPOSE stay silent** — a `0x…` contract address, a placeholder, a
  documented insecure default, a PEM literal inside `tests/`, a scanner's own regex. Measured across 150 public
  repos: 168 secret-shaped hits, 147 fixtures, and **six of the remaining seven were token CONTRACT ADDRESSES.**
  A gate that calls those secrets gets switched off, and a switched-off gate protects nothing.
- **Exclude build artifacts** (`__pycache__`, `*.pyc`, editor droppings) rather than committing them.
- A file excluded from the working tree is still **in history** if it was ever committed — removing it
  later requires a rewrite, so the decision belongs before the first push.

### Allowlist granularity — the gate matches the TOKEN, so a fixture needs a PATH allowance

When the gate fires on something safe, the fix is an allowlist entry **with a reason** — and the granularity of
that entry decides whether the gate survives:

- **An entry matches the TOKEN, not the line.** Writing a pattern that describes the surrounding code (the
  variable name, the list it sits in) matches nothing and leaves the finding exactly where it was. Match what the
  scanner captured.
- **A TOKEN-level allowance for a generic shape blinds the gate everywhere.** Allowing the bare PEM header to
  silence one test fixture also silences every real private key in the tree — the fixture is then safe and the
  key is not. **When the collision is fixture-vs-real, allow by PATH**: one relative path fragment for the file
  that legitimately contains a detector pattern, with the reason recorded. A path rule cannot spread.
- **A test fixture that contains the detector's own patterns is the normal case, not an exception** — a scanner's
  self-test lists the strings it must catch, written as concatenations. Say so in the README rather than deleting
  the test to satisfy the gate.
- **Re-run a NEGATIVE CONTROL after every allowance change:** plant a real PEM (or a real `sk_live_`) outside the
  allowlisted path and confirm the gate still fails. A gate that passes everything after you touch it has been
  disarmed, and nothing in its output says so.

### Verify a published path by LISTING the tree, never by guessing the URL

**A 404 from a URL you constructed proves nothing about the repo.** A preserved body is renamed on purpose (a
`SKILL.md` inside `references/` re-indexes as a live skill), so the obvious path is the wrong path and the check
reports a failure that does not exist. Enumerate instead:

```bash
curl -s "https://api.github.com/repos/$R/git/trees/<branch>?recursive=1" | grep -o '"path": "[^"]*"'
# then grep that list for the name you are looking for
```

The same rule in reverse: a spot-check that PASSES (200, plausible size) is not a count. Report the tree's own
`truncated` flag and file/skill counts alongside the spots you opened.

## Writing to a repo you do not own outright — read the permissions first

**`GET /repos/{owner}/{repo}` carries a `permissions` object. Read it before planning any content write,** because
every failure below disguises itself as something else:

- **`push: false` makes a write fail as `404 Not Found`** — the same body a missing path returns. Nothing in the
  response says "no permission", so the natural reading is "wrong filename" and you hunt a file that is right there.
  The content read (`GET .../contents/x`) succeeding while the write 404s is the tell: **read works, write is refused.**
- **Archiving needs `permissions.admin`, and the refusal is also a `404`.** Measured: `PATCH {"archived": true}`
  answered `404 Not Found` on a repo the current token could `GET` (push yes, admin no) while the account that owned
  it archived the same repo on the first call. **Read `admin` out of the `permissions` object before concluding the
  repo is missing**, and switch tokens by OWNER when a fleet holds more than one — a near-identical repo under
  `Org-Named-With-Dash` and `OrgName` is a different account, not a typo.
- **Fork → commit on the fork → open the PR** is the pull-only path, and it is the honest one: it leaves the merge
  with the owner. `POST /repos/{owner}/{repo}/forks`, wait for the fork to populate, `PUT` onto the fork's branch,
  then `POST /repos/{owner}/{repo}/pulls` with `head: "<you>:<branch>"`.
- **The default branch is not always `main`.** Pass `default_branch` from the repo payload, never a remembered
  `main`: a write aimed at a `master` repo returns **`Branch main not found`**, which reads like a permissions
  error and is not one.
- **Verify the PR's DIFF, not the create response.** A `201` proves a PR object exists; `Accept:
  application/vnd.github.v3.diff` on `/pulls/{n}` proves what it changes. One line changed should read as one
  line changed.

### After scrubbing a secret from a committed file, prove it two ways

Fetch the file back and assert **zero matches of the key's shape** (`0x[0-9a-fA-F]{64}` for an EVM key) — a
re-read, not a glance at the commit response. **And confirm the warning survived:** if the edit removed the
`never fund <address>` note along with the value, you deleted the only thing standing between a reader and funding
a burned address. Replacing the line with a placeholder plus the warning is the shape that works.

Say both facts in the report: **gone from the branch head**, and **still in history** — the scrub is hygiene, the
rotation is the fix.

**After a rewrite, the clone you were working in is no longer a publish path.** Its HEAD is clean and its ancestry
is not, so the next content push is rejected as non-fast-forward — and `--force` or `pull --rebase` both put the
pre-scrub history back on the wire. **Publish the TREE onto a fresh clone of the scrubbed branch:** clone, assert
its HEAD is the rewrite commit, copy the prepared tree in, re-run the gate, commit, push. Recipe:
`references/secret-history-removal.md` §5.

## Which account is canonical — measure `owner.type` before you promise a URL

**A repo whose owner name reads like an organisation is not one.** `GET /users/{owner}` returns `type`:
`Organization` or `User`. A `User` has no teams, no roles, no audit log, and **you cannot be invited into it
by anyone who is not already that person** — so "fix the permissions in Settings" is advice you cannot act on.

- **Read `permissions` on BOTH candidates and pick the account you can write to.** Measured: two accounts held
  copies of the same library; the org-looking one answered `push: false` while the personal one answered
  `push: true`. The advertised repo was the one nobody could maintain.
- **`GET /orgs/{name}/members` returning `404` is the tell** that the account is a User, not a permissions gap.
- **A second personal account dressed as an org is worse than an honest personal account**, because every
  future reader (including you in three months) spends a measurement cycle discovering what the name implied and
  the account is not. **Say the trade in the report**: the org-shaped name goes away, and in exchange the repo
  we advertise is the repo we can push to.
- **Create the canonical copy BEFORE you write the content**, then `permissions.push == true` on the new repo is
  a measurement taken before the work — not after it. Verifying after the commit means discovering there is
  nowhere to push with the commit already built.
- **History carries.** `git fetch --unshallow` before the first push to a new home, so provenance survives the
  move. A one-commit "new" repo loses the record that the work has been maintained for months.

## Publishing a SUBSET of a library

When the repo is a library and only part of it may go public, the split is a decision with a written test, not
a keyword filter.

**A test applied to a DESCRIPTION is not applied to anything.** The same library, filtered by *"ship unless the
skill's own description names something of ours"*, shipped **339 of 369** — because descriptions are sanitised for
the very audience a publisher is thinking about, so almost nothing trips. Worse, it withheld the most reusable
items (`build-queue`, `agent-tool-distribution`) while releasing the ones that exist only for our own venues.
**Apply the test to the PATHS — a named allowlist, or whole directories — never to prose about the paths.** And
when a filter returns a suspiciously large keep-list, treat the count as evidence against the filter, not as
evidence that the library is nearly clean.

**Publish UMBRELLAS, not a flat dump — the reader's clone is the product.** A library where dozens of entries are
siblings of one idea arrives at a stranger as a tree they cannot navigate, and it re-creates the problem the
publisher has. Merge like-minded entries into one skill with `references/<topic>.md` per sub-area (the pattern
already proven on the biggest entries in this fleet), then publish the umbrella and the files under it. Before the
push, prove nothing was dropped: **grep each absorbed skill's first heading somewhere in the new tree** — a merge
that silently loses an entry is indistinguishable, from outside, from a deliberate removal. Two other shapes that
survive the merge: the umbrella's own `SKILL.md` stays small (the detail lives in references), and the repo's
README names what is deliberately withheld instead of leaving the gap unexplained.

- **State the test in one sentence and reuse it for every borderline file.** Ours: *does it need our
  infrastructure, our wallets, or our people?* A test a reader can apply is what stops the next pass from
  re-litigating each skill.
- **Withholding something ALREADY public is a REMOVAL.** The publish list and the withhold list are computed
  against different baselines: a path in the repo but not on the keep list is a delete, and a delete is
  irreversible-looking to anyone who installed it. **Name the paths, name the commit where they remain
  recoverable, and offer to restore any of them** — that is the difference between a curation and a disappearance.
- **A typo'd published path is a RENAME, not a delete.** Deleting the misspelled directory without adding the
  correct one silently shrinks the public library by one. Check every orphan against the live tree by
  *similarity*, not by exact name, before removing it.
- **Classify by category, then spot-check the exceptions inside a private category** — one generic skill often
  sits in a category you are withholding wholesale, and one internal skill sits in a category you are
  publishing. Publish/withhold at directory level, then override file by file.
- **Decide twice, in two places, and the run will disagree with the announcement.** Measured: a category was
  announced as publishing, then withheld by a list in the publish script; only checking the published tree
  against the stated expectation caught it. **Verify against the EXPECTATION you told the user, not against
  the script's own log.**

### Publishing a GENERATED subset of a private brain — allowlist, never a scrub

**The tempting shape is a copy with the personal material deleted. It cannot work**, for two independent
reasons:

- **A denylist cannot prove a negative.** Deleting everything a filter catches answers only *"nothing I
  thought to look for is in here."* Measured over a ~7k-file vault, a travel/address classifier flagged
  ~720 files because the routing doc names a city and every runbook mentions a flight — **wrong in both
  directions**, so the copy is either useless or not actually safe.
- **A copy drifts.** Two trees within a week, and the public one is the stale one nobody trusts.

**Build it as a one-directional GENERATED publication from a small allowlist** — default private, a file
ships because a human named it, the remote is regenerated rather than hand-edited.

Three gates, each proved in **both** directions before the first render:

1. **Path gate.** Every allowlisted path must resolve *inside* the root (reject `../` and symlink
   escapes), match an allowed extension, and clear a veto list of directory/name fragments (secrets,
   backups, keys, `.env`, tokens). Prove it refuses a traversal path as well as accepting a good one.
2. **Secret gate, whole-build refusal.** A hit on ANY file refuses the ENTIRE build, not just that file.
   *A publication of 39 clean files and 1 leak is a leak.*
3. **Human read — a LIST, not a gate.** Print every personally-identifying or judgement-carrying line
   with file and line number, and let it block nothing. A tool that claims to make that judgement is
   lying, and the next reader believes the lie.

**Test the secret patterns against CLEAN text, not only against planted secrets.** A card-shaped pattern
`\b(?:\d[ -]*?){13,16}\b` matched a date range and a chat id and refused two clean files. Narrow to the
real shapes (16 contiguous digits, `4-4-4-4`, `4-6-5`) and keep a fixture containing BOTH planted
positives and known-clean negatives. **A gate that cries wolf gets switched off, and a switched-off gate
protects nothing.**

**Replace people with ROLES, not blanks.** In a published method doc, name collaborators
`orchestrator-1`, `orchestrator-2`…. The document still reads as a working system and carries no one's
identity; a doc full of `<omitted>` is broken for the reader and still leaks the shape of what was there.

**Never render into a live repo on the first run.** Render to a scratch tree, have the human read the
handful of lines that actually need a decision, then create the remote.

Gate implementation, fixtures and the review-pass output shape:
`references/generated-publication-from-private.md`.

### Keeping the published copy honest after the first push

A public library drifts from the live one silently, because nothing links them. The check, the withhold-list
semantics and the cron wrapper that stays silent when in sync: `references/published-vs-live-drift.md`.

## Branch patchwork across an account

**Survey before touching: list every repo, then its branches.** Two classes, and only one is yours.

- **Duplicate `main` + `master` on a repo we own is a defect, and the stale one is not always the non-default.**
  Measured: `master` carried 58 directories at this month's commit while `main` carried **2 directories from
  five months earlier**. Visitors land on the default branch and see the right tree — but every `main` URL, every
  copy-pasted install command and every cached link serves the relic. **Pick the trunk by commit date AND tree
  size, not by name, then document the choice in the README and point the old branch at it.**
- **Fork and PR branches are not yours to tidy.** A fork's branches belong to upstream pull requests; pruning
  them breaks open PRs and makes us bad citizens. **The rule: fix repos we own, leave forks alone** — and say
  which repos you classified as forks so the next audit does not re-open it.
- **A default branch from over a year ago is the loudest signal** that the real work lives on a feature branch.
  Read the branch dates, not the names.

## Publishing an INTERNAL SYSTEM as a portfolio repo

A repo that packages something already running is a different artefact from a library release: the code is not
the claim, **the shape of the work is**. Build it so a stranger can grade the engineering in ninety seconds.

- **Publish under the person, not the org, and credit the org in the README.** A CV points at a human profile;
an employer evaluates the candidate, and a company page is a company. State the decision rather than leaving the
account choice implicit, and put "built while operating <org>" in the second paragraph so the work is attributed
without being filed under a business.
- **The README opens with the problem, never with the stack.** One paragraph naming the failure the system exists
to prevent, then the architecture image, then the table of what each component answers. A reader who meets the
service list first cannot tell whether the author had a reason for any of it.
- **Name the author in the file.** A portfolio repo with no named author is a code dump; one line saying who built
it and under what circumstances is what converts a repo into evidence.
- **Grade it against the five things a reviewer actually checks:** did it cost money and was cost considered · are
permissions locked · is there monitoring and logging · can the author explain each decision · **is there a written
record of what broke**. The last one is the scarcest and the easiest to supply from real work — link the incident
notes rather than summarising them.
- **Ship a "what I would do next" section that names your own defects.** The next interview question is *what is
wrong with it*, and a stated gap beats a discovered one. If the alarm watches a metric nothing publishes, or the
monitor reports through the channel it monitors, write it down and say which defect class it belongs to.
- **Label an unexercised artefact honestly.** An IaC module that validates but has never been applied is
**"validated, not applied"** — a hypothesis about the provider, not a fact about it — and saying so is stronger
than a screenshot of a console the author cannot open. Never imply a deploy that did not happen.
- **Choose the licence by audience, then name a person in the copyright line.** For a small tool read by hiring
managers, the short permissive licence everyone has already read is right; a long patent-grant licence buys
protection this artefact does not need and reads as corporate overhead. Do not pick a licence on the author's
behalf if the copyright holder is ambiguous between them and their company — ask, then write it.
- **Run the stranger test before announcing it: clone to a cold directory and execute the entry point.**
`git clone <url> /tmp/<name> && cd /tmp/<name> && <entrypoint>` — plus confirm the README's image and any linked
asset resolve from the clone. A repo that works in the authoring tree and not from a fresh clone fails exactly
the reader this artefact exists for, and nothing in `git push` reports it.
- **Leak-scan the staged tree as a stranger would read it**, then verify visibility logged out — both already
covered above; a portfolio repo is public by definition, so the scan is not optional here.

## Publishing rules (a public repo is a claim)
- **A dead link is worse than no link.** Every advertised URL should be tested: a README that says "Live"
  beside a 404 is the first thing a reviewer checks, and it invalidates the rest of the page. If a
  discovery endpoint, demo or listing is gone, remove the line — do not leave it aspirational.
- **THE FIRST LINE DECIDES WHO KEEPS READING — lead with the layer your reader needs, then name who should stop.**
  A dev tool's README that opens with its most exotic capability reads as a product for that one audience, and every
  other reader bounces before reaching the parts that would have helped them. Measured: a kit whose first line sold
  payment rails and market data was read as a DeFi project — so a recipient with no DeFi work never saw the memory,
  handoff and maintenance material underneath, which was the useful half for them. The fix is structural, not tonal:
  **state the layers up front in a small table (what it is · who it is for · what it needs), mark which layer is
  optional and what it requires (wallet, chain, API key), and write one sentence telling the wrong reader to stop
  reading.** "Skip the rest if this isn't your job" converts a confusing product into a filter — and it is the
  cheapest way to make a broad tool land with a narrow reader.
- **A HAND-TYPED COUNT DRIFTS — PUBLISH THE POINTER, NOT THE NUMBER.** A count in a public README
  describes an artifact that changes on a different schedule from the sentence describing it, so the
  sentence is true on the day it is written and quietly false afterwards, with nothing in the file to
  signal that it moved. Measured across three surfaces in one pass: an org profile advertising a skills
  repo as "175 skills" whose tree held **7**; a kit README claiming "12 chains" against a manifest
  advertising **6 settlement rails**; a site badge saying 16 against **9** served. **Each had been true
  once** — which is why none was caught by whoever wrote it, and why a reader who checks one stops
  trusting the rest of the page.
  The durable form is a claim the reader can RESOLVE against the source — *"the repo is authoritative"*,
  *"see the live manifest"* — plus, where a number is genuinely wanted, the one measured today with its
  as-of. **When one count conflates reach with capability (12 chains readable vs 6 rails settleable),
  split it into two claims** rather than publishing the flattering one. And when you fix one number,
  grep the same file for every other: they drifted together, because one hand maintained them together.
- **Never publish a personal address as a project address.** A personal wallet published as "the project
  wallet" links every personal on-chain action to the org, permanently. Keep operational/treasury
  addresses only.
- **A PAYOUT ADDRESS IN A PUBLISHED FILE IS A DEFAULT, AND A DEFAULT ROUTES MONEY.** An address written
  into a README table, a skill file or an example config is read by an installer as *the thing to use* — it
  cannot tell "the vendor's collection address" from "replace this before running". Then a payment path that
  runs without configuration sends a stranger's funds to whoever wrote the file. That is wrong in every
  direction, including the author's: it makes your address a trap.
  **Three rules, in order:** (1) **scan the whole tree for the address SHAPE**, not the file a reviewer
  happened to quote — an address family (`[1-9A-HJ-NP-Za-km-z]{32,44}` base58, `0x[a-fA-F0-9]{40}`) will
  appear in the most-copied table as well as the doc that explains it, and a one-file fix leaves the table;
  (2) **delete it rather than parameterising it, unless the variable is actually read** — documenting
  `PAY_TO` in a repo whose code reads nothing produces a second defect (a claim with no reader) in place of
  the first; verify with a grep for the variable across the source, and if nothing consumes it, say *"no
  address ships here and nothing reads one"* instead; (3) **verify on the BRANCH through the contents API**
  (`GET /contents/<path>?ref=<branch>`), because `raw.githubusercontent.com` **lags the commit** — a reviewer
  reading the old text is reporting a clock difference, not a failed fix, and both sides can be right.
  Distinguish a real address from a benign shape match: a token mint, a program id or an explorer example is
  not a payout target — classify the hit before you claim it is one.
- **Commit as a person, not a robot.** A history signed by tooling accounts is the automated-account
  shape that gets accounts flagged. Author commits under the human identity.
- **Don't advertise a link the reader cannot open.** Measure public visibility logged out; an owner's view
  of their own repo proves nothing about what a stranger sees.
- **When you mirror content into a visible account, make the visible copy canonical** and rewrite every
  install path, badge and clone URL to that account in the same pass. Half-rewritten paths across two
  accounts is the exact fragmentation that makes a working product look broken.

## Publishing a repo AS A HANDOFF to someone else

A repo built so another person can clone it and read it is a different job from a portfolio. The
question stops being "does this flatter us" and becomes **"does anything in here belong to someone who
is not the recipient?"**

- **The test is OWNERSHIP, not keywords.** A term-scrub — replacing the names you remember with
  `<omitted>` — is not a content audit. Measured: a package went public after a scrub, and the finding
  that mattered came from a second pass that asked, file by file, *whose is this* — it surfaced an
  account registry and Steam IDs belonging to a **different household** inside a skill everyone assumed
  was generic. Nothing about the filenames said so; they read as ordinary notes.
- **Enumerate by path, then open every file and classify it.** Files carrying other people's identifiers
  (account registries, hardware IDs, addresses, household details) are exactly the ones a scrub misses,
  because the scrub searches for what its author remembers rather than for what the recipient is not.
- **Ship the recipient's material written for them — not your copy with holes punched in it.** A skill
  full of `<omitted>` breaks the first time the recipient's agent follows it: it will run a command
  against a path that was never theirs. **A short clean rewrite beats nine placeholdered files** — and
  when the source files were your own internal procedures in the first place, the rewrite is the only
  honest option.
- **A private repo link is not a delivery.** GitHub answers **404, not 403**, to anyone without access,
  so a link sent to a non-collaborator looks like a deleted repository and the user reports *"your link
  is broken."* Either add the collaborator (and verify the invite actually landed) or send an archive
  file that needs no account. Say which one you did — "I sent the link" is not the same claim as "they
  can open it."
- **A temporary-public repo still has to survive being indexed.** "We'll delete it tonight" does not
  un-copy what a crawler already took, and a delete-from-head leaves the bytes in history. **If the
  content is personal, strip it before the flip, not after.**

## Pruning — the decisive test is AUTHORSHIP, not similarity
Fork cleanup is the cheapest large win on a bloated account and it is **irreversible**. A fork can hold
commits no upstream has ever seen, so "it looks like a copy" is not proof of anything.

**Order of tests, each catching what the previous one misses:**
1. **Default-branch divergence from the parent.** Zero is necessary and *not sufficient*.
2. **Branch names against the parent's refs** — a branch that exists only in the fork carries our work.
3. **Every ref's SHA against the parent's** — *over-reports*: a branch that is merely **behind** the parent
   also differs from its current tip, so a clean fork can look like it has hundreds of "own" refs.
4. **Authorship across ALL refs** (log every ref, filter for our commit identities). **This is the only
   decisive test** — it is what stops the deletion of a genuine unmerged fix.

Commands, the PR-survival check, and the export-before-delete recipe: `references/fork-deletion-safety.md`.

Creating a repo and importing a directory into it **without `gh` and without a local `git` clone** — the
seed-then-blob sequence, and the secret check that follows: `references/empty-repo-bulk-push.md`.

**Pace the deletions.** A burst of deletes is the same traffic shape that gets an account flagged, so
remove a few, verify each one landed (delete succeeds, then a readback confirms it is gone), and only then
continue. A delete that returned success but left the repo readable is a false receipt.

## Withdrawing OUR OWN open PRs on third-party repos — read the AUTHOR, then the repo, then the comments

An unmerged PR parked on a dormant repo is an idle notification with our name on it: nobody will merge it,
but every event surface keeps it alive. Withdrawing a batch is routine hygiene — in this order of checks,
each one catching what the previous misses:

1. **Read `pr.user.login` BEFORE choosing credentials — a PR belongs to the account that authored it, not
   to the repo it points at.** The repo is third-party, so no owner-name rule picks the token; the token
   that can comment or close is the author's. **A `404` on a PR you can see in the account's own open-PR
   list is not a missing PR — it is the wrong token.** Measured: the same PR list 404'd on every call from
   one token and answered on the other's first call — a full round trip spent re-checking a filename that
   was never wrong.
2. **Measure the REPO's dormancy (`pushed_at`), not the PR's age.** An old PR on a live repo is a live
   offer someone may still review; a recent PR on a repo silent for a season is not. Dormancy is the
   property that makes withdrawal safe, and it is one API read.
3. **Read the PR's comments and classify the ENGAGEMENT before closing.** A maintainer reply — or any
   human question — means the offer is alive: stop and check. CI and review bots (lint bots, summariser
   bots) and our own bump comments look exactly like interest in the event list and are noise. **Count
   humans, not events.**
4. **Close with a courteous comment naming the reason** — repo dormant, offer expired, no objection to
   the maintainers — *then* `PATCH {"state":"closed"}`, **then read the PR back and assert
   `state == "closed"`**. The PATCH response is a receipt for the request; the readback is the receipt
   for the state.
5. **Re-count the account's open PRs after the batch** and report before → after. A sweep whose total
   does not move closed nothing; a total that moved by the wrong number is hiding a failed PATCH (or a
   truncated repo slug that 404'd) inside a loop that looked successful.

## ⚠️ Exposure found on a repo that is ALREADY public

**Different problem from publishing, and it has its own order. The trigger is usually a red X on some
unrelated CI job** — you open the repo to fix the workflow and find the contents are the emergency.

**Rule: when a failure sends you into a repo, audit what the repo IS before fixing the job.** A
failing `deploy-pages` job is a symptom that the repo was never meant to be a website; the finding
that matters may be sitting in the file tree. The failing job costs nothing to leave broken for a day.

### Containment order

```
0  SETTLE whether the value is still ALIVE   → one read-only call to the issuer (401 / invalid_grant = already dead)
1  ENUMERATE the whole tree anonymously   → the attacker's view, no token
2  FILTER by suspicious path patterns    → .env, secret, credential, token, .key, .pem, wallet, seed
3  CONFIRM by fetching each anonymously  → 200 + key-shaped content = live exposure
4  DELETE from the branch head           → verify each returns 404 on a CACHE-BUSTED anonymous GET
5  FLIP visibility                       → private, verify anonymous 404
6  CHECK HISTORY                         → a head delete is not a removal
7  REWRITE the history, then prove it     → every commit's tree, and the anonymous URL
8  ROTATE                                → every value that was in those files
```

**Step 0 comes first because it changes the whole report.** A prefix tells you which key space issued a value; only
the issuer tells you whether it still works. `sk_live_` on a key that answers **401** is a clean-up; the same prefix
on a key that answers **200** is an incident with a stopwatch. **Measure before you say the word "leak".**
History rewriting is a separate job with its own five traps — first-match-per-line substitution, a `python -c`
payload the tree-filter's own shell destroys, a pattern aimed at a string your previous pass already renamed,
`git log -S` counting count-changes instead of contents, and a cached clone that re-measures pre-fix state.
Recipe and verification loop: `references/secret-history-removal.md`.

**Do steps 1–3 before saying the word "leak" out loud, and do step 4 before debating whether it is
one.** A file that returns `200` with no credential to anyone who asks is not a risk assessment, it is
a fact.

```bash
# enumerate as a stranger
curl -s "https://api.github.com/repos/$R/git/trees/main?recursive=1" | grep -o '"path": "[^"]*"'

# confirm one finding, cache-busted — raw.githubusercontent serves stale content
curl -s -H 'Cache-Control: no-cache' "https://raw.githubusercontent.com/$R/main/$P?cb=$(date +%s)" \
  -w '\n%{http_code}'
```

### Deleting from the head is not deleting

**`GET /repos/{r}/commits?path=<file>` answers whether the content is still recoverable.** It almost
always is. Say both facts in the same report — *gone from `main`* and *still in history* — because a
reader who hears only the first believes the exposure is closed.

```bash
curl -s "https://api.github.com/repos/$R/commits?path=HQ/config/api-key.env&per_page=5"
# non-empty → the bytes are still resolvable from a commit SHA
```

**Flipping private is the fastest real containment** (it takes one PATCH, and it also stops the
crawlers) — but it is containment, not remediation. **The only true close is rotating every value,
because a public window means the content was already copied; "we deleted it" is a claim about a
branch head.**

### A repo that mirrors something private needs a decision, not a cleanup

**If enumeration finds a working copy of an internal tree — handoffs, agent config, project strategy —
the repo's *purpose* is the finding.** Ask whether it should be public at all before curating its
contents. Cleaning one file out of a mirror leaves the mirror.

**And judge the exposure by content, never by name.** Credential-shaped filenames are the easy hits;
the dangerous ones read like ordinary notes. Fetch and inspect rather than trusting the path.

### Flipping private has DOWNSTREAM READERS — repoint them in the same pass

**Before the `PATCH private:true`, grep every surface that prints the repo's URL: the vault, the site,
CVs, DM templates, application tables.** A private repo answers **404 to a stranger**, so every
*"portfolio: <url>"* line silently becomes a dead link — and some of those documents have already
left your hands (a CV, a submitted form, a DM), where you cannot fix them.

- Measured: flipping a repo that held a vault mirror was the correct call, and it 404'd its Pages URL —
  while **three job documents still told employers to visit it**. The flip was right; leaving the
  references was the defect. Grep first, repoint in the same pass, and say what was repointed.
- **Repoint to a surface that resolves without an account** — a public org page, a live API's
  `/openapi.json`, a demo — not to another private repo (see *"a private repo link is not a delivery"*).
- **The Pages API may refuse: `422 Deactivating GitHub pages for this repository is not allowed`.**
  Flipping visibility closes Pages by consequence, so that is the reliable containment when the Pages
  endpoint says no — do not spend the session arguing with it.
- **Verify as a stranger, then re-grep:** repo API 404 · `raw.githubusercontent` 404 · the site 404 ·
  and zero live occurrences of the old URL left in the docs you searched.

### Report the containment, not the story

Give the user: what was readable, how many, the verification method, what is now closed, and **what is
still open** (history, rotation, the repo's existence). **Do not print the secret values** — a report
that quotes the key has re-created the exposure in a new place, including chat logs and backups.

## Deleting a repo outright — archive first, then prove both 404s

A delete is irreversible and the user often names one repo while a dead initiative owns **two**.

1. **Inventory before anything: list the tree and keep the SOURCE, not the build.** Fetch every blob whose path is
   not vendored or generated (`lib/`, `node_modules/`, `out/`, `cache/`, `dist/`) into a folder outside the repo, and
   write a short `README-ARCHIVE.md` naming why it was deleted, what was kept, and anything that must never be used
   again (a burned address, a dead deploy target). **A contracts repo can be 900 files of which 24 are yours** —
   archiving the vendored tree makes the archive unreadable and pointless.
2. **Verify the archive before the delete, by count and by the files that matter** — not by "the copy succeeded".
3. **`DELETE /repos/{owner}/{repo}` returns `204`; then read back twice** — the API path and the public URL, both
   `404`. A delete that returned success is a receipt for the request, not for the absence.
4. **Enumerate siblings of the same dead initiative and say which you removed.** Measured: the repo named was one of
   two carrying the same abandoned hackathon (one pushed that week, one silent for months); deleting the named one
   and *reporting the sibling by name without touching it* was the right scope, and the user then confirmed it.
   **Deleting more than you were asked is not thoroughness** — it is an unrecoverable action on something the user
   never decided.
5. **A delete breaks INBOUND links, and nothing tells you — so check them in the same session.** The repo's own
   404 is expected; the damage is the pages that still advertise it. Measured: the org profile README linked a
   deleted repo, and the front page carried a dead project link for hours until a scheduled link check flagged it.
   **Search every surface that names repos** (org profile `profile/README.md`, docs, listings, CV/portfolio files,
   DM templates) for the repo slug, remove or repoint each hit, then **run the link checker** rather than trusting
   the edit — it reads the live page, not your copy of it.

## Pitfalls
- **Deleting on `ahead_by == 0` alone.** It misses author-named branches entirely — the failure is silent
  and the work is unrecoverable.
- **Treating a fork's own ref list as proof of unique work.** See test 3: being behind manufactures the
  same signal as being ahead.
- **Publishing before measuring.** A remote makes the content live; a secret in the first commit is in
  history forever.
- **Judging public visibility from an authenticated call.** Owner-visible ≠ publicly visible.
- **Treating a repo's NAME as its role.** A name that reads like an org is not one until `owner.type` says so;
  a fork you remember creating may now be the canonical copy. Measure the object, then describe it.
- **Publishing a directory because an earlier sync published everything it could see.** An auto-sync sets the
  baseline, not the policy — every path it pushed is a decision that defaults to *public* until someone
  reverses it visibly.

## Learned on gentech (merged 2026-11-24)

> Promoted verbatim from the seat that learned it. Kept separate on purpose: this is a second writer's evidence, not a rewrite of the section above.

## Three or more published copies — the drift check is unreadable until ONE is canonical
**Two copies is a canonicality question; three is a naming mess, and a drift checker aimed at one of them
reports findings that cannot be acted on.** Measured: the same skill library was published under three owners
with different ages and counts (314 / 174 / 176 entries against 369 live), overlapping descriptions, and no
fork relationship between any pair. The drift job watched the 314 copy and correctly reported 14 missing + 58
stale — while a reader had no way to tell whether "missing" meant *not yet published* or *published in a
different repo*.
- **Before acting on any drift report, ask how many copies of the artifact exist and which one the checker
  names.** Print the repo + count in the report itself; a drift verdict without its target is a rumour.
- **Pick ONE canonical copy and make the others a pointer**, not a rival: archive the duplicates with a README
  that names the live one. Three live copies guarantee that whichever one a stranger finds is stale.
- **Rank candidates by what actually helps a reader** — the furthest-ahead count, plus `permissions.push ==
  true` for the account that will maintain it — and say the trade out loud when the best-populated copy lives on
  a personal account while the org-shaped one cannot be pushed to.
- **A change to the source library must include its publish step, or the drift returns forever.** Publishing is
  part of the change: if the edit lands in the working copy and not in the canonical repo, the next check reports
  drift that was created by the fix itself. Either wire publishing into the same pass or have the tooling say
  loudly that it did not publish.
- **Distinguish "withheld" from "missing" before publishing a batch.** A drift list is computed against every
  file; the publish list subtracts deliberate exclusions. Merging the two turns a decision into an apparent gap
  and invites publishing something the operator chose to keep private.
- **A published-repo ORPHAN usually means "archived locally on purpose" — verify before re-publishing.**
  A drift report's orphan (present in the published repo, absent from the live tree) is frequently a skill
  the local curator archived deliberately. Check the curator's `.archive/` and its mutation ledger before
  treating the orphan as a publication gap: re-publishing an archived skill reverses a curation decision,
  and the drift tool cannot tell an intentional archive from an accidental loss.

