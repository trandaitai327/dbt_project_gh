#!/bin/bash
# Script để tạm dừng tất cả các dịch vụ để nâng cấp hệ thống

set -e

echo "🛑 Đang dừng các dịch vụ..."

# Dừng docker-compose services
cd "$(dirname "$0")/.."
echo "📦 Dừng docker-compose services..."
docker-compose stop

# Dừng các containers độc lập
echo "📦 Dừng các containers độc lập..."
docker stop unwrap-smt-smtp-service-1 postgres airbyte-abctl-control-plane 2>/dev/null || true

# Kiểm tra
echo "✅ Kiểm tra containers còn chạy..."
if [ "$(docker ps -q)" ]; then
    echo "⚠️  Vẫn còn containers đang chạy:"
    docker ps
else
    echo "✅ Tất cả containers đã được dừng!"
fi

echo ""
echo "🎯 Các dịch vụ đã được tạm dừng. Bạn có thể nâng cấp hệ thống."
echo "💡 Để khởi động lại, chạy: ./scripts/start_services.sh"

