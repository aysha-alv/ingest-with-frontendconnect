#!/bin/bash
# Startup script for Cloud Run
# Model is already downloaded in Docker image, just load it

set -e

echo "🔄 Loading PubMedBERT model from cache..."
python3 -c "from sentence_transformers import SentenceTransformer; print('Loading model from cache...'); model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext'); print('✅ Model loaded successfully')"

echo "🚀 Starting API server..."
PORT=${PORT:-8000}
echo "   Listening on port $PORT"
exec uvicorn api_service:app --host 0.0.0.0 --port $PORT --timeout-keep-alive 300 --log-level info

