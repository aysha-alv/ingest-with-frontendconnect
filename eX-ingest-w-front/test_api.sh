#!/bin/bash

# Test your deployed API

API_URL="https://exueed-api-4mb2et4raa-uc.a.run.app"

echo "Testing API at: $API_URL"
echo ""

echo "1. Testing root endpoint..."
curl -s "$API_URL/" | python3 -m json.tool
echo ""

echo "2. Testing stats endpoint..."
curl -s "$API_URL/api/stats" | python3 -m json.tool
echo ""

echo "3. Testing search endpoint..."
curl -s -X POST "$API_URL/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 3}' | python3 -m json.tool
echo ""

echo "✅ API tests complete!"

