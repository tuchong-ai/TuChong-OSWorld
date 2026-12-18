#!/bin/bash
# Build osworld-v3-base + all five public task images from the fixed
# Debian snapshot. Requires Docker (linux/arm64 is the certified architecture)
# and network access to snapshot.debian.org.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
docker build -f common/Dockerfile -t osworld-v3-base:1.0.0 common/
for pair in "01:task_01_vendor_reconciliation" "02:task_02_incident_postmortem" "03:task_03_order_exceptions" "04:task_04_workshop_scheduling" "05:task_05_inbox_triage"; do
  i="${pair%%:*}"; d="${pair##*:}"
  docker build -f "tasks/$d/environment/Dockerfile" -t "osw-v3-task_${i}:latest" "tasks/$d/environment/"
done
echo "Built osworld-v3-base:1.0.0 and osw-v3-task_01..task_05:latest"
