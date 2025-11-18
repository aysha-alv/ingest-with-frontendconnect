#!/bin/bash

# Quick Frontend Setup Script

set -e

FRONTEND_DIR="/Users/aysha/Desktop/CAP/CDS-Capstone/exueed-production/frontend"
COMPONENTS_DIR="/Users/aysha/Desktop/eX-ingest/frontend_examples"
API_URL="https://exueed-api-4mb2et4raa-uc.a.run.app"

echo "🚀 Setting up Frontend Connection..."
echo ""

# Check if frontend directory exists
if [ ! -d "$FRONTEND_DIR" ]; then
    echo "❌ Frontend directory not found: $FRONTEND_DIR"
    echo "Please update FRONTEND_DIR in this script to point to your frontend location"
    exit 1
fi

cd "$FRONTEND_DIR"

echo "📝 Step 1: Creating .env.local..."
cat > .env.local << EOF
API_URL=$API_URL
EOF
echo "✅ Created .env.local with API_URL=$API_URL"
echo ""

echo "📦 Step 2: Installing dependencies..."
if [ -f "package.json" ]; then
    npm install axios 2>/dev/null || echo "⚠️  axios might already be installed"
else
    echo "⚠️  No package.json found. Make sure you're in the right directory."
fi
echo ""

echo "📁 Step 3: Copying components..."
mkdir -p src/app/search
mkdir -p src/app/agent
mkdir -p src/app/patient-comparison

cp "$COMPONENTS_DIR/SearchTab.tsx" src/app/search/page.tsx
cp "$COMPONENTS_DIR/AgentTab.tsx" src/app/agent/page.tsx
cp "$COMPONENTS_DIR/PatientComparisonTab.tsx" src/app/patient-comparison/page.tsx

echo "✅ Copied components:"
echo "   - src/app/search/page.tsx"
echo "   - src/app/agent/page.tsx"
echo "   - src/app/patient-comparison/page.tsx"
echo ""

echo "✅ Frontend setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Update navigation in layout.tsx to include links to /search, /agent, /patient-comparison"
echo "2. Start dev server: npm run dev"
echo "3. Test each tab at:"
echo "   - http://localhost:3000/search"
echo "   - http://localhost:3000/agent"
echo "   - http://localhost:3000/patient-comparison"
echo ""
echo "🔍 To test API connection first, run:"
echo "   cd /Users/aysha/Desktop/eX-ingest && ./test_api_connection.sh"

