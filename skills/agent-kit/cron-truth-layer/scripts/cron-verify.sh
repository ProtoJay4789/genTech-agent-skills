#!/bin/bash
# cron-verify.sh — run a job's output through preflight BEFORE it is delivered.
#
# Jordan, 2026-12-21: "Cron jobs that can verify they are accurate before deploying, or catching errors
# before I do."
#
# The shape of every cron failure we have shipped is the same: the job produced a plausible report, the
# report was delivered, and the reader discovered it was wrong. This wrapper puts a gate where the pipe
# already is:
#
#   run the job  →  capture its output  →  preflight it against cited sources
#                →  pass: print it (the cron delivers it)
#                →  fail: print the FAILURE instead, and keep the bad output in quarantine
#
# A failed preflight does not hide the work — it reports what the job produced AND why it cannot be trusted,
# which is more useful than either silence or a confident wrong number.
#
# USAGE
#   cron-verify.sh <slug> --sources "file@hours,file2@168" -- <command...>
#   cron-verify.sh <slug> --contract path.json --sources "…" -- <command…>
#
# EXIT  0 verified and printed · 2 produced but NOT deliverable · 3 could not run
set -u

SLUG="${1:?usage: cron-verify.sh <slug> --sources 'f@24,…' -- <cmd…>}"
shift
SOURCES=""
ANNOTATE=""
CONTRACT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --sources)          SOURCES="$2"; shift 2 ;;
    # bq174: human-progress inputs are measured and REPORTED, never a veto. Declared per path here, at
    # the call site — a job cannot ask for a softer gate in general, only for a named file.
    --annotate-sources) ANNOTATE="$2"; shift 2 ;;
    --contract)         CONTRACT="$2"; shift 2 ;;
    --)                 shift; break ;;
    *)                  break ;;
  esac
done

[ $# -gt 0 ] || { echo "🔴 cron-verify($SLUG): no command given"; exit 3; }

QDIR="/opt/data/backups/cron-quarantine"
RUNLOG="/opt/data/backups/cron-verify-runs.jsonl"
OUTDIR="/opt/data/backups/cron-output"
mkdir -p "$QDIR" "$OUTDIR"
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
OUT="$OUTDIR/${SLUG}-${STAMP}.txt"

"$@" > "$OUT" 2>"/tmp/${SLUG}.err"
rc=$?
if [ "$rc" -ne 0 ]; then
  echo "🔴 cron-verify($SLUG): the job itself exited $rc — no output can be trusted from a failed run"
  tail -3 "/tmp/${SLUG}.err" 2>/dev/null | sed 's/^/   /'
  cp "$OUT" "$QDIR/${SLUG}-${STAMP}-job-failed.txt" 2>/dev/null
  exit 2
fi

ARGS=()
if [ -n "$SOURCES" ]; then
  IFS=',' read -ra S <<< "$SOURCES"
  for s in "${S[@]}"; do ARGS+=(--source "$s"); done
fi
# bq174 — the annotate specs ride the same argv shape AND the receipt. `annotate:` in the run log is what
# makes a softened check auditable later: without it, a job that excused its own stale input leaves no trace.
LOGSRC="$SOURCES"
if [ -n "$ANNOTATE" ]; then
  IFS=',' read -ra A <<< "$ANNOTATE"
  for s in "${A[@]}"; do
    [ -n "$s" ] || continue
    ARGS+=(--annotate-source "$s")
    LOGSRC="${LOGSRC:+$LOGSRC,}annotate:$s"
  done
fi
[ -n "$CONTRACT" ] && ARGS+=(--contract "$CONTRACT")

REPORT=$(python3 /opt/data/profiles/gentech/scripts/cron-preflight.py --output "$OUT" "${ARGS[@]}" 2>&1)
prc=$?

# ── THE RECEIPT THAT OUTLIVES STDOUT (added 2026-12-21, Proto J's D6) ────────────────────────────────
# The preflight report only existed on stdout, and a cron's stdout may be trimmed to a preview — so the
# evidence a job was gated lived outside the gate. Same shape as brain-write.sh: append one machine-readable
# line per invocation, and echo the report to stderr so it also rides the cron log.
python3 - "$RUNLOG" "$SLUG" "$prc" "$LOGSRC" "$OUT" "$REPORT" <<'PY' 2>/dev/null || true
import json, os, sys, datetime
log, slug, rc, sources, out, report = sys.argv[1:7]
ok = [l for l in report.splitlines() if "✅" in l]
bad = [l for l in report.splitlines() if "🔴" in l]
try:
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "a") as f:
        f.write(json.dumps({"at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                            "slug": slug, "exit": int(rc), "sources": sources,
                            "output": out, "passed": [l.strip() for l in ok],
                            "failed": [l.strip() for l in bad]}) + "\n")
except Exception:
    pass
PY
printf '%s\n' "$REPORT" >&2

if [ "$prc" -eq 0 ]; then
  # verified: hand the job's own words to the delivery layer
  cat "$OUT"
  exit 0
fi

# NOT deliverable: keep the output, print the failure, and say where the bad copy lives.
Q="$QDIR/${SLUG}-${STAMP}.txt"
cp "$OUT" "$Q" 2>/dev/null
echo "🔴 $SLUG — produced output that FAILED its own preflight. Not delivered as fact."
printf '%s\n' "$REPORT" | sed 's/^/   /'
echo
echo "   ── what the job DID produce (unverified, quarantined at $Q) ──"
head -20 "$OUT" | sed 's/^/   | /'
exit 2
