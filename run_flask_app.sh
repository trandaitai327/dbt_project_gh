#!/bin/bash
# Script helper để chạy Flask Dashboard Config App

set -eo pipefail

REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
SRC_DIR="$REPO_ROOT/src"
cd "$SRC_DIR" || exit 1

# Nạp .env ở root repo (POSTGRES_*, DASHBOARD_CONFIG_*, DASHBOARD_AUTH_*, …)
if [[ -f "$REPO_ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1090
  source "$REPO_ROOT/.env"
  set +a
fi

# Đảm bảo src/ trong PYTHONPATH để `import config` luôn hoạt động
export PYTHONPATH="${SRC_DIR}${PYTHONPATH:+:$PYTHONPATH}"
# Ghi đè FLASK_APP cũ còn trong shell từ session trước
export FLASK_APP=dashboard_config_app:create_app

if command -v flask >/dev/null 2>&1; then
  exec flask run --host=0.0.0.0 --port=5000
else
  exec python3 -m flask run --host=0.0.0.0 --port=5000
fi
