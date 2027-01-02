# Version

**335 skills · updated 2027-01-02**

```bash
git log -1 --format='%h %ci'
```

## What changed in this release (2027-01-02)

- **115 skill(s) refreshed from the live fleet** — the published copy was behind the source.
  Written SANITISED (house identifiers → placeholders), so every file passes the identifier
  preflight before it is committed.
- **5 SHIP skill(s) added** (fail-closed-freshness-gate, dep-watch, cloudflare-zone-prune,
  cron-report-legibility, verify-before-standard).
- **24 orphan SKILL.md deleted** — old flat-layout copies and retired skills with no live twin.
- **15 duplicate skill names resolved**: one path per skill (was two — a flat copy beside the
  category path). 7 of them had drifted to different content.
- **Held back on purpose**, with reasons named by `agent-kit-verify.py`.

---


**312 skills · updated 2026-12-19**

```bash
git log -1 --format='%h %ci'
```

## What changed in this release

- **51 skill(s) synced from the live fleet** — the kit had fallen behind the source, because it
  was pushed by hand and nothing compared the two. Each added skill passed the kit's own test
  (VERSION.md, 2026-11-25): *would this make a stranger's agent better without needing our venues,
  our money or our people?*
- **Held back on purpose**, with reasons named by `kit-sync.py`: venue lanes, money lanes,
  people-specific lanes and vault housekeeping.

---

# Version

**261 skills · published 2026-11-25**

```bash
git log -1 --format='%h %ci'
```

## What changed in this release

- **Curated to 261 skills** from a 362-skill internal library. Held back: trading venues, the paid product
  line, people-specific lanes, and housekeeping. The test is on the README: would this make a stranger's agent
  better without needing our venues, our money or our people?
- **Seven duplicate pairs merged** — each absorbed body kept verbatim under `references/<name>/`, each survivor
  carrying an `Absorbed:` line naming what it took in. Nothing deleted to look tidy.
- **Every dangling reference either recovered or declared.** 0 undeclared dead citations; 31 declared under
  `## Missing references`, where a reader can see them.
- **Secret + PII preflight on the published tree:** 0 group ids, 0 mesh IPs, 0 hostnames, 0 credentials.
  One test fixture legitimately contains a detector pattern; it is allowed by path, with a written reason.
- **README rewritten.** The previous one described an August 2026 product (identity/execution/audit pillars)
  that this repository no longer contains.
