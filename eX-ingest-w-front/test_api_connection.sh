#!/bin/bash

# Quick API Connection Test

API_URL="https://exueed-api-4mb2et4raa-uc.a.run.app"

echo "🔍 Testing API Connection..."
echo "API URL: $API_URL"
echo ""

echo "1️⃣  Testing root endpoint..."
curl -s "$API_URL/" | python3 -m json.tool
echo ""

echo "2️⃣  Testing stats endpoint..."
curl -s "$API_URL/api/stats" | python3 -m json.tool 2>&1 | head -20
echo ""

echo "3️⃣  Testing search endpoint..."
curl -s -X POST "$API_URL/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 3}' | python3 -m json.tool 2>&1 | head -30
echo ""

echo "✅ API connection test complete!"
echo ""
echo "If all tests pass, your API is ready for frontend connection."

