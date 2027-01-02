---
name: privacy-audit
description: "Scan GitHub repos, local codebases, AND live web surfaces (docroots, systemd journals, edge cache, access logs) for exposed personal information — wallet addresses, email, API keys, tokens, private keys, cloud credentials, and PII. Produces an actionable report with severity levels and rotation steps. Consolidated: absorbs former privacy-sweep."
tags: [security, privacy, github, api-keys, pii]
trigger: "When <the user> asks to check repos or live services for personal info — e.g. an audit of anything revealed that shouldn't have been revealed — before pushing code, after a session that touched credentials, or after adding new API keys or wallet addresses to any project."
version: 1.2.0
author: Gentech
---

# Privacy Audit

Scan all repos for personal information that shouldn't be public. Run before pushes, after credential changes, or on request.

> Version 1.2.0 (Council 2026-09-27) — **Correlated Exposure** added: an identifier is never judged alone.
> Authored on gentech-treasury and promoted into the core, byte-for-byte, no content changed. Sharpens the two
> severity rows: a bare wallet address is *Info alone* — never clear it on that basis until the correlation sweep
> (personal name / live balance / tx hash / physical identity beside it) comes back empty.
>
> Version 1.1.0 — the repo sweep and the live-surface audit were two half-skills, one on each seat. Merged
> 2026-09-26 Council Overnight: this is the union, with no section dropped. The repo half proceeds top-down;
> the exposure half starts at *Live-Surface Exposure Audit*.

## What to Scan

| Category | Patterns | Severity |
|----------|----------|----------|
| **API Keys** | `sk_live`, `sk_test`, `api_key=`, `AIza`, `ghp_`, hex strings in .env | 🔴 Critical |
| **Private Keys** | `PRIVATE_KEY`, `MNEMONIC`, `SEED_PHRASE` | 🔴 Critical |
| **Cloud Credentials** | `AWS_SECRET`, `MINIO_`, service account keys | 🔴 Critical |
| **GitHub Tokens** | `ghp_`, `gho_`, `github_pat_` | 🔴 Critical |
| **Wallet Addresses** | `0x[0-9a-fA-F]{40}` | 🟡 Info ALONE — but see *Correlated Exposure* |
| **Email** | `@gmail`, `@yahoo`, `mailto:` | ⚠️ Medium |
| **LinkedIn/Social** | `linkedin.com/in/`, Discord | ⚠️ Medium |

## Scan Commands

```bash
# API keys in .env files
grep -rn "API_KEY\|SECRET\|TOKEN" REPO/ --include="*.env" | grep -v node_modules

# Wallet addresses in code
grep -rn "0x[0-9a-fA-F]\{40\}" REPO/ --include="*.{md,json,js,py,html,yaml}" | grep -v node_modules

# Email addresses
grep -rn "@gmail\|@yahoo\|mailto:" REPO/ --include="*.{md,json,js,py,html}" | grep -v node_modules
```

**Alternative (faster):** Use Hermes `search_files` tool with `file_glob` filter — ripgrep-backed, faster than shell grep for large repos. Pattern: `search_files(pattern="0x7ebff188", path="/root/repos", file_glob="*.{md,json,js,py,html,env}")`

## Scope the scan before trusting a negative

A box-wide recursive grep churns on `node_modules`, caches, and build debris and can time out before covering the tree — then the empty result reads as "clean." Scan the directories that can actually execute or ship: the project tree, the profiles' `.env` files, scripts dirs, and vault config paths. Verify a "no matches" result names the paths it covered, and re-run scoped (project dir, `file_glob` filter) if the first sweep timed out or matched only hidden/gitignored files by accident.

Note: content search tools skip hidden/gitignored files by default and report them separately — an `.env` hit can be reported as a warning instead of a match. When auditing, read the known env paths directly rather than relying on the sweep alone.

## Severity Response

| Level | Action |
|-------|--------|
| 🔴 Critical (API keys) | Rotate immediately. Revoke old key. |
| ⚠️ Medium (email/LinkedIn) | Confirm intentional. Portfolio = OK. Code comments = remove. |
| 🟡 Info (wallet alone) | A bare address in code is low risk — but NEVER clear it on that basis. First check whether anything NAMES a person beside it (see *Correlated Exposure*). |

## Report Format

```markdown
## 🔍 Privacy Sweep — [DATE]

### 🚨 CRITICAL
| Repo | File | Key Type | Action |
|------|------|----------|--------|
| repo | .env | ElevenLabs `bb15...` | Rotate |

### ⚠️ PERSONAL INFO
| Repo | What | Files |
|------|------|-------|
| repo | email | 3 files |
```

## Cross-Check Tracked Files Against LIVE env Values

**Always run this method after any session that touches credentials, and before pushing.** Regex
sweeps find shapes; they cannot tell a live key from a placeholder. **The reliable method is to
load the authoritative values and search for them.** False positives collapse to zero, and every
hit is a credential you can prove is live.

Use `references/live-secret-leak-scan.md` for the exact recipe and a reusable script. Standing
rules below.

- **Redact in the working tree; the commit is what carries it.** A leak found but not committed
  rides out on the next push. Redaction and commit are one action.
- **Do not print the matched value** in the report. Print the key NAME and the file path — the
  reader can find it, and the value does not get copied into a second wrong place (the chat log,
  the handoff, the terminal history).
- **Rotate, don't just delete.** A key already pushed is exposed even after the file is fixed;
  redaction closes the future, rotation closes the past. Say this plainly in the report.
- **Backups and config dumps are where keys concentrate.** `backups/`, `*.yaml` config snapshots,
  pre-change copies. An archive of a config is a credential dump if it is committed.
- **Check a tracked `.env` immediately** — it is a standing leak by definition, and `git rm
  --cached` + an ignore rule fixes it without losing the file on disk.
- **A `.gitignore` saves you from the disk copy, not the history.** If a pattern like `*.gz`
  excludes the payload, the tracked index can still be clean while the payload sits on disk —
  verify which of the two actually pushed before claiming exposure.

## Live-Surface Exposure Audit

When the question is "what has actually been revealed" about a deployed box — docroots, journals, caches — that is a different scan than the repo sweep. Order matters: classify what is *served* before trusting what is *on disk*.

1. **Inventory every docroot before scanning.** Parse `root` directives out of `/etc/nginx/sites-enabled/`, then hunt sensitive artefacts inside them:
   ```bash
   find DOCROOT -maxdepth 3 \( -iname '*.env*' -o -iname 'MEMORY.md*' -o -iname 'USER.md*' -o -iname '*.tar.gz' -o -iname '*.pem' -o -iname '*.key' -o -iname '*resume*' \)
   ```
   A directory that is only unreachable by perm coincidence (e.g. 0700 root under a docroot whose server runs as www-data) is a latent exposure, not a control — one chmod or one deploy running as root publishes it. Report latent paths as risk even while they currently 403.
2. **Classify by response BODY, never by log status.** Fetch each sensitive path through the public URL and inspect the content: a leak is git-config text, env assignments, or memory content in the body. Status codes lie in both directions — a CDN can record 200 while serving the origin's 404 body, and SPA fallbacks can 200 with HTML. Confirm what exists on disk before calling anything "served".
3. **Mine the access log for what scanners hunt and what succeeded.**
   ```bash
   grep -hE '"(GET|POST|HEAD) [^"]*(\.env|\.git|backup|secret|credential)[^"]*"' /var/log/nginx/access.log | awk '{print $9, $7}' | sort | uniq -c | sort -rn
   ```
   Two reads: high probe counts mark paths scanners expect to exist (move or rename them — they get found eventually), and ANY sensitive probe with 200/206 is an incident → rotate immediately.
4. **Check the systemd journal for secret echo.** An unparseable line in an `EnvironmentFile` makes systemd log that assignment *with its value* on every service start. Count it: `journalctl -u UNIT | grep VAR_NAME | wc -l`. Any hit = confirmed leak: rotate the key first, fix the `.env` syntax second (EnvironmentFiles must be parseable: no `export ` prefixes, no digit-leading variable names — those two defects are the usual culprits; pre-validate by starting the unit once and grepping the journal for `Ignoring invalid environment assignment`), then purge history (`journalctl --rotate && journalctl --vacuum-time=1d`).
5. **Check edge caching of sensitive paths.** `curl -s -D - -o /dev/null URL | grep -i cf-cache-status` — `DYNAMIC` is fine; `HIT` on anything sensitive means cached copies persist at the edge even after origin removal.
6. **PII in intentionally-public files** (resumes, landing pages): extract text (`pdftotext`), report which FIELDS are present (email/phone/street/zip/socials/employer) without printing values, and get an explicit keep-public-or-gate decision — cached copies outlive origin removal.
7. **Sweep the agent's own SESSION STATE, not just the served surfaces.** A secret that was pasted or echoed in
   a conversation persists in the profile's session store, and removing the remote copy removes none of it:
   ```bash
   grep -rl "<the value>" ~/.hermes/profiles/*/state.db ~/.hermes/profiles/*/state.db-wal 2>/dev/null
   ```
   Measured: one leaked key sat in **two live `state.db` files** (plus a `-wal`) and half a dozen scratch
   copies at once, each a separate door — while the only actions taken were the remote deletion and a curl.
   Deleting the published artifact is a fraction of the remediation; **enumerate the local copies in the same
   pass**, and treat a `-wal` file as its own hit (it can hold the value while the main DB no longer does).
   The same sweep belongs on any request to "remove" a credential: the chat copy, the message-history copy,
   and the session-state copy are three different stores with three different removal paths.
8. **State the scope honestly.** Name what was NOT covered; git history is the most common place a "removed" secret still lives, so a complete audit needs a history pass over every repo (gitleaks or `git log -p`).

**Report hygiene:** identify secrets by variable name, file, and line number only — never reproduce the value, not even truncated.

## Pre-Publish Secret Scan (gate for ANY public source/artifact publish)

Before putting source code, configs, or docs on a public URL, scan them — this is a gate,
not a post-check:

1. Scan against BOTH: (a) every actual value in local `.env`/credential stores (a grep for
   each real secret value catches leaks pattern-matching misses), and (b) generic key-pattern
   classes (`sk_`, `ghp_`, `AKIA`, `0x{40}`, PEM headers, bearer tokens).
2. Before dismissing any hit as a known-public value, TEST your own allow-list: run the
   filter against a value you KNOW is benign and confirm it matches. A case-sensitivity or
   escaping bug in the allow-list makes the scanner silently re-flag known-public values (or
   worse, pass real secrets) — an untested filter's output is not an honest result.
3. After publishing, re-scan the SERVED BYTES (`curl` each published URL and grep the
   response bodies), not just the files on disk — what nginx actually serves is the exposure.
4. Verify the publish anonymously with a positive control (a URL that must be 200) and a
   negative control (a path that must 404), so a proxy/CDN cache masking a missing file can't
   fake a clean result.
5. State honestly which parts of the plan are NOT done (e.g. a mirror host needing account
   creation is a user-gated step) — don't let an unexecuted step ride along as shipped.

## Check Repo Visibility
```bash
gh repo view "OWNER/REPO" --json visibility -q '.visibility'
```

## Whole-FILE exposure in a public repo

A pattern sweep asks "does a secret appear inside these files?" The worse case is **an entire credential
file committed to a public repo** — where the file's NAME is the finding, and an owner-side grep with your
own token answers the wrong question. Enumerate the tree **anonymously**, sweep filenames as well as
content, make the repo private before deleting anything, verify removal with a cache-busted anonymous 404,
and report the history count rather than calling it closed.

**A repo that mirrors a private tree is one critical finding about the repo, not N findings about N files.**

**And the audit artifact is itself a leak vector** — a scanner that writes the value it found into its own
report has recreated the exposure somewhere new.

Full procedure, exact commands, and the public-window rule:
`references/public-repo-credential-remediation.md`

## Publishing a curated subset of a private corpus (vault → portfolio, brain → public repo)

**The request will arrive as "just copy it and delete the personal parts." Refuse that shape and say why.**
A copy with a filter over it answers *"nothing I thought to look for is in here"*, never *"this is safe to
publish"* — and the filter is wrong in both directions. Measured on a 7,261-file private vault, a
category sweep returned 723 "address_and_travel" hits (a routing doc mentions a state name; every finance
runbook names a flight) and 394 "personal_finance" hits that included vendor notes. **A denylist that
over-matches silently publishes the things it missed, and there is no count that tells you which.**

**The shape is a generated publication from an ALLOWLIST, in one direction:**

```
private corpus (everything)  ──►  build script  ──►  public tree (~40 files)  ──►  human read  ──►  publish
                                  gate 1: allowlist
                                  gate 2: pattern refusal (any hit = no build at all)
                                  gate 3: human review (informs, never blocks)
```

**Rules, all of them load-bearing:**

- **Allowlist, never denylist.** A file is published because a human named it, not because a filter failed
  to catch it. Default is private; the allowlist is a checked-in file of corpus-relative paths.
- **Generated, never hand-edited.** The public tree is rebuilt by script from the source, so it cannot drift
  into a second brain. A hand-maintained public copy is stale within a week and nobody knows which is true.
- **One hit REFUSES the entire build — it does not drop the file.** A build that silently omits the offending
  file teaches nobody anything and ships on the next run when the pattern is tuned. Exit non-zero, name the
  file and the class (never the value), and publish nothing.
- **The refusal patterns must match REAL shapes.** A too-broad card pattern (`\b(?:\d[ -]*?){13,16}\b`)
  matched date ranges and a chat id and refused two clean files. **A gate that cries wolf is a gate that gets
  switched off**, so the pattern was narrowed to actual card shapes (16 contiguous digits, 4-4-4-4, 4-6-5).
  Prefer a narrow pattern that always fires on a real hit over a broad one that fires on prose.
- **Self-test the gate before trusting it — both directions.** Feed it known-bad strings (a hex private key,
  a `ghp_` token, a PEM header, `sk_live_`, a JWT, an email, a card, an SSN) and known-good ones (prose, a
  numeric chat id, a date range, a unix timestamp). Print caught/passed for each. An untested gate's silence
  is not an acquittal.
- **The human review step INFORMS; it must exit 0.** A review tool that blocks gets bypassed; one that prints
  "N lines in M files for you to read" and returns success gets read. Give it a pattern file that means
  *this needs a person* — personal names, addresses, family, employer, standing rules written about
  individuals — and print the line with its file so the reviewer reads it in place.
- **Nothing publishes until the human has read the flagged lines and approved the file list.** That read is
  the third gate and it is not delegable: the script can prove "no secret shape", never "no personal detail".
- **Publish a snapshot, not a feed.** Tagged and dated, so what a reader sees is what was chosen.

**Build/review recipe, the exact regexes and the three-gate layout:
`references/curated-publication-from-private-corpus.md`.**

### Curating a SKILL LIBRARY for publication: descriptions are not a filter

**Judging a library by its `description:` lines is the denylist mistake wearing a filter's clothes.** Descriptions
are short and already written for a loader, so almost nothing trips a "does it name something of ours" pattern:
measured on a 369-skill shelf, that rule shipped **339** and held 30 — a dump with a manifest stapled to it. The
same sweep put the four most useful skills (`build-queue`, `platform-registration`, `queue-truth-verification`,
`agent-tool-distribution`) on the wrong side.

**Curate in named bands, largest certainty first:**

1. **What is already public and already curated** — the doctrine set. Publish as-is.
2. **The instruments the team invented** — named one by one by a human who knows why each exists. This is the band
   with the actual value, and no regex can find it: the memory dietician, the build queue, the reflection passes.
3. **Whole CRAFT CATEGORIES** — media, creative, productivity, research, software-development, coordination,
   security, devops, ops, email, web. **A category is an honest boundary; a description is marketing.** A file
   ships because its category was chosen, never because it failed to match a pattern.
4. **Named HOLDS with a reason each**: *our money and venues*, *our product line*, *our people*, *our housekeeping*.
   The reason is the artifact — it makes the exclusion reviewable and stops the same question being re-litigated.

**And don't over-merge to compensate.** When the curated set still looks long, the fix is not to collapse whole
categories into umbrellas — that hides 250 sub-areas one level down and reads as smaller without being smaller.
Merge only pairs that are the same JOB (see `duplicate-skill-merge`), then publish the rest as themselves.

**When a tool doesn't exist yet, that is the finding.** Two of the most valuable entries in that library had no
`SKILL.md` at all — they were cron scripts nobody had written down. Publishing a library is where you discover
that; write the missing skill rather than shipping the script's directory.

## Pattern precision: a key needs BOTH halves, and the scope is the FILE not the repo

A key pattern that tests only one property produces false positives and false negatives in the same
sweep. **Require the assignment AND the value together:**

> **A hex string is not a key until it is ASSIGNED — and an assignment is not a key until the value is
> 64 hex.**

- **Name-only is wrong in the direction that flags your own fix.** A bare `PRIVATE_KEY` grep matches the
  redaction notice that *documents* the removal — so a clean file reports as dirty, and the sweep that
  caught a real leak then buries it in noise. A name is not a value.
- **Value-only is wrong in the other direction.** A 64-hex string is a transaction hash as often as it is
  a key; a sweep for bare 64-hex will flag every tx hash on the page. A value is not a key until a
  variable name assigns it.
- **So the matcher is a conjunction** — an assignment context (`PRIVATE_KEY=`, `const x =`, a YAML/JSON
  key) **and** a 64-hex payload in the same statement. Write both halves into the pattern and the
  redaction notice passes clean while the live key still fails.
- **A name match is not a value match; verify with the VALUE.** When a sweep reports clean because it
  matched a variable *name*, that is not an acquittal about the secret — re-run against the actual value
  (see *Cross-Check Tracked Files Against LIVE env Values*) before calling it clean.

**And scope the sweep to the FILE, not the repo.** An exposed artifact is a property of a file, and the
same file can exist in more than one place — a mirror account, a fork, a second namespace.

- **Sweep every public repo on every account**, not "the org." A repo-scoped audit that clears the org
  says nothing about the personal account holding the same file with the same value.
- **Report distinct SECRETS, not occurrences.** One key present in two locations is **one finding with
  two locations** — counting it twice inflates the report, and counting it once per repo lets the second
  location look clean.
- **A repo-scoped clearance is not a value-scoped clearance.** State which account(s) and which repos
  the sweep covered; an unstated boundary reads as "everywhere" to the next reader.
- **A 404 is three different verdicts — deleted, no-access, or wrong namespace.** GitHub answers 404 (not
  403) for a repo you lack admin on, so a 404 proves *this credential cannot see it*, never that it is gone.
  Before writing "deleted" or "hidden", run the four-step ladder in
  `references/github-repo-existence-verification.md` — including `GET /orgs/<owner>`, because an org spelling
  and a personal-user spelling of the same name are two different owners and a README can link to the wrong
  one. Approval is not access: a `403` on `DELETE` means the hand is the blocker, and the exposure stays open
  until a fresh anonymous fetch of the file itself returns 404.

## Scope of an Exposure Audit

An audit that finds ONE leak vector has not audited exposure — it has audited that vector. When
any exposure surfaces, enumerate the vectors and sweep them all in one pass (systemd journal,
public docroot, nginx access logs, edge cache, git history). The access-log sweep found real
incidents independent of the trigger: `.git` probes returning 200, a publicly downloadable
resume (PII fields: email, phone, street/zip, socials — extracted with pdftotext), and 18 probes
against `/backups/.env`. Classify 200s by response BODY, never by status (CDN 200s can carry the
origin's 404 body — verify what was actually served before calling anything a leak).

## Rotation Is Part of the Audit

"Rotate" for a leaked key means: generate a replacement, write it ONLY to non-leaking stores (project `.env` 0600, not any systemd-read env), purge leaked copies from every store that captured them (journals, logs, stale envs), scrub staging copies of the value, and verify the new key is live by deriving/using it — before declaring the finding closed. A rotation that swaps the key but leaves the leak mechanism in place re-leaks the new key the same way.

Concretely (the journal-leak mechanics): a secret stored under a digit-leading env name (e.g. `0G_*`) in a **systemd-read** `.env` is rejected by `EnvironmentFile=` parsing and echoed — value included — to the journal on every service start, compounding across restarts. Fix at the root: confirm no code consumes the variable (name-only grep across code trees), move the key to the owning project's own 0600 `.env` (and prove no systemd unit references it), then purge the journal: `journalctl --rotate && journalctl --vacuum-time=1m` — a day-granularity vacuum keeps the very archives being purged, so use a tight window. Verify zero both via `journalctl | grep -c <KEY_NAME>` AND a direct grep of `/var/log/journal/`.

**Verify the rotation by derivation, not by shape.** Derive the address from the stored key (`eth_account.Account.from_key(key).address`) and compare to the stored address — a count of key-shaped lines proves presence, not correctness. And after any state-changing rotation script crashes, read the on-disk target BEFORE re-running: a traceback raised in a print statement after the writes leaves correct partial state, and a blind re-run can overwrite state you have not audited.

Also sweep git history for the leaked value (`git log --all -S "<value>"`) before concluding scope — but distinguish name-hits (discussions/audits mentioning the var) from value-hits (actual secret in a blob). A gitignored env's absence from history is expected; verify with a path-specific `git log --all -- <path>` that returns nothing.

**Removing it from history is a separate procedure with four ways to half-succeed** — `sed` leaving the token tail,
`python -c` dying inside `--tree-filter`, a re-run that hunts the string its own previous pass renamed, and
`git log -S` reporting the removal commit as a hit. Recipe, correct verification (fresh anonymous clone, every
commit's tree), the token-by-owner push rule and the read-only liveness probes:
`references/git-history-secret-removal.md`.

A leaked-but-never-funded key still warrants rotation — the exposure is the capability, not the balance.

## Proactive Git-History Secret Sweep

A secret removed from a file usually still lives in commit history. When <the user> asks "did we ever accidentally commit personal info", sweep ALL repos' history for unknown leaks — not just a known value:

1. **Enumerate every repo on the box** (`find <roots> -maxdepth 3 -name .git -type d` across vault, app, and site roots) and count commits per repo so coverage is visible in the report.
2. **Scan committed blob content, not diffs.** A pickaxe `git log -S` with one narrow regex (e.g. 64-hex) misses token-shaped secrets (`sk-`, `ghp_`, bot tokens, PEM headers). Enumerate `git rev-list --all --objects`, keep blobs only (`git cat-file -t` = blob), and grep each blob's content for the high-confidence pattern set: private-key assignments, `sk-`, `ghp_`, `xox[baprs]-`, `AIza`, PEM `BEGIN … PRIVATE KEY`, password/secret assignments.
3. **Classify every suspect WITHOUT printing the value.** Print only structure and identity:
   - Path context: `tests/positive/` fixtures hold fake secrets by design — a hit there is a sample, not a leak.
   - Structural fake-tests: a hex key with 16 distinct chars is a realistic-looking fixture; 1–2 distinct chars is obviously synthetic; `YOUR_`/`xxxx`/`deadbeef` = placeholder.
   - Format-validate before alarming: a genuine Google key is exactly 39 chars starting `AIzaSy` — a 40-char `AIza…` string failing that is a redacted sample, not a key.
   - Compare any candidate to the LIVE key by sha256 prefix (never the value) to decide rotation vs clearance.

**Never print a candidate secret into the report or chat** — the audit output must not become the new leak. Identity is conveyed by hash prefix and length only.

## Exposed-File Remediation (served docroots)

When sensitive files (memories, brain backups, env dumps) are found under a served web root:

1. **Find the producer before moving anything** — grep crons/scripts for the write path. Fixing only the files re-leaks them on the producer's next run; repoint the producer at a root-owned path outside every docroot (e.g. `/root/backups/<topic>/`) and chmod the copy 0600.
2. **Checksum-verify copies before deleting originals** — `md5sum` each copied file against its original; a `cp` exit-0 alone is not identity. Remove the exposed dir only after every file MATCHes.
3. **Remove only the offending subdir** — the docroot often serves unrelated live content; verify those files still exist after the cleanup.
4. **Live-verify the seal externally**: curl the old URL and expect 404 (the missing dir + try_files covers it; an explicit nginx location guard is optional belt-and-braces). A 200 here means the exposure is still open.

## Correlated Exposure — Never Judge an Identifier Alone

**An address is low risk or critical entirely depending on what sits NEXT to it.** `0x…` alone in a
code comment is noise. The same `0x…` on a page titled with a person's name, beside their live
balance, is the exact pairing attackers assemble by hand.

The documented attack shape: targets are enumerated **from public chain data first**, and only then is
identity attached to each one. The chain gives up the money; a public page gives up the person. This is
why the real-world consequence is physical — verified industry counts show home-invasion robberies of
crypto holders rising sharply year over year, with a single country accounting for most cases. Exposure
here is not reputational.

### The correlation sweep (do this before clearing ANY identifier)

For every wallet/address/handle found, answer: *what in the same artifact, directory, or page tells a
reader WHOSE it is?* Specifically co-locate against:

1. A personal name — page `<title>`, heading, filename (`<the user>-defi.html`), tenant/owner field.
2. A live monetary figure — balance, position value, holdings, TVL attributable to them.
3. A transaction hash — **this is a one-hop lookup, not an opaque value.** Any explorer resolves it to
   the SENDER, plus amounts and timing. Redacting an address while leaving its tx hashes is security
   theatre; sweep for `0x[a-fA-F0-9]{64}` as well as 40-hex.
4. Anything that identifies the physical person — full name, email, address, employer, photo.

**Report the PAIR, not the parts.** "Wallet + live balance on a page naming its owner" is one finding
with one severity, and it is critical. Listing them as three separate low-severity items is how the
exposure survives a passing audit.

### Classify a 40-hex string by `eth_getCode` before calling it a person

Regex alone cannot tell a wallet from a pool/router contract, and a naive pattern sweep will both
over-report (`0x…` pool addresses are protocol infrastructure and fine to publish) and under-report
(a 64-hex tx hash sliced to its first 40 chars is NOT an address, but a 32-byte hash **is** a sender
lookup). Call `eth_getCode`; `0x` (empty) = EOA/person, non-empty = contract.

### Fix by redaction-in-the-payload, not redaction-in-the-render

Mask at the SOURCE that produces the public artifact and let every downstream consumer inherit the
masked value. A page script that slices an address is one careless edit from printing it whole again,
and any sibling consumer of the same JSON still publishes it. Ship `wallet_masked` (`0x572A…5037`) in
the payload, **delete the raw key entirely**, and render whatever the payload carries. Mask rather than
remove where the user must still recognise their own account — the tail is what makes the page
verifiable by its owner while removing the handle a stranger would paste into an explorer.

**Verify the seal on the LIVE URL, both tenants/instances.** Re-fetch the served bytes and assert:
raw key absent, zero 64-hex hashes, and every remaining 40-hex string is a contract. Then run the sweep
for the SIBLING surface — these pages are generated from a template, so one tenant being clean says
nothing about the other.

### Crawler policy: prefer per-page `noindex` over a site-wide `robots.txt`

For a named-person page on an otherwise-public site, add
`<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">` to the PAGE. A site-wide
`Disallow` would take the legitimate public portfolio down with it, and — the subtle part — a
`robots.txt` the crawler refuses to fetch cannot stop indexing. Per-page meta leaves the rest of the
site crawlable while de-indexing the sensitive pages.

## Fleet-scale publish gate — sweep every public repo, then CLASSIFY before you report

When the ask is *"audit all the repos and make it so we scrub before we publish"*, the deliverable is two
things: a **number that survives classification**, and a **gate that runs by default**. Neither is the raw
hit count.

**Procedure**

1. **Enumerate both accounts, then split public from private.** `GET /user/repos?per_page=100&affiliation=owner,collaborator,organization_member`
   per token, dedupe by `full_name`; private repos are a different risk class and belong in a separate count.
2. **Shallow-clone every public repo** (`--depth 1`, default branch) into one scratch tree, falling back to the
   second token on failure, and print the fail list — a silent skip shrinks the denominator and turns a partial
   sweep into a clean verdict.
3. **Scan, then CLASSIFY into three buckets before writing a sentence:** `TEST/FIXTURE` (path-based: `tests/`,
   `fixtures/`, `.env.example`, or the secret-scanner's own source), `REAL`, `UNVERIFIED`. **A raw count is a
   corpus, not a finding list** — one sweep returned 5,320 hits, of which 147 were fixtures, and of the 21
   remaining, **six were `0x…` token CONTRACT ADDRESSES and one was already `[REDACTED PRIVATE KEY]` in the
   source**. Reporting 168 "secrets" would have buried the single live key and discredited the audit.
4. **Read every `UNVERIFIED` by hand, and describe a value by SHAPE only** — prefix class, length, sha256
   prefix, and whether it matches a key we hold. Never the value.
5. **One secret in N repos is ONE finding with N locations.** Publishing a mirror under three namespaces is
   the ordinary case, and counting it three times both inflates the total and lets each location look
   individually explained-away.
6. **Settle liveness with ONE read-only call, then say what a rewrite cannot do.** A prefix tells you which
   bucket a key came from (`sk_live_` = real money, `sk_test_` = sandbox) and nothing about whether it still works.
   Present it to the issuer on a side-effect-free endpoint — Stripe `GET /v1/balance` → `401` is dead; an OAuth
   `grant_type=refresh_token` → `invalid_grant` is dead — and report `LIVE` / `REVOKED` with the endpoint and
   status. Never construct a charge, customer or write to test it. If no such probe exists, then "unverified" is
   the honest state; defaulting to it while a one-call probe was available is not honesty, it is an omission.
   And whatever the verdict: **a history rewrite does not reach anyone who already cloned, and it does not kill a
   live key — rotation does.**

**The permanent fix is a gate, and it has three properties that were each learned by getting it wrong:**

- **Silence on the shapes we publish on purpose.** A `0x…` address, a placeholder, a documented insecure default
  (`"dev-secret-change-in-production"`), a PEM header inside `tests/` — every one of those is legitimate. **A
  gate that fires on them gets switched off, and a switched-off gate is worse than none.** Ship it with a
  `--selftest` that proves BOTH directions (N must fire, N must stay silent) and run the selftest every time.
- **The allowlist lives in a SHARED path, never in `~`.** Each seat has its own `HOME`
  (`~/.hermes/profiles/<seat>/home`), so a per-seat allowlist is invisible to the rest of the fleet and the same
  benign shape is re-litigated seat by seat. Shared file first, `~` as a personal override. **Every entry carries
  a `reason`; an entry without one is refused at load**, because an unjustified exemption is a blindfold with a
  note.
- **It must survive its own file list.** `git ls-files` lists paths deleted in the working tree (staged
  deletions), so a `getsize` call crashes the scan before it reports anything. Skip unreadable paths and keep
  going — a gate that dies on its inputs never delivers a verdict.
- **Allowances are PATH-scoped, never TOKEN-scoped.** Some files legitimately contain a detector pattern: a
  scanner's own test fixture lists the strings it must catch, written as concatenations so the file never holds a
  real one. Allowing the token (`^-----BEGIN .*PRIVATE KEY-----$`) satisfies that fixture **and blinds the gate to
  every real private key in the tree** — the allowance spreads to a class instead of staying on a file. Allow the
  path, require a `reason`, and the exemption stays reviewable and cannot propagate.
- **After you touch the allowlist, re-prove the gate still fires.** Add the exemption, re-run on the publish tree
  (expect PASS), then point it at a synthetic real key **outside** the exemption (expect FAIL). A gate that passes
everything after you adjust it is a gate you disarmed; the passing run alone cannot tell you which happened.

**A working copy that predates the history rewrite cannot be pushed — it reintroduces the secret.** The clone you
built the publication in still has the key in its ancestry, so `git push` refuses (`remote contains work you do not
have`) and the tempting fixes — `--force`, or pull-and-merge — republish the secret under a new commit id where a
content scan of HEAD will not see it. The correct move is a **fresh clone of the scrubbed remote, then copy the
working TREE onto it, then commit**: the tree is what you are publishing, the old ancestry is what you are leaving
behind. Verify by re-cloning anonymously afterwards and grepping that tree, not by trusting the push's output.

Fleet tool: `<agent-home>/scripts/publish-preflight.py` (`--selftest`, `--pii` opt-in, `--json`), allowlist at
`<agent-home>/shared/publish-preflight-allow.json`, wired into the pre-publish section of `develop-and-verify`.

**`--pii` is opt-in for a reason:** 3,335 emails across 150 repos is a corpus. Docs legitimately carry addresses;
scrubbing them wholesale destroys real content. Report the count per repo and decide per repo.

## Prevention
- `.env` files in `.gitignore`
- Use env vars for wallet: `process.env.WALLET_ADDRESS`
- Portfolio email/LinkedIn: intentional, keep only in HTML
