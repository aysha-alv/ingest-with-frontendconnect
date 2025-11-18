# Connect Frontend and Test - Step by Step

## Prerequisites

✅ Your API is deployed at: `https://exueed-api-4mb2et4raa-uc.a.run.app`
✅ Your database has 14,257 chunks in Qdrant
✅ Your Neo4j has 3,885 documents with relationships

## Step 1: Navigate to Your Frontend

```bash
cd /Users/aysha/Desktop/CAP/CDS-Capstone/exueed-production/frontend
```

## Step 2: Set API URL

Create or update `.env.local` in your frontend directory:

```bash
# Create .env.local file
cat > .env.local << EOF
API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
EOF
```

Or manually create `.env.local` with:
```
API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
```

## Step 3: Update Frontend Components

### Option A: Replace Existing Pages (Recommended)

If you already have pages, replace them:

```bash
# Backup existing pages (optional)
mkdir -p backup
cp src/app/agent/page.tsx backup/ 2>/dev/null || true
cp src/app/knowledge/page.tsx backup/ 2>/dev/null || true

# Copy new components
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/SearchTab.tsx src/app/search/page.tsx
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/AgentTab.tsx src/app/agent/page.tsx
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/PatientComparisonTab.tsx src/app/patient-comparison/page.tsx
```

### Option B: Create New Pages

If pages don't exist:

```bash
# Create directories
mkdir -p src/app/search
mkdir -p src/app/agent
mkdir -p src/app/patient-comparison

# Copy components
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/SearchTab.tsx src/app/search/page.tsx
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/AgentTab.tsx src/app/agent/page.tsx
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/PatientComparisonTab.tsx src/app/patient-comparison/page.tsx
```

## Step 4: Update Navigation

Update your `layout.tsx` or navigation component to include links to all three tabs:

```typescript
// In src/app/layout.tsx or your navigation component
<nav>
  <a href="/">Home</a>
  <a href="/search">Search</a>
  <a href="/agent">Agent</a>
  <a href="/patient-comparison">Compare</a>
</nav>
```

## Step 5: Install Dependencies (If Needed)

```bash
cd /Users/aysha/Desktop/CAP/CDS-Capstone/exueed-production/frontend
npm install axios
```

## Step 6: Start Development Server

```bash
npm run dev
```

The frontend should start at `http://localhost:3000`

## Step 7: Test Each Tab

### Test 1: Search Tab
1. Go to `http://localhost:3000/search`
2. Enter query: "prostate cancer treatment"
3. Select cancer type: "prostate" (optional)
4. Click "Search"
5. **Expected**: Should show results from your 14,257 chunks

### Test 2: Agent Tab
1. Go to `http://localhost:3000/agent`
2. Ask: "What are treatment options for prostate cancer?"
3. Click "Send"
4. **Expected**: Should get AI response with sources from your database

### Test 3: Patient Comparison Tab
1. Go to `http://localhost:3000/patient-comparison`
2. Enter:
   - Age: 70
   - Cancer Type: prostate
   - Treatment Modality: radiation therapy (optional)
3. Click "Find Matching Documents"
4. **Expected**: Should show matching clinical trials

## Step 8: Check Browser Console

Open browser DevTools (F12) and check:
- **Console tab**: Look for any errors
- **Network tab**: Check if API calls are successful (status 200)

## Troubleshooting

### API Calls Failing

**Check API URL:**
```bash
# Test API directly
curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats
```

**Check CORS:**
- Make sure `https://exueed.com` is in CORS allow_origins
- For local testing, you might need to temporarily add `http://localhost:3000` to CORS

### No Results Showing

1. **Check Qdrant connection:**
   ```bash
   cd /Users/aysha/Desktop/eX-ingest
   python3 check_embeddings.py
   ```

2. **Check API logs:**
   ```bash
   gcloud run services logs read exueed-api --limit 50
   ```

### Component Errors

If you see TypeScript errors:
```bash
# Make sure axios is installed
npm install axios

# Check for missing dependencies
npm install
```

## Quick Test Script

Create a test script to verify API connection:

```bash
# test_api_connection.sh
#!/bin/bash

API_URL="https://exueed-api-4mb2et4raa-uc.a.run.app"

echo "Testing API Connection..."
echo ""

echo "1. Root endpoint:"
curl -s "$API_URL/" | python3 -m json.tool
echo ""

echo "2. Stats endpoint:"
curl -s "$API_URL/api/stats" | python3 -m json.tool
echo ""

echo "3. Search endpoint:"
curl -s -X POST "$API_URL/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 3}' | python3 -m json.tool
```

## Production Deployment

Once everything works locally:

1. **Build frontend:**
   ```bash
   npm run build
   ```

2. **Deploy to your hosting** (Vercel, Netlify, etc.)

3. **Update production environment variable:**
   - Set `API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app` in your hosting platform

## Checklist

- [ ] Frontend directory located
- [ ] `.env.local` created with API_URL
- [ ] Components copied to frontend
- [ ] Navigation updated
- [ ] Dependencies installed (`npm install`)
- [ ] Dev server started (`npm run dev`)
- [ ] Search tab tested
- [ ] Agent tab tested
- [ ] Patient comparison tab tested
- [ ] Browser console checked for errors
- [ ] API calls working (Network tab)

## Need Help?

If something doesn't work:
1. Check browser console for errors
2. Check API logs: `gcloud run services logs read exueed-api --limit 50`
3. Test API directly: `curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats`
4. Verify Qdrant has data: `python3 check_embeddings.py`

