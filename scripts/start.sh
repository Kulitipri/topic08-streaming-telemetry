#!/usr/bin/env bash
# Dựng mạng ảo, chờ thông đường A -> B, rồi bật phần giám sát.
source "$(dirname "$0")/lib.sh"
[ -f .env ] || { echo "Chưa có .env, hãy chạy scripts/setup.sh trước." >&2; exit 1; }

case "${1:-}" in
  ""|--reconfigure|--monitoring-only) ;;
  *) echo "Cách chạy: start.sh [--reconfigure|--monitoring-only]" >&2; exit 2 ;;
esac

# Gắn dấu vết lần deploy với chính container router, tránh dùng dấu của lab cũ.
digest_files() {
  find "$@" -type f -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum | sha256sum | cut -d' ' -f1
}
router_id=$(docker ps -aq -f name='^clab-topic08-srl$' --no-trunc)
lab_digest=$(digest_files lab/topology.clab.yml lab/configs)
stamp="$CLAB_LABDIR_BASE/topic08-deployed.sha256"
mode=${1:-}
deploy=()
if [[ -z $router_id && $mode != --monitoring-only ]]; then
  deploy=(deploy)
elif [[ $mode == --reconfigure ]]; then
  deploy=(deploy --reconfigure)
else
  if [[ $mode == --monitoring-only ]]; then
    echo "Chỉ cập nhật giám sát trên lab đang chạy."
  elif [[ $(cat "$stamp" 2>/dev/null || true) != "$router_id $lab_digest" ]]; then
    echo "Cấu hình lab đã đổi hoặc lần dựng trước chưa có dấu xác nhận. Dùng --monitoring-only để giữ router, hoặc --reconfigure để dựng lại các node từ lab/." >&2
    exit 1
  fi
  for host in host-a host-b; do
    # Phân biệt mất dây sau VM restart với lỗi truy cập Docker.
    links=$(docker exec "clab-topic08-$host" ls -1 /sys/class/net)
    if ! grep -qx eth1 <<< "$links"; then
      if [[ $mode == --monitoring-only ]]; then
        echo "$host thiếu eth1; cần dựng lại lab." >&2
        exit 1
      fi
      echo "$host thiếu eth1 sau khi khởi động, dựng lại topology đã xác nhận."
      deploy=(deploy --reconfigure)
      break
    fi
  done
fi

if (( ${#deploy[@]} )); then
  containerlab "${deploy[@]}" -t "$TOPO"
  router_id=$(docker inspect --format '{{.Id}}' clab-topic08-srl)
  tmp_stamp=$(mktemp "$stamp.XXXXXX")
  printf '%s %s\n' "$router_id" "$lab_digest" > "$tmp_stamp"
  mv "$tmp_stamp" "$stamp"
fi

echo "Chờ đường A -> B thông..."
ok=
for _ in $(seq 30); do
  docker exec clab-topic08-host-a ping -c1 -W1 10.10.2.10 >/dev/null 2>&1 && { ok=1; break; }
  sleep 2
done
[ -n "$ok" ] || { echo "Sau 60 giây A vẫn không ping được B." >&2; exit 1; }

python3 scripts/lab_security.py router
TOPIC08_GNMIC_DIGEST=$(digest_files configs/gnmic "$CLAB_LABDIR_BASE/clab-topic08/.tls/ca/ca.pem")
TOPIC08_GRAFANA_DIGEST=$(digest_files grafana/provisioning)
export TOPIC08_GNMIC_DIGEST TOPIC08_GRAFANA_DIGEST
docker compose up -d --quiet-pull
# Nạp cả thay đổi trong thư mục cấu hình đã bind-mount khi stack đang chạy.
docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
since=$(date +%s.%N)
docker compose kill -s SIGHUP prometheus
python3 "$REPO/scripts/check_telemetry.py" ready "$since"
echo "Grafana: http://localhost:3000   Prometheus: http://localhost:9090"
