#!/bin/bash
# cron-verify.sh — run a job's output through preflight BEFORE it is delivered.
#
# <the user>, 2026-12-21: "Cron jobs that can verify they are accurate before deploying, or catching errors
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
CONTRACT=""
while [ $# -gt 0 ]; do
  case "$1" in
    --sources)  SOURCES="$2"; shift 2 ;;
    --contract) CONTRACT="$2"; shift 2 ;;
    --)         shift; break ;;
    *)          break ;;
  esac
done

[ $# -gt 0 ] || { echo "🔴 cron-verify($SLUG): no command given"; exit 3; }

QDIR="/opt/data/backups/cron-quarantine"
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
[ -n "$CONTRACT" ] && ARGS+=(--contract "$CONTRACT")

REPORT=$(python3 <profile>/scripts/cron-preflight.py --output "$OUT" "${ARGS[@]}" 2>&1)
prc=$?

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
