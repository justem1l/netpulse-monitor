#!/usr/bin/env bash
set -euo pipefail

LOG_FILE="${1:-logs/monitor.log}"

if [[ ! -f "$LOG_FILE" ]]; then
  echo "Log file not found: $LOG_FILE"
  exit 1
fi

total_up=$(grep -c "status=UP" "$LOG_FILE" || true)
total_down=$(grep -c "status=DOWN" "$LOG_FILE" || true)

echo "=== NetPulse Log Summary ($LOG_FILE) ==="
echo "Total UP checks:   $total_up"
echo "Total DOWN checks: $total_down"
echo ""

if [[ "$total_down" -gt 0 ]]; then
  echo "--- Top Failing Targets ---"
  grep "status=DOWN" "$LOG_FILE" \
    | sed -n 's/.*target=\([^ ]*\).*/\1/p' \
    | sort | uniq -c | sort -rn
  echo ""
  echo "--- Last 10 Failures ---"
  grep "status=DOWN" "$LOG_FILE" | tail -n 10
else
  echo "No failures recorded."
fi
