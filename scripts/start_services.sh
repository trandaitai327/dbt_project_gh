#!/bin/bash
# Script để khởi động lại các dịch vụ sau khi nâng cấp

set -e

echo "🚀 Đang khởi động các dịch vụ..."

# Khởi động docker-compose services
cd "$(dirname "$0")/.."
echo "📦 Khởi động docker-compose services..."
docker-compose up -d

# Khởi động các containers độc lập (nếu cần)
echo "📦 Khởi động các containers độc lập..."
# Uncomment nếu cần khởi động các containers này
# docker start postgres 2>/dev/null || true
# docker start airbyte-abctl-control-plane 2>/dev/null || true

# Kiểm tra trạng thái
echo "⏳ Đợi services khởi động..."
sleep 5

echo "✅ Kiểm tra trạng thái containers..."
docker-compose ps

echo ""
echo "✅ Các dịch vụ đã được khởi động!"
echo "💡 Kiểm tra logs: docker-compose logs -f"

