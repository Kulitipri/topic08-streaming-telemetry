#!/usr/bin/env bash
# Cài công cụ còn thiếu (Ubuntu/Debian) và tạo .env. Chạy một lần.
source "$(dirname "$0")/lib.sh"

if ! command -v docker >/dev/null || ! command -v containerlab >/dev/null; then
  tmp="$(mktemp)"; curl -fsSL https://containerlab.dev/setup -o "$tmp"
  command -v docker >/dev/null || bash "$tmp" install-docker
  command -v containerlab >/dev/null || bash "$tmp" install-containerlab
  sudo groupadd -f docker; sudo groupadd -rf clab_admins
  sudo usermod -aG docker,clab_admins "$USER"
  echo "Đã cài xong. Hãy mở lại terminal rồi chạy lại scripts/setup.sh."; exit 0
fi

if [ ! -f .env ]; then
  pw="$(od -An -N12 -tx1 /dev/urandom | tr -d ' \n')"
  sed "s/^GRAFANA_ADMIN_PASSWORD=.*/GRAFANA_ADMIN_PASSWORD=$pw/" .env.example > .env
  chmod 600 .env
  echo "Đã tạo .env"
fi
docker --version; docker compose version; containerlab version | grep -i "version:"
echo "Sẵn sàng. Chạy tiếp: scripts/start.sh"
