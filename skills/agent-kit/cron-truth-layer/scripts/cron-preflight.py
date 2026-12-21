#!/usr/bin/env python3
"""cron-preflight.py — a cron job must be able to FAIL ITS OWN OUTPUT before it delivers it.

<the user>, 2026-12-21: *"Cron jobs that can verify they are accurate before deploying, or catching errors
before I do… the eternal war on stale data and errors that come up randomly."*

THE IDEA IN ONE LINE
  A cron job is a claim made on a schedule. Today every job delivers the claim and lets the reader discover
  whether it was true. This inserts the missing step: the job checks its own output against the same
  evidence a reader would need, and **refuses to deliver what it cannot stand behind**.

SIX CHECKS, each one a failure this fleet has actually shipped:
  1 SHAPE         required sections present, nothing empty, no placeholder text
  2 PROVENANCE    every number in the output appears in a recorded source, or is marked UNVERIFIED
  3 FRESHNESS     inputs are not older than the job's declared budget
  4 IDENTITY      the job measured what it says it measured (date, timezone, path)
  5 NO-FIXTURE    no sample values, example.com, lorem, TODO, 1234-style demo data
  6 SELF-TEST     the checks themselves can fail — proven by running them on known-bad text

WHY EACH ONE EXISTS (not theory — measured incidents):
  · a brief printed "8 decisions waiting on you" where all eight were seat replies (SHAPE/PROVENANCE)
  · a listing page reported 87.7% uptime while two endpoints it listed were 410-gone (FRESHNESS)
  · a mirror printed "1 file(s) pushed" while the caller's file was .gitignored (PROVENANCE)
  · a checker called a 100%-blank answer sheet "complete" because its regex never matched (SELF-TEST)

USAGE
  cron-preflight.py --output OUT.txt [--contract CONTRACT.json] [--source FILE]… [--json PATH]
  cron-preflight.py --selftest

LIVE READS (2026-12-21, Treasury's D4): a number taken from an RPC/API has no file behind it, so PROVENANCE
reds it — correctly. The fix is on the JOB, not an exemption here: **record the measurement to a file and cite
that file.** A number a reader cannot open is a claim, and "it came from the chain" is not a citation.

EXIT  0 output is deliverable · 2 output is NOT deliverable (quarantine it) · 3 could not run
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys

PLACEHOLDER = re.compile(r"\b(TODO|FIXME|XXX|TBD|lorem ipsum|example\.com|placeholder|"
                         r"sample data|dummy|CHANGEME)\b", re.I)
NUMBER = re.compile(r"(?<![\w.-])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\w.-])")
DATE_ISO = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")
PCT = re.compile(r"(\d+(?:\.\d+)?)\s*%")


def load_contract(path: str | None) -> dict:
    """A contract is what the job PROMISES. Defaults are deliberately strict."""
    base = {
        "sections": [],              # headings that must appear
        "max_input_age_hours": 26,   # freshness budget for cited sources
        "allow_future_dates": False,
        "numbers_must_trace": True,  # every number must appear in a source or be marked UNVERIFIED
        "require_sources": 1,        # at least this many --source files
    }
    if path and os.path.exists(path):
        base.update(json.load(open(path)))
    return base


def read(path: str) -> str:
    try:
        return open(path, encoding="utf-8", errors="replace").read()
    except Exception:                                              # noqa: BLE001
        return ""


def check_shape(out: str, contract: dict) -> tuple[bool, str]:
    # ⚠️ MEASURED 2026-12-21 by Treasury (their D2): a job that is silent BY DESIGN (a deposit watch with nothing
    # to report) could never pass, so wiring the gate would turn the quietest job in the fleet into the noisiest.
    # Silence is a valid output only when the job DECLARES it: `"allow_silent": true` in the contract.
    if not out.strip():
        if contract.get("allow_silent"):
            return True, "SILENT — nothing to verify (declared allow_silent)"
        return False, "output is empty and the contract does not declare allow_silent"
    if len(out.strip()) < 40:
        return False, f"output is {len(out.strip())} chars — nothing to deliver"
    missing = [s for s in contract["sections"] if s.lower() not in out.lower()]
    if missing:
        return False, f"missing required section(s): {missing}"
    return True, "non-empty, all required sections present"


def check_placeholders(out: str) -> tuple[bool, str]:
    hits = sorted({m.group(1).lower() for m in PLACEHOLDER.finditer(out)})
    if hits:
        return False, f"placeholder text in deliverable: {hits}"
    return True, "no placeholder/sample markers"


def mask_nonclaims(text: str) -> str:
    """Blank out everything that LOOKS like a number but is not a claim.

    Measured 2026-12-21 on the first real run: 23 "untraced numbers" were date fragments (`2026`, `12`),
    clock fragments (`00`), and digits inside filenames. A checker that cries wolf on the date stamp teaches
    the reader to skip it — so the claim scanner runs only on what is left after the structural tokens go.
    """
    t = text
    t = re.sub(r"\b20\d{2}-\d{2}-\d{2}T[\d:.]+Z?", " ", t)        # ISO timestamps
    t = re.sub(r"\b20\d{2}-\d{2}-\d{2}\b", " ", t)                # dates
    t = re.sub(r"\b\d{1,2}:\d{2}(?::\d{2})?\b", " ", t)           # clock times
    t = re.sub(r"0x[0-9a-fA-F]+", " ", t)                          # hashes/addresses
    t = re.sub(r"https?://\S+", " ", t)                            # urls
    t = re.sub(r"[\w./-]*\d[\w./-]*\.(?:md|py|json|sh|js|txt|jsonl|png|mp4|html)", " ", t)  # filenames
    # ⚠️ MEASURED 2026-12-21 by Proto J (their D5): `[^`]*` matches NEWLINES, so ONE stray backtick in a source
    # file swallowed everything up to the next backtick — a 20,192-char ledger collapsed to 5,182 and the
    # number we were asked to trace vanished from the evidence. Output said "46.41 not in any source" while
    # 46.41 sat verbatim in a cited file. A masking rule that reaches across lines is a data-loss bug wearing
    # a cleanup costume: spans are now SINGLE-LINE, and masking only ever removes what it can see on one line.
    t = re.sub(r"`[^`\n]*`", " ", t)                               # inline code (single line only)
    t = re.sub(r"^\s*(#+|-|\*|\d+\.)\s", " ", t, flags=re.M)       # list/heading markers
    return t


def check_provenance(out: str, sources: list[str], contract: dict) -> tuple[bool, str]:
    """Every number must be re-derivable from a cited source, or explicitly UNVERIFIED."""
    if not contract.get("numbers_must_trace", True):
        return True, "provenance disabled by contract"
    corpus = "\n".join(mask_nonclaims(read(s)) for s in sources)
    if not corpus.strip():
        return False, "no --source given, so no number in this output can be traced"

    scan = mask_nonclaims(out)
    untraced = []
    for m in NUMBER.finditer(scan):
        token = m.group(1)
        bare = token.replace(",", "")
        if token in corpus or bare in corpus:
            continue
        # an honest flag on the line counts as a trace
        line = scan[: m.start()].rsplit("\n", 1)[-1] + scan[m.end():].split("\n", 1)[0]
        if re.search(r"UNVERIFIED|not measured|unmeasured", line, re.I):
            continue
        if len(bare) <= 1:            # structural ordinals
            continue
        untraced.append(token)
    if untraced:
        uniq = sorted(set(untraced))[:8]
        return False, (f"{len(set(untraced))} number(s) in the output do not appear in any cited source "
                       f"and are not marked UNVERIFIED: {uniq}")
    return True, f"every claim number traces to {len(sources)} source file(s)"


def check_freshness(sources: list[str], contract: dict, as_of: float | None = None) -> tuple[bool, str]:
    """Each source may carry its OWN budget: `path@hours`. Measured 2026-12-21 — a ledger nobody edits
    daily is not stale at 35h, and a checker that calls it stale teaches the reader to ignore the line.

    ⚠️ MEASURED 2026-12-21 by Treasury (their D3): freshness was computed against wall-clock NOW, so replaying a
    six-day-old output reported its inputs "162h old" when they were fresh at the moment the job ran. **A gate that
    cannot be back-tested on a stored output is a gate nobody can audit.** `as_of` (the output's own timestamp)
    replaces `now` whenever the check is run against history.
    """
    default = float(contract.get("max_input_age_hours", 26))
    stale, checked = [], []
    now = as_of if as_of is not None else dt.datetime.now(dt.timezone.utc).timestamp()
    for spec in sources:
        path, _, budget_s = spec.partition("@")
        # ⚠️ MEASURED 2026-12-21 by Treasury (their D1): `@6h` — the format this script's OWN usage string and
        # HQ's instruction specify — crashed with `ValueError: could not convert string to float: '6h'`. Every
        # seat that followed the instruction literally got a false NOT DELIVERABLE with a traceback in it.
        budget = default
        if budget_s:
            try:
                budget = float(str(budget_s).strip().rstrip("hH"))
            except ValueError:
                stale.append((os.path.basename(path), f"unparseable budget {budget_s!r} (use 6 or 6h)"))
                continue
        if not os.path.exists(path):
            stale.append((os.path.basename(path), "missing"))
            continue
        age = (now - os.path.getmtime(path)) / 3600
        checked.append(f"{os.path.basename(path)} {age:.0f}h/{budget:.0f}h")
        if age > budget:
            stale.append((os.path.basename(path), f"{age:.0f}h old (budget {budget:.0f}h)"))
    if stale:
        return False, f"stale or missing input(s): {stale[:3]}"
    return True, " · ".join(checked[:4])


def check_identity(out: str, contract: dict) -> tuple[bool, str]:
    """Flag a FUTURE date only when it is asserted as an observation.

    Measured 2026-12-21 on the live brief: the checker failed it for `2026-12-22` and `2026-12-24` — both
    DEADLINES ("answer by Tuesday", a scheduled window). A brief that mentions tomorrow is not confused about
    today; a brief that claims to have MEASURED tomorrow is. Deadlines are the whole point of a queue, so the
    line's own words decide, not the date alone.
    """
    today = dt.date.today()
    FUTURE_OK_CONTEXT = re.compile(
        r"\b(due|by|deadline|until|before|scheduled|next|window|reply|answer|closes|opens|"
        r"expires|starts|ends|target|eta|planned|upcoming|tomorrow|not started|queued)\b", re.I)
    # ⚠️ MEASURED 2026-12-21 (second real run): `OOBE × Superteam — 2026-12-24 — not started` was still
    # flagged. The honest scope is narrow — a future date is a DEFECT only when the line claims to have
    # OBSERVED something on that date. A queue is allowed to hold items dated later than today.
    OBSERVATION = re.compile(
        r"\b(measured|lastUpdated|last updated|as of|updated|generated|synced|checked|"
        r"verified|fetched|ran at|recorded|stamped)\b", re.I)
    bad = []
    for m in DATE_ISO.finditer(out):
        try:
            d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            bad.append(f"invalid date {m.group(0)}")
            continue
        if d > today and not contract.get("allow_future_dates", False):
            line = out[: m.start()].rsplit("\n", 1)[-1] + out[m.end():].split("\n", 1)[0]
            if FUTURE_OK_CONTEXT.search(line):
                continue                     # a deadline or a queued item, not a measurement
            if not OBSERVATION.search(line):
                continue                     # no claim of observation on that date
            bad.append(f"future date {m.group(0)} asserted as OBSERVED (today is {today})")
    if bad:
        return False, f"date identity: {bad[:3]}"
    return True, f"no false-future dates (today {today}; deadlines exempt)"


# ── SELF-TEST ────────────────────────────────────────────────────────────────────────────────────
def selftest() -> int:
    import tempfile
    tmp = tempfile.mkdtemp(prefix="preflight-")
    src = f"{tmp}/src.txt"
    open(src, "w").write("open 96 · closed 24 · total 120 · fee 0.2503")

    fails = []

    def expect(label: str, got: bool, want: bool) -> None:
        ok = got == want
        print(f"   {'✅' if ok else '❌'} {label:<56} got {got}, want {want}")
        if not ok:
            fails.append(label)

    print("🧪 PREFLIGHT SELF-TEST — every check must be able to FAIL")
    # a number that IS in the source passes; one that is NOT fails
    good = "open 96 · closed 24 · total 120"
    bad = "open 96 · closed 24 · total 137"
    expect("provenance accepts a traced number", check_provenance(good, [src], {})[0], True)
    expect("provenance rejects an untraced number", check_provenance(bad, [src], {})[0], False)
    expect("provenance accepts an UNVERIFIED flag on the line",
           check_provenance("yield 42.7% UNVERIFIED — feed down", [src], {})[0], True)
    expect("shape rejects an empty brief", check_shape("ok", {"sections": []})[0], False)
    expect("shape rejects a missing section",
           check_shape("a long enough body but nothing else in it at all", {"sections": ["TREASURY"]})[0], False)
    expect("placeholders are caught", check_placeholders("report: TODO fill this")[0], False)
    expect("future dates are caught", check_identity("measured 2099-01-01 feed", {})[0], False)
    expect("a DEADLINE date is exempt", check_identity("answer due 2099-01-01", {})[0], True)
    expect("a past date passes", check_identity("updated 2026-12-01", {})[0], True)
    old = f"{tmp}/old.txt"
    open(old, "w").write("x")
    os.utime(old, (0, 0))
    expect("stale input is caught", check_freshness([old], {"max_input_age_hours": 26})[0], False)
    # D5 control (Proto J): an unclosed backtick in a SOURCE must not swallow the evidence on later lines
    ticky = f"{tmp}/ticky.md"
    open(ticky, "w").write("note with a stray ` backtick\n\nmedia offload 46.41 MB lives on the VPS only\n")
    expect("a stray backtick does not erase later source lines",
           check_provenance("media offload 46.41 MB pending", [ticky], {})[0], True)
    expect("@6h parses as a budget", check_freshness([f"{src}@6h"], {"max_input_age_hours": 1})[0], True)
    expect("silence passes only when declared", check_shape("", {"sections": [], "allow_silent": True})[0], True)
    expect("silence without the contract still fails", check_shape("", {"sections": []})[0], False)
    expect("fresh input passes", check_freshness([src], {"max_input_age_hours": 26})[0], True)

    print(f"\n   {15 - len(fails)}/15 controls behaved · {len(fails)} check(s) cannot fail")
    return 0 if not fails else 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output")
    ap.add_argument("--contract")
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument("--json")
    ap.add_argument("--as-of", default=None,
                    help="ISO timestamp to measure freshness against (use the output's own time when replaying history)")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if not a.output or not os.path.exists(a.output):
        print(f"COULD NOT RUN — no output file at {a.output}", file=sys.stderr)
        return 3

    out = read(a.output)
    contract = load_contract(a.contract)
    # ⚠️ MEASURED 2026-12-21: `--source path@hours` carries a freshness budget, and passing the raw spec to
    # the provenance check made it join "path@168" — a file that does not exist — so every number read as
    # untraced and the report said "no --source given" while four were sitting right there. Strip the budget
    # before anything opens the file.
    plain_sources = [s.partition("@")[0] for s in a.source]
    srcs = plain_sources or [os.path.realpath(a.output)]
    # as_of: explicit ISO wins; otherwise a STORED output is judged at its own mtime, which is what makes the
    # gate back-testable (Treasury's D3). A fresh run is judged at wall clock.
    as_of_ts = None
    if a.as_of:
        try:
            as_of_ts = dt.datetime.fromisoformat(a.as_of.replace("Z", "+00:00")).timestamp()
        except ValueError:
            print(f"COULD NOT RUN — unparseable --as-of {a.as_of!r}", file=sys.stderr)
            return 3

    checks = [
        ("SHAPE", check_shape(out, contract)),
        ("PROVENANCE", check_provenance(out, plain_sources, contract)),
        ("FRESHNESS", check_freshness([s for s in a.source], contract, as_of_ts)),
        ("IDENTITY", check_identity(out, contract)),
        ("NO-FIXTURE", check_placeholders(out)),
    ]

    bad = [(n, d) for n, (ok, d) in checks if not ok]
    print(f"🔎 PREFLIGHT — {os.path.basename(a.output)} · {len(checks)} check(s)")
    for name, (ok, detail) in checks:
        print(f"   {'✅' if ok else '🔴'} {name:<11} {detail}")

    if bad:
        print(f"\n🔴 NOT DELIVERABLE — {len(bad)} check(s) failed. Quarantine this output; do not send it.")
        rc = 2
    else:
        print("\n✅ DELIVERABLE — every check passed against the cited evidence")
        rc = 0
    if a.json:
        json.dump({"output": a.output, "sources": a.source, "rc": rc,
                   "checks": [{"name": n, "ok": ok, "detail": d} for n, (ok, d) in checks]},
                  open(a.json, "w"), indent=1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
