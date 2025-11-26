# #!/bin/bash

# echo "==================================="
# echo "Document Collaboration System"
# echo "==================================="
# echo ""

# # Check if Docker is running
# if ! docker info > /dev/null 2>&1; then
#     echo "❌ Docker is not running. Please start Docker first."
#     exit 1
# fi

# echo "✅ Docker is running"
# echo ""

# # Create storage directory
# mkdir -p ./storage

# # Stop and remove existing containers
# echo "🧹 Cleaning up old containers..."
# docker-compose down -v

# # Build and start containers
# echo ""
# echo "🚀 Starting services..."
# docker-compose up -d --build

# # Wait for services to be healthy
# echo ""
# echo "⏳ Waiting for services to be ready..."
# sleep 10

# # Check service status
# echo ""
# echo "📊 Service Status:"
# docker-compose ps

# echo ""
# echo "==================================="
# echo "Services are ready!"
# echo "==================================="
# echo ""
# echo "📝 API Documentation: http://localhost:8000/docs"
# echo "🔧 Collabora Admin: http://localhost:9980/browser/dist/admin/admin.html"
# echo "   Username: admin"
# echo "   Password: admin123"
# echo ""
# echo "To view logs: docker-compose logs -f"
# echo "To stop: docker-compose down"
# echo "==================================="

#!/bin/bash

echo "========================================="
echo "  Starting Collabora Online Server"
echo "========================================="
echo ""

# Kiểm tra Docker
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running!"
    echo "Please start Docker Desktop first."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Dừng container cũ nếu có
if [ "$(docker ps -aq -f name=collabora-online)" ]; then
    echo "🧹 Stopping old Collabora container..."
    docker stop collabora-online 2>/dev/null
    docker rm collabora-online 2>/dev/null
fi

# Pull latest image
echo "📥 Pulling latest Collabora image..."
docker pull collabora/code:latest

# Khởi động Collabora
echo ""
echo "🚀 Starting Collabora Online..."
docker-compose -f docker-compose-collabora.yml up -d

# Đợi container khởi động
echo ""
echo "⏳ Waiting for Collabora to be ready..."
sleep 15

# Kiểm tra status
echo ""
if [ "$(docker ps -q -f name=collabora-online -f status=running)" ]; then
    echo "✅ Collabora Online is running!"
    echo ""
    echo "========================================="
    echo "  Collabora Online Information"
    echo "========================================="
    echo "🌐 Server URL: http://localhost:9980"
    echo "🔧 Admin Console: http://localhost:9980/browser/dist/admin/admin.html"
    echo "   Username: admin"
    echo "   Password: admin123"
    echo ""
    echo "📊 WOPI Discovery: http://localhost:9980/hosting/discovery"
    echo ""
    echo "========================================="
    echo "  Useful Commands"
    echo "========================================="
    echo "View logs:    docker logs -f collabora-online"
    echo "Stop server:  docker stop collabora-online"
    echo "Restart:      docker restart collabora-online"
    echo "Remove:       docker-compose -f docker-compose-collabora.yml down"
    echo "========================================="
else
    echo "❌ Failed to start Collabora Online"
    echo "Check logs: docker logs collabora-online"
    exit 1
fi