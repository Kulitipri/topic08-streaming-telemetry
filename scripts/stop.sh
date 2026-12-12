#!/usr/bin/env bash
# Tắt giám sát và mạng ảo. Dữ liệu Prometheus/Grafana (volume) được giữ lại.
source "$(dirname "$0")/lib.sh"
docker compose down
containerlab destroy -t "$TOPO" --cleanup
