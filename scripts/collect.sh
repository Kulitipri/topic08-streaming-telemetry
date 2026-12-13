#!/usr/bin/env bash
# Thu bằng chứng mới từ stack hiện hành; mỗi lần tạo thư mục riêng.
source "$(dirname "$0")/lib.sh"
out="$(mktemp -d "$REPO/evidence/run-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")"
echo "$out"
date -u > "$out/utc.txt"
{
  uname -smr
  cat /etc/os-release
  lscpu
  free -h
  df -h "$REPO"
  docker version --format '{{.Server.Version}}'
  docker compose version
  containerlab version
  docker info --format 'storage={{.Driver}} root={{.DockerRootDir}}'
  docker image ls --format '{{.Repository}}:{{.Tag}} {{.Size}}'
  docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}' | grep -E '^(topic08-|clab-topic08-)'
} > "$out/environment.txt"
docker exec clab-topic08-host-a ip route get 10.10.2.10 > "$out/route.txt"
docker exec clab-topic08-host-a ping -c 3 10.10.2.10 > "$out/ping.txt"
# Container gNMIc đã nhận thông tin xác thực qua Compose.
gnmi() {
  docker compose exec -T gnmic /app/gnmic --address 172.20.8.11:57400 --skip-verify --encoding json_ietf "$@"
}
gnmi capabilities > "$out/capabilities.txt"
gnmi get --path '/interface[name=ethernet-1/1]/statistics/in-octets' > "$out/get.json"
timeout 17 docker compose exec -T gnmic /app/gnmic --address 172.20.8.11:57400 --skip-verify --encoding json_ietf subscribe \
  --path '/interface[name=ethernet-1/1]/statistics/in-octets' --mode stream \
  --stream-mode sample --sample-interval 5s > "$out/stream.txt" || { rc=$?; [[ $rc == 124 ]] || exit "$rc"; }
test -s "$out/stream.txt"
docker exec clab-topic08-host-a snmpwalk -On -v2c -c public 172.20.8.11 .1.3.6.1.2.1.31.1.1.1.1 > "$out/ifName.txt"
curl -fsS http://localhost:9804/metrics | grep -E '^srl_interface_(statistics_(in|out)_(octets|packets)|oper_state)' > "$out/metrics.txt"
curl -fsS http://localhost:9090/api/v1/targets > "$out/targets.json"
curl -fsSG http://localhost:3000/api/datasources/proxy/uid/prometheus/api/v1/query \
  --data-urlencode 'query=srl_interface_oper_state' > "$out/grafana-query.json"
python3 - "$out" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
health = {t["labels"]["job"]: t["health"] for t in json.loads((p/"targets.json").read_text())["data"]["activeTargets"]}
if any(health.get(j) != "up" for j in ("gnmic","snmp")):
    sys.exit("Target cần UP: " + str(health))
result = json.loads((p/"grafana-query.json").read_text())["data"]["result"]
if {s["metric"]["interface_name"] for s in result} != {"ethernet-1/1","ethernet-1/2"}:
    sys.exit("Grafana chưa trả đủ hai cổng")
PY
