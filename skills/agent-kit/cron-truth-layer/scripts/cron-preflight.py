#!/usr/bin/env python3
"""cron-preflight.py — a cron job must be able to FAIL ITS OWN OUTPUT before it delivers it.

Jordan, 2026-12-21: *"Cron jobs that can verify they are accurate before deploying, or catching errors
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

THREE RULES ADDED 2026-12-23 (build-queue 175, each found by a seat on its own board):

LIVE READS (Treasury's D4). A number taken from an RPC/API has no file behind it. It may be cited in the
  OUTPUT itself, as a class with its own obligations:
      LIVE <method>@<age> <ISO timestamp>       e.g.  LIVE eth_getBalance@0h 2026-12-23T18:04:00Z
  The citation MUST carry the timestamp it was read at, and a claim older than that stamp allows is a
  STALE live read and fails: `@0h` allows the read to be up to `live_grace_hours` (default 1h) old.
  A number with no file and no LIVE citation is still a claim, and "it came from the chain" is still not
  a citation.

SELF-CITATION (Arthur). Declaring the job's own previous output as a `--source` turned PROVENANCE green on
  the very number it was supposed to trace. A source that IS the deliverable — same realpath, or identical
  content — is now REFUSED, never traced. A gate that accepts its own output as evidence proves nothing.

FUTURE DATES (Treasury). `fomc-watch` and `upcoming` exist to assert dates that have not happened yet. A
  contract may DECLARE the exemption: `"future_date_ok": true` (the whole job is a forward-looking digest)
  or `"future_date_ok": ["fomc-watch", "upcoming"]` (only lines carrying one of those markers). UNDECLARED
  future dates asserted as observations still fail — silence is not an exemption.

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
# `LIVE <method>@<age>` — the live-read citation class (Treasury's D4). `age` is `Nh`/`Nm` or an ISO stamp.
LIVE_CITE = re.compile(r"\bLIVE\s+([A-Za-z][\w.:/-]*)@(\S+)")
ISO_TS = re.compile(r"\b(20\d{2}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)\b")
# The fleet vocabulary for `future_date_ok` (Treasury: the two jobs that exist to assert future dates).
FUTURE_DATE_VOCAB = ("fomc-watch", "upcoming")


def load_contract(path: str | None) -> dict:
    """A contract is what the job PROMISES. Defaults are deliberately strict."""
    base = {
        "sections": [],              # headings that must appear
        "max_input_age_hours": 26,   # freshness budget for cited sources
        "allow_future_dates": False, # legacy global switch; prefer the declared future_date_ok below
        "future_date_ok": False,     # declared exemption: true (whole job) or ["fomc-watch", "upcoming"]
        "live_grace_hours": 1.0,     # how old a LIVE read may be beyond the age it claims
        "numbers_must_trace": True,  # every number must appear in a source, be a valid LIVE read, or be marked UNVERIFIED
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


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def check_self_citation(out: str, sources: list[str], output_path: str | None = None) -> tuple[bool, str]:
    """Refuse a source that IS the deliverable (measured 2026-12-21, Arthur).

    Arthur declared the job's own previous output as a `--source` and PROVENANCE went green on the exact
    number it was supposed to trace. Evidence that is the claim cannot corroborate the claim. Two shapes
    are refused: the same file by realpath (a `--source` pointing at `--output`, or a symlink to it), and
    identical content under a different name (yesterday's output copied forward, which is the same move).

    The 120-char floor on containment is deliberate: short outputs legitimately appear inside real sources
    (the selftest's own fixture cites `open 96 · closed 24 · total 120` out of a longer ledger), so only a
    SUBSTANTIAL deliverable found verbatim inside its "source" counts as the deliverable wearing a hat.
    """
    if not sources:
        return True, "no --source declared"
    out_norm = _norm(out)
    out_real = os.path.realpath(output_path) if output_path else None
    hits: list[str] = []
    for spec in sources:
        path = spec.partition("@")[0]
        name = os.path.basename(path) or path
        if out_real and os.path.realpath(path) == out_real:
            hits.append(f"{name} is the job's own output path")
            continue
        body = _norm(read(path))
        if not body or not out_norm:
            continue
        if body == out_norm:
            hits.append(f"{name} has content identical to the output")
        elif len(out_norm) >= 120 and out_norm in body:
            hits.append(f"{name} contains the output verbatim ({len(out_norm)} chars)")
    if hits:
        return False, ("SELF-CITATION — " + "; ".join(hits[:3]) +
                       " — a source must be independent of the deliverable it is used to prove")
    return True, f"{len(sources)} source(s) independent of the output"


def _parse_ts(text: str) -> dt.datetime | None:
    t = text.strip()
    if t.endswith(("Z", "z")):
        t = t[:-1] + "+00:00"
    try:
        d = dt.datetime.fromisoformat(t)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def _parse_age_claim(claim: str) -> float | None:
    """`0h` → 0.0, `6h` → 6.0, `90m` → 1.5. Anything else is not an age claim."""
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([hHmM]?)", claim.strip())
    if not m:
        return None
    n = float(m.group(1))
    return n / 60.0 if m.group(2).lower() == "m" else n


def live_checks(out: str, contract: dict, ref_ts: float | None = None
                ) -> tuple[set[int], list[str], list[str]]:
    """Validate `LIVE <method>@<age>` citations (Treasury's D4, accepted as a class 2026-12-23).

    A live read has no file behind it, so it is cited in the output — and a citation owes the reader the
    time it was taken. `@0h` is a CLAIM about freshness, not a description; the stamp on the same line is
    the evidence. If the stamp says the read is older than the claim allows, the number is stale and the
    output is not deliverable. Returns (line indexes cited live, problems, verified descriptions).
    """
    grace = float(contract.get("live_grace_hours", 1.0))
    now = ref_ts if ref_ts is not None else dt.datetime.now(dt.timezone.utc).timestamp()
    lines: set[int] = set()
    problems: list[str] = []
    verified: list[str] = []
    for m in LIVE_CITE.finditer(out):
        method, claim = m.group(1), m.group(2)
        idx = out.count("\n", 0, m.start())
        line = out.split("\n")[idx]
        claimed = _parse_age_claim(claim)
        stamp = _parse_ts(claim) if claimed is None else None
        if claimed is None and stamp is None:
            problems.append(f"LIVE {method}@{claim}: unreadable claim "
                            f"(use `LIVE {method}@0h` plus an ISO timestamp, or an ISO timestamp as the claim)")
            continue
        if stamp is None:
            found = ISO_TS.search(line)
            stamp = _parse_ts(found.group(1)) if found else None
        if stamp is None:
            problems.append(f"LIVE {method}@{claim}: no read timestamp on the line — a live read must carry "
                            f"the time it was taken (add e.g. 2026-12-23T18:04:00Z)")
            continue
        if claimed is None:
            claimed = 0.0          # an explicit stamp asserts the read happened at that moment
        age = (now - stamp.timestamp()) / 3600.0
        if age < -grace:
            problems.append(f"LIVE {method}: read stamp {stamp.isoformat()} is in the FUTURE "
                            f"({-age:.1f}h ahead) — a read cannot predate its citation")
            continue
        if age > claimed + grace:
            problems.append(f"LIVE {method}@{claim}: STALE — the number is {age:.1f}h old and the citation "
                            f"claims {claimed:.1f}h (grace {grace:.1f}h)")
            continue
        lines.add(idx)
        verified.append(f"{method} {age:.1f}h≤{claimed:.1f}h")
    return lines, problems, verified


def future_date_ok(contract: dict) -> tuple[bool, list[str]]:
    """Read the DECLARED future-date exemption: `future_date_ok` (or `future-date-ok`) in the contract.

    `true` exempts the whole job (a forward-looking digest such as fomc-watch); a list/CSV of markers
    exempts only lines carrying one of them. Undeclared is not an exemption — that is the point: a job
    that asserts future dates must SAY it does.
    """
    raw = contract.get("future_date_ok", contract.get("future-date-ok", False))
    if raw is True:
        return True, []
    if not raw:
        return False, []
    if isinstance(raw, str):
        tags = [t.strip().lower() for t in re.split(r"[,\s]+", raw) if t.strip()]
    elif isinstance(raw, (list, tuple, set, frozenset)):
        tags = [str(t).strip().lower() for t in raw if str(t).strip()]
    else:
        return bool(raw), []
    return bool(tags), tags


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


def check_provenance(out: str, sources: list[str], contract: dict,
                     output_path: str | None = None,
                     ref_ts: float | None = None) -> tuple[bool, str]:
    """Every number must be re-derivable from a cited source, a VALID live read, or explicitly UNVERIFIED.

    Order matters and is the point: self-citation is refused before any tracing happens (otherwise the
    deliverable proves itself), and a failed LIVE citation fails the check before the file corpus is even
    read (a stale live read is not made fresh by a file that happens to contain the same digits).
    """
    if not contract.get("numbers_must_trace", True):
        return True, "provenance disabled by contract"

    self_ok, self_detail = check_self_citation(out, sources, output_path)
    if not self_ok:
        return False, self_detail

    live_lines, live_problems, live_verified = live_checks(out, contract, ref_ts)
    if live_problems:
        return False, f"LIVE citation failed — {live_problems[0]}" + (
            f" (+{len(live_problems) - 1} more)" if len(live_problems) > 1 else "")

    corpus = "\n".join(mask_nonclaims(read(s.partition("@")[0])) for s in sources)
    if not corpus.strip() and not live_verified:
        return False, "no --source given (and no LIVE read), so no number in this output can be traced"

    scan = mask_nonclaims(out)
    if live_lines:
        # A line that carries a VALID live citation is evidence in its own right; its numbers are checked
        # against the read stamp above, not against a file. mask_nonclaims never adds or removes newlines,
        # so the line indexes are still aligned.
        scan_parts = scan.split("\n")
        for idx in live_lines:
            if 0 <= idx < len(scan_parts):
                scan_parts[idx] = " "
        scan = "\n".join(scan_parts)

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
        return False, (f"{len(set(untraced))} number(s) in the output do not appear in any cited source, "
                       f"carry no valid LIVE citation, and are not marked UNVERIFIED: {uniq}")
    live_note = f" · {len(live_verified)} LIVE read(s) within claim" if live_verified else ""
    return True, f"every claim number traces to {len(sources)} source file(s){live_note}"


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
    if not sources:
        # 2026-12-23: this used to fall back to the OUTPUT's own mtime in main(), so a job with no --source
        # reported its freshness as perfect — the file-level version of the self-citation this gate now
        # refuses. No inputs means nothing to age, and PROVENANCE already fails unless a LIVE read is cited.
        return True, "no --source declared — no inputs to age"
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


def check_annotate(specs: list[str], contract: dict, as_of: float | None = None,
                   also_hard: set | None = None) -> list[str]:
    """ANNOTATE-ONLY sources (bq174): measured, printed, and NEVER a veto.

    A human-progress input — the exam ledger, an answer sheet — can only change when a HUMAN sits down and
    does work. Its age still says something about the job's inputs, so it is measured and stated; but the
    thing it says is "nobody studied", and a gate that silences the daily instruction because nobody
    studied hides the very reason to study. So this class reports and never reds.

    Three deliberate limits, so the soft class cannot become a hole:
      · the annotate paths are named ONE BY ONE by the caller (`--annotate-source`) — there is no global
        "trust everything" switch (P5);
      · they still join the PROVENANCE corpus, so a number may trace to them but NOT to nothing (P3);
      · a path given as both `--source` and `--annotate-source` is softened ONCE, and the line says so —
        a stale duplicate must never silently win, and the log must show what was softened.
    """
    default = float(contract.get("max_input_age_hours", 26))
    now = as_of if as_of is not None else dt.datetime.now(dt.timezone.utc).timestamp()
    also_hard = also_hard or set()
    out: list[str] = []
    for spec in specs:
        path, _, budget_s = spec.partition("@")
        name = os.path.basename(path)
        note = " (also given as --source: annotate wins)" if os.path.realpath(path) in also_hard else ""
        budget = default
        if budget_s:
            try:
                budget = float(str(budget_s).strip().rstrip("hH"))
            except ValueError:
                out.append(f"✅ ANNOTATE    {name} budget {budget_s!r} unparseable — annotate-only "
                           f"(not a veto){note}")
                continue
        if not os.path.exists(path):
            out.append(f"✅ ANNOTATE    {name} absent — annotate-only (not a veto){note}")
            continue
        age = (now - os.path.getmtime(path)) / 3600
        if age > budget:
            out.append(f"✅ ANNOTATE    {name} {age:.0f}h/{budget:.0f}h — human-progress input, "
                       f"annotate-only (not a veto: only a human refreshes it){note}")
        else:
            out.append(f"✅ ANNOTATE    {name} {age:.0f}h/{budget:.0f}h — within budget{note}")
    return out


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
    # ✅ ADDED 2026-12-23 (Treasury): `fomc-watch` and `upcoming` exist to assert dates that have not
    # happened — an FOMC calendar stamped "updated 2027-01-27" is correct, not confused about today. The
    # exemption is DECLARED in the contract (`future_date_ok: true` for the whole job, or a list of line
    # markers), because a job that asserts the future must say so. Undeclared stays a failure.
    declared, tags = future_date_ok(contract)
    bad = []
    for m in DATE_ISO.finditer(out):
        try:
            d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            bad.append(f"invalid date {m.group(0)}")
            continue
        if d > today and not contract.get("allow_future_dates", False):
            line = out[: m.start()].rsplit("\n", 1)[-1] + out[m.end():].split("\n", 1)[0]
            if declared and (not tags or any(t in line.lower() for t in tags)):
                continue                     # the job declared it asserts future dates, and this line proves it
            if FUTURE_OK_CONTEXT.search(line):
                continue                     # a deadline or a queued item, not a measurement
            if not OBSERVATION.search(line):
                continue                     # no claim of observation on that date
            bad.append(f"future date {m.group(0)} asserted as OBSERVED (today is {today}"
                       f"{'; no future_date_ok declared' if not declared else ''})")
    if bad:
        return False, f"date identity: {bad[:3]}"
    scope = ("future-date-ok declared" + (f" [{', '.join(tags)}]" if tags else " [whole job]")) \
        if declared else "future-date-ok NOT declared"
    return True, f"no false-future dates (today {today}; deadlines exempt; {scope})"


# ── SELF-TEST ────────────────────────────────────────────────────────────────────────────────────
def selftest() -> int:
    import tempfile
    tmp = tempfile.mkdtemp(prefix="preflight-")
    src = f"{tmp}/src.txt"
    open(src, "w").write("open 96 · closed 24 · total 120 · fee 0.2503")

    fails = []
    ran = [0]

    def expect(label: str, got: bool, want: bool) -> None:
        ok = got == want
        ran[0] += 1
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

    # ── bq174 controls: annotate-only is a SOFTER CLASS, not a hole ──────────────────────────────
    anno = f"{tmp}/career-progress.json"
    open(anno, "w").write('{"done": {"C0": {}}, "attempts": [], "bank": {"questions": 82}}')
    os.utime(anno, (0, 0))                       # 393h+ stale against every budget
    a_lines = check_annotate([f"{anno}@168"], {})
    expect("annotate: a stale human input is NOT a veto",
           bool(a_lines) and "\U0001F534" not in "".join(a_lines), True)
    expect("annotate: the stale age is still stated as annotate-only",
           "h/168h" in a_lines[0] and "annotate-only" in a_lines[0], True)
    expect("annotate: an absent file annotates, never fails",
           "absent" in check_annotate([f"{tmp}/nope.json@26"], {})[0], True)
    expect("annotate: an unparseable budget annotates, never fails",
           "unparseable" in check_annotate([f"{anno}@six"], {})[0], True)
    expect("annotate: a path in both classes is disclosed",
           "also given as --source" in check_annotate([f"{src}@26"], {}, None, {os.path.realpath(src)})[0],
           True)
    # paired control: a path that is ONLY annotate must NOT carry the duplication note, or the disclosure
    # is noise on every line (measured on the first live run, 2026-12-23).
    expect("annotate: a pure annotate path gets no duplicate note",
           "also given as --source" in check_annotate([f"{anno}@168"], {}, None, set())[0], False)
    expect("annotate: its numbers still trace through PROVENANCE",
           check_provenance("question bank: 82 questions", [anno], {})[0], True)
    # the paired control: the SAME staleness on a hard source still reds (P4 — nothing was softened globally)
    expect("the same stale file as a hard source still reds",
           check_freshness([f"{anno}@168"], {})[0], False)

    # ── RULE 1 · SELF-CITATION (Arthur, 2026-12-21) ────────────────────────────────────────────────
    # A deliverable that cites itself used to go GREEN on its own numbers. Both shapes must be refused.
    deliverable = ("TREASURY SNAPSHOT · open 96 · closed 24 · total 120 · fee 0.2503 · "
                   "wallet 4.31 SOL · venue Base · run 2026-12-23 · positions 3 · claims pending 7")
    out_path = f"{tmp}/brief.txt"
    open(out_path, "w").write(deliverable)
    copy_path = f"{tmp}/yesterday.txt"
    open(copy_path, "w").write(deliverable)
    wrapped = f"{tmp}/wrapped.md"
    open(wrapped, "w").write("archive index\n\n" + deliverable + "\n\nend of archive\n")
    expect("a source that IS the output path is refused",
           check_provenance(deliverable, [out_path], {}, output_path=out_path)[0], False)
    expect("a source with identical content is refused",
           check_provenance(deliverable, [copy_path], {}, output_path=out_path)[0], False)
    expect("the output found verbatim inside a source is refused",
           check_provenance(deliverable, [wrapped], {}, output_path=out_path)[0], False)
    expect("an independent source still passes",
           check_provenance("total 120", [src], {}, output_path=out_path)[0], True)
    expect("a SHORT output inside a real source is not self-citation",
           check_provenance(good, [src], {}, output_path=out_path)[0], True)

    # ── RULE 2 · LIVE CITATION CLASS (Treasury, D4) ────────────────────────────────────────────────
    ref = dt.datetime(2026, 12, 23, 18, 30, tzinfo=dt.timezone.utc).timestamp()
    fresh = "wallet LIVE eth_getBalance@0h 2026-12-23T18:20:00Z · balance 4.31 SOL"
    stale = "wallet LIVE eth_getBalance@0h 2026-12-23T12:00:00Z · balance 4.31 SOL"
    stamp_ok = "wallet LIVE eth_getBalance@2026-12-23T18:28:00Z · balance 4.31 SOL"
    expect("a fresh LIVE read passes with no file behind it",
           check_provenance(fresh, [], {}, ref_ts=ref)[0], True)
    expect("a STALE LIVE read fails",
           check_provenance(stale, [], {}, ref_ts=ref)[0], False)
    expect("a LIVE read with no read timestamp fails",
           check_provenance("wallet LIVE eth_getBalance@0h · balance 4.31 SOL", [], {}, ref_ts=ref)[0], False)
    expect("a LIVE read dated in the future fails",
           check_provenance("wallet LIVE eth_getBalance@0h 2026-12-23T23:00:00Z · balance 4.31 SOL",
                            [], {}, ref_ts=ref)[0], False)
    expect("an ISO stamp may BE the claim",
           check_provenance(stamp_ok, [], {}, ref_ts=ref)[0], True)
    expect("LIVE does not license uncited numbers on other lines",
           check_provenance(fresh + "\nopen 96 closed 24", [], {}, ref_ts=ref)[0], False)
    expect("LIVE does not disturb file tracing",
           check_provenance(fresh + "\ntotal 120", [src], {}, ref_ts=ref)[0], True)
    expect("LIVE keeps existing citation classes working",
           check_provenance(good, [src], {}, ref_ts=ref)[0], True)

    # ── RULE 3 · DECLARED FUTURE-DATE EXEMPTION (Treasury) ─────────────────────────────────────────
    fomc = "fomc-watch schedule updated 2099-03-18"
    expect("an UNDECLARED future date asserted as observed fails",
           check_identity(fomc, {})[0], False)
    expect("a declared future-date-ok tag passes",
           check_identity(fomc, {"future_date_ok": ["fomc-watch"]})[0], True)
    expect("the hyphenated key works too",
           check_identity(fomc, {"future-date-ok": "fomc-watch,upcoming"})[0], True)
    expect("a whole-job declaration passes",
           check_identity(fomc, {"future_date_ok": True})[0], True)
    expect("the exemption is SCOPED to the declared tag",
           check_identity("ledger updated 2099-03-18", {"future_date_ok": ["fomc-watch", "upcoming"]})[0], False)
    expect("an upcoming line passes when declared",
           check_identity("upcoming meeting stamped 2099-03-18", {"future_date_ok": ["upcoming"]})[0], True)
    expect("past dates are unaffected by the exemption",
           check_identity("updated 2026-12-01", {"future_date_ok": True})[0], True)

    print(f"\n   {ran[0] - len(fails)}/{ran[0]} controls behaved · {len(fails)} check(s) cannot fail")
    return 0 if not fails else 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output")
    ap.add_argument("--contract")
    ap.add_argument("--source", action="append", default=[])
    # bq174: a source whose content can only change when a HUMAN does work. Measured and printed;
    # never enters `bad`. Declared per path at the call site — there is no "annotate everything" switch.
    ap.add_argument("--annotate-source", action="append", default=[],
                    help="path[@hours] whose staleness is ANNOTATED, never a veto (human-progress inputs)")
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
    # ⚠️ 2026-12-23: the old `srcs = plain_sources or [os.path.realpath(a.output)]` fallback pointed the
    # freshness check at the deliverable itself, so a job with no --source was always "fresh" — the same
    # self-citation this gate now refuses in PROVENANCE. Removed; no sources means nothing to age.
    # as_of: explicit ISO wins; otherwise a STORED output is judged at its own mtime, which is what makes the
    # gate back-testable (Treasury's D3). A fresh run is judged at wall clock.
    as_of_ts = None
    if a.as_of:
        try:
            as_of_ts = dt.datetime.fromisoformat(a.as_of.replace("Z", "+00:00")).timestamp()
        except ValueError:
            print(f"COULD NOT RUN — unparseable --as-of {a.as_of!r}", file=sys.stderr)
            return 3
    # LIVE reads are judged at the same instant the output is judged: --as-of when replaying history, else
    # the output's own write time (identical to wall clock for a fresh run, auditable for a stored one).
    live_ref = as_of_ts if as_of_ts is not None else os.path.getmtime(a.output)

    # ── bq174 · ANNOTATE-ONLY SOURCES ───────────────────────────────────────────────────────────
    # A path named as an annotate source must NOT also age the hard FRESHNESS check: otherwise the same
    # file vetoes in one column and is excused in the other, and the excuse is a lie. Annotate wins —
    # once — and its line discloses the duplication so the run log shows what was softened.
    plain_annotate = [s.partition("@")[0] for s in a.annotate_source]
    anno_paths = {os.path.realpath(p) for p in plain_annotate}
    hard_paths = {os.path.realpath(s.partition("@")[0]) for s in a.source}
    hard_source = [s for s in a.source if os.path.realpath(s.partition("@")[0]) not in anno_paths]
    # Annotate sources are CITED evidence: a number may trace to them, but nothing is exempt from
    # tracing (P3). They join the corpus; they never join `bad`.
    corpus = plain_sources + plain_annotate

    checks = [
        ("SHAPE", check_shape(out, contract)),
        ("PROVENANCE", check_provenance(out, corpus, contract,
                                        output_path=a.output, ref_ts=live_ref)),
        ("FRESHNESS", check_freshness([s for s in hard_source], contract, as_of_ts)),
        ("IDENTITY", check_identity(out, contract)),
        ("NO-FIXTURE", check_placeholders(out)),
    ]
    # `hard_paths` (not `anno_paths`) is what the disclosure needs: the note must fire only when a path is
    # in BOTH classes. Measured 2026-12-23 on the first live run: passing the annotate set itself made every
    # annotate line claim "also given as --source", which is a disclosure that discloses nothing.
    annotate = check_annotate(a.annotate_source, contract, as_of_ts, hard_paths)

    bad = [(n, d) for n, (ok, d) in checks if not ok]
    print(f"🔎 PREFLIGHT — {os.path.basename(a.output)} · {len(checks)} check(s)"
          + (f" + {len(annotate)} annotate-only" if annotate else ""))
    for name, (ok, detail) in checks:
        print(f"   {'✅' if ok else '🔴'} {name:<11} {detail}")
    # ✅ on purpose: cron-verify.sh receipts every ✅/🔴 line it sees, and an annotation that leaves no
    # receipt is an annotation nobody can audit. The word STALE/hours stays in the detail so it cannot
    # be misread as fresh.
    for line in annotate:
        print(f"   {line}")

    if bad:
        print(f"\n🔴 NOT DELIVERABLE — {len(bad)} check(s) failed. Quarantine this output; do not send it.")
        rc = 2
    else:
        print("\n✅ DELIVERABLE — every check passed against the cited evidence")
        rc = 0
    if a.json:
        json.dump({"output": a.output, "sources": a.source, "rc": rc,
                   "annotate_sources": a.annotate_source, "annotate": annotate,
                   "checks": [{"name": n, "ok": ok, "detail": d} for n, (ok, d) in checks]},
                  open(a.json, "w"), indent=1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
