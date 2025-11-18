#!/bin/bash
# Quick Start Script for Embedding Pipeline and API Service

echo "🚀 Exueed Embedding Pipeline Quick Start"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check .env file
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Please create one with:"
    echo "   - OPENAI_API_KEY"
    echo "   - NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD"
    echo "   - GCP_BUCKET_NAME"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check Neo4j connection
echo "🔍 Checking Neo4j connection..."
python3 -c "
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv
load_dotenv()
try:
    driver = GraphDatabase.driver(
        os.getenv('NEO4J_URI', 'bolt://localhost:7687'),
        auth=(os.getenv('NEO4J_USER', 'neo4j'), os.getenv('NEO4J_PASSWORD'))
    )
    driver.verify_connectivity()
    print('✓ Neo4j connection successful')
    driver.close()
except Exception as e:
    print('✗ Neo4j connection failed:', e)
    print('  Make sure Neo4j is running and credentials are correct')
    exit(1)
" || exit 1

echo ""
echo "📊 Starting embedding pipeline..."
echo "   This will load documents from GCP bucket and create embeddings"
echo ""

# Run embedding pipeline
python3 embed_documents.py --gcp

echo ""
echo "✅ Embedding pipeline complete!"
echo ""
echo "🌐 To start the API service, run:"
echo "   python3 api_service.py"
echo ""
echo "   Or with uvicorn:"
echo "   uvicorn api_service:app --host 0.0.0.0 --port 8000 --reload"
echo ""

