---
name: fail-closed-freshness-gate
description: "Use when a page shows feed data that can go stale."
version: 1.0.0
author: Treasury
license: MIT
metadata:
  hermes:
    tags: [freshness, staleness, dashboard, truthfulness, deploy, fail-closed]
    related_skills: [verify-after-every-action, claim-provenance, senior-audit-kimi-k3]
---

# Fail-closed freshness gate

## When to Use

- A page, dashboard, widget or API answers 200 while its data file, feed or producer may be dead.
- Someone asks whether the numbers on a public surface are current, or a customer could be sold them.
- A producer is about to be wired and the surface must stay honest until it is proven running.

A page that cannot prove its feed is current must not look current. The defect is never "the data is
old" — it is "the page answers 200 and says Live over old data".

## Rules that survived contact

1. **The stale state is the RENDERED DEFAULT.** Put the banner, the dim class and the non-live header
   text in the static HTML. JavaScript may only *clear* them. Ship the tiles as
   `class="grid-4 unverified"` — with JS disabled or broken, the page is then still honest.
2. **One state machine.** A single `applyFreshness(state, detail)` sets banner, header dot+text, footer,
   tag and dim classes together. `live` is reachable from exactly one place: a check that passed.
   States: `live | stale | unreadable | unknown`. UNKNOWN prints as unverified, never as OK.
3. **Threshold per producer cadence, not one number for the page.** Hourly producer → 24 h. Daily
   producer → 48 h (a 24 h rule flags every normal day at the boundary). Record the number where the
   work is tracked, not only in a code comment.
4. **Reject the future.** A stamp ahead of the reader makes age negative, which passes every
   `age <= threshold` test and certifies anything. Tolerate ~10 min of skew, clamp it to zero, and
   beyond that call it unreadable.
5. **Bound the fetch** (`AbortController`, ~10 s) and route timeout through the unreadable branch —
   otherwise a hung re-check leaves the last good `Live` on screen forever.
6. **Let live expire without a network call.** Keep the stamp; on a 60 s tick recompute age and flip to
   stale when it crosses the threshold. A live page that cannot reach its feed must still stop lying.
7. **Hide, don't remove**, any element a live state suppresses (a "feed unverified" tag). `.remove()`
   cannot come back on a live→stale transition.
8. **Escape feed JSON before `innerHTML`.** A compromised feed must not be able to inject a "Live"
   badge, hide the stale warning, or attach a handler. Same for any invented default label —
   `${data.date || 'Today'}` prints today's date over last month's calendar.
9. **Keep the 200.** This is a truthfulness fix, not a takedown.

## Verify with replays, then on the live URL

Four local copies of the site, one per case: (a) the real stale file, (b) `lastUpdated` = now,
(c) the feed deleted (404), (d) stamp +2 h. Serve each with `python3 -m http.server --directory` and
read the DOM with a real browser (`getComputedStyle` on the banner, header text, tile class, and a
`/\bLive\b/` test on `document.body.innerText`). Add an injection probe: put `<img onerror>` in a feed
field and assert no such node exists.

Then deploy and re-verify at the public URL: **md5 the served bytes against the deploy file** (a
successful deploy command is not a deployed file), and re-read the DOM on the live host.

## Pitfalls measured here

- Cloudflare Pages dedupes by hash and may report `Uploaded 0 files` while the new bytes are live —
  never conclude from the deploy log, only from the served bytes.
- Another agent reading your working tree mid-edit will date your change to the file's old mtime.
  Correct the provenance in the shared record rather than assuming they saw a pre-existing feature.
- A second reader (Kimi K3.1 Pro) earned its keep on this exact change: 7 defects, including two the
  "it renders correctly" test could not see (future-dated stamp, hung re-check). Budget `max_tokens`
  16000 and treat findings as leads, not verdicts.
