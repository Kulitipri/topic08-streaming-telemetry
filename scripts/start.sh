#!/usr/bin/env bash
# Dựng mạng ảo, chờ thông đường A -> B, rồi bật phần giám sát.
source "$(dirname "$0")/lib.sh"
[ -f .env ] || { echo "Chưa có .env, hãy chạy scripts/setup.sh trước." >&2; exit 1; }

if [ -z "$(docker ps -q -f name='^clab-topic08-srl$')" ]; then
  containerlab deploy -t "$TOPO"
else
  # Docker/VM khởi động lại thì container tự chạy lại nhưng mất dây eth1 và
  # cấu hình exec của host. Thiếu dây ở host nào thì dựng lại các node của lab.
  for h in host-a host-b; do
    if ! docker exec "clab-topic08-$h" ip link show eth1 >/dev/null 2>&1; then
      echo "clab-topic08-$h mất eth1, dựng lại lab..."
      containerlab deploy -t "$TOPO" --reconfigure
      break
    fi
  done
fi

echo "Chờ đường A -> B thông..."
ok=
for _ in $(seq 30); do
  docker exec clab-topic08-host-a ping -c1 -W1 10.10.2.10 >/dev/null 2>&1 && { ok=1; break; }
  sleep 2
done
[ -n "$ok" ] || { echo "Sau 60 giây A vẫn không ping được B." >&2; exit 1; }

docker compose up -d --quiet-pull
# Nạp cả thay đổi trong thư mục cấu hình đã bind-mount khi stack đang chạy.
docker compose exec -T prometheus promtool check config /etc/prometheus/prometheus.yml
docker compose kill -s SIGHUP prometheus
echo "Grafana: http://localhost:3000   Prometheus: http://localhost:9090"
