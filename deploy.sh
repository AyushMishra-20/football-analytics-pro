#!/bin/bash
# Deployment script for Football Analytics Pro

set -e

echo "🚀 Starting deployment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Build Docker image
echo "📦 Building Docker image..."
docker build -t football-analytics-pro:latest .

# Run container
echo "🐳 Starting container..."
docker run -d \
    --name football-analytics \
    -p 8501:8501 \
    -e FOOTBALL_DATA_API_KEY="${FOOTBALL_DATA_API_KEY:-}" \
    -e RAPID_API_KEY="${RAPID_API_KEY:-}" \
    --restart unless-stopped \
    football-analytics-pro:latest

echo "✅ Deployment complete! Access the app at http://localhost:8501"
echo "📊 View logs: docker logs -f football-analytics"
echo "🛑 Stop: docker stop football-analytics"
echo "🗑️  Remove: docker rm football-analytics"
