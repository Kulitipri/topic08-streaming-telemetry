#!/usr/bin/env bash
# Tạo lưu lượng qua router: test-traffic.sh [thuan|nguoc] [giây] [tốc độ]
source "$(dirname "$0")/lib.sh"
huong="${1:-thuan}"; giay="${2:-60}"; tocdo="${3:-4M}"
case "$huong" in
  thuan) r=() ;;       # A -> B
  nguoc) r=(-R) ;;     # B -> A
  *) echo "Hướng phải là thuan hoặc nguoc" >&2; exit 1 ;;
esac
docker exec clab-topic08-host-a iperf3 -c 10.10.2.10 -t "$giay" -b "$tocdo" "${r[@]}"
