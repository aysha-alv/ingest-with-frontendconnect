#!/bin/bash
# Startup script for Cloud Run
# Model will be loaded lazily on first request to avoid blocking startup

set -e

echo "🚀 Starting API server..."
echo "   Model will be loaded on first request (lazy loading)"
PORT=${PORT:-8000}
echo "   Listening on port $PORT"
exec uvicorn api_service:app --host 0.0.0.0 --port $PORT --timeout-keep-alive 300 --log-level info

