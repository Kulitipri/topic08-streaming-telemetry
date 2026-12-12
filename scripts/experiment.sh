#!/usr/bin/env bash
# Đo trên chính VM đang chạy Prometheus.
source "$(dirname "$0")/lib.sh"
exec python3 "$REPO/scripts/experiment.py"
