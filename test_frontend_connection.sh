#!/bin/bash

# Test Frontend Connection and API Integration

FRONTEND_URL="https://exueed-frontend-4mb2et4raa-uc.a.run.app"
API_URL="https://exueed-api-4mb2et4raa-uc.a.run.app"

echo "🔍 Testing Frontend and API Connection..."
echo ""

echo "1️⃣  Testing Frontend Status..."
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$FRONTEND_URL/" 2>&1)
if [ "$FRONTEND_STATUS" = "200" ]; then
    echo "   ✅ Frontend is accessible (HTTP $FRONTEND_STATUS)"
else
    echo "   ❌ Frontend returned HTTP $FRONTEND_STATUS"
fi
echo ""

echo "2️⃣  Testing API Status..."
API_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL/" 2>&1)
if [ "$API_STATUS" = "200" ]; then
    echo "   ✅ API is accessible (HTTP $API_STATUS)"
else
    echo "   ❌ API returned HTTP $API_STATUS"
fi
echo ""

echo "3️⃣  Testing API Search Endpoint..."
SEARCH_RESPONSE=$(curl -s -X POST "$API_URL/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 1}' 2>&1)

if echo "$SEARCH_RESPONSE" | grep -q "results"; then
    echo "   ✅ Search endpoint working"
    echo "   Sample response: $(echo "$SEARCH_RESPONSE" | python3 -c "import sys, json; d=json.load(sys.stdin); print(f\"Found {len(d.get('results', []))} results\")" 2>/dev/null || echo "Response received")"
else
    echo "   ❌ Search endpoint error:"
    echo "   $SEARCH_RESPONSE" | head -5
fi
echo ""

echo "4️⃣  Testing Frontend Pages..."
for page in "/" "/search" "/agent" "/patient-comparison"; do
    PAGE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$FRONTEND_URL$page" 2>&1)
    if [ "$PAGE_STATUS" = "200" ]; then
        echo "   ✅ $page (HTTP $PAGE_STATUS)"
    else
        echo "   ❌ $page (HTTP $PAGE_STATUS)"
    fi
done
echo ""

echo "5️⃣  Summary..."
echo "   Frontend URL: $FRONTEND_URL"
echo "   API URL: $API_URL"
echo ""
if [ "$FRONTEND_STATUS" = "200" ] && [ "$API_STATUS" = "200" ]; then
    echo "   ✅ Both frontend and API are running!"
    echo ""
    echo "   🌐 Test in browser:"
    echo "   - $FRONTEND_URL/search"
    echo "   - $FRONTEND_URL/agent"
    echo "   - $FRONTEND_URL/patient-comparison"
else
    echo "   ⚠️  Some services may not be fully operational"
fi

