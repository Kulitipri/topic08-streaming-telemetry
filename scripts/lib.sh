# Dùng chung cho các script; không chạy trực tiếp.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Trên macOS: chạy lại chính script này trong máy ảo OrbStack.
if [ "$(uname)" = Darwin ]; then
  exec orb -m "${TOPIC08_VM:-topic08}" bash "$REPO/scripts/$(basename "$0")" "$@"
fi

# OrbStack mang DOCKER_HOST của macOS vào máy ảo; địa chỉ đó không dùng được ở đây.
case "${DOCKER_HOST:-}" in unix:///Users/*) unset DOCKER_HOST ;; esac

# Thư mục chạy của Containerlab để ngoài repo (chứa khoá TLS, file runtime).
export CLAB_LABDIR_BASE="$HOME/.topic08-lab"
mkdir -p "$CLAB_LABDIR_BASE"
TOPO="$REPO/lab/topology.clab.yml"
cd "$REPO"
