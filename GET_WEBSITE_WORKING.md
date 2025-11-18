# How to Get exueed.com Working

## Step-by-Step Guide

### Step 1: Deploy the API Service

You have two options:

#### Option A: Deploy to Google Cloud Run (Recommended for Production)

```bash
# 1. Make sure you're in the project directory
cd /Users/aysha/Desktop/eX-ingest

# 2. Build and deploy to Cloud Run
gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="OPENAI_API_KEY=your_openai_key,QDRANT_URL=your_qdrant_url,QDRANT_API_KEY=your_qdrant_key,NEO4J_URI=your_neo4j_uri,NEO4J_USER=neo4j,NEO4J_PASSWORD=your_neo4j_password" \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300
```

After deployment, you'll get a URL like: `https://exueed-api-xxxxx-uc.a.run.app`

#### Option B: Run Locally (For Testing)

```bash
cd /Users/aysha/Desktop/eX-ingest

# Make sure your .env file has all the required variables:
# OPENAI_API_KEY=...
# QDRANT_URL=...
# QDRANT_API_KEY=...
# NEO4J_URI=...
# NEO4J_USER=neo4j
# NEO4J_PASSWORD=...

# Run the API service
python3 api_service.py
```

The API will run on `http://localhost:8000` (but remember, frontend should use production URL).

### Step 2: Verify API is Working

Test your API endpoint:

```bash
# Test the root endpoint
curl https://your-api-url.com/

# Test search endpoint
curl -X POST https://your-api-url.com/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 5}'

# Test stats endpoint
curl https://your-api-url.com/api/stats
```

### Step 3: Integrate Frontend Components into exueed.com

#### 3.1: Copy Frontend Components

Copy the tab components to your exueed.com frontend:

```bash
# If your exueed.com frontend is in a different location, copy the components
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/SearchTab.tsx /path/to/exueed.com/frontend/src/app/search/page.tsx
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/AgentTab.tsx /path/to/exueed.com/frontend/src/app/agent/page.tsx
cp /Users/aysha/Desktop/eX-ingest/frontend_examples/PatientComparisonTab.tsx /path/to/exueed.com/frontend/src/app/patient-comparison/page.tsx
```

#### 3.2: Set Environment Variable

In your exueed.com frontend, create or update `.env.local`:

```bash
# .env.local
API_URL=https://exueed-api-794803318556.us-central1.run.app
# Or your deployed API URL
```

#### 3.3: Update Navigation/Routing

Make sure your website has navigation to the three tabs:

```typescript
// In your layout or navigation component
<nav>
  <a href="/search">Search</a>
  <a href="/agent">Agent</a>
  <a href="/patient-comparison">Patient Comparison</a>
</nav>
```

### Step 4: Update API URL in Components

If you deployed to a different URL, update the API_URL in each component:

**SearchTab.tsx:**
```typescript
const API_URL = process.env.API_URL || 'https://your-actual-api-url.com';
```

**AgentTab.tsx:**
```typescript
const API_URL = process.env.API_URL || 'https://your-actual-api-url.com';
```

**PatientComparisonTab.tsx:**
```typescript
const API_URL = process.env.API_URL || 'https://your-actual-api-url.com';
```

### Step 5: Test Each Tab

1. **Search Tab**: 
   - Go to `/search`
   - Enter a query like "prostate cancer treatment"
   - Select a cancer type (optional)
   - Click "Search"
   - Should show results from your vector database

2. **Agent Tab**:
   - Go to `/agent`
   - Ask a question like "What are treatment options for prostate cancer?"
   - Should get an AI response with sources

3. **Patient Comparison Tab**:
   - Go to `/patient-comparison`
   - Enter patient details (age, cancer type, treatment)
   - Click "Find Matching Documents"
   - Should show matching clinical trials

### Step 6: Troubleshooting

#### API Not Responding
- Check if API is deployed and running
- Verify environment variables are set correctly
- Check Cloud Run logs: `gcloud run services logs read exueed-api`

#### CORS Errors
- Make sure `https://exueed.com` is in the CORS allow_origins list in `api_service.py`
- Verify the API URL matches what's in your frontend

#### No Results from Search
- Verify Qdrant has data: Run `python3 check_embeddings.py`
- Check if cancer type filter matches your data
- Verify Qdrant URL and API key are correct

#### Agent Not Responding
- Check OpenAI API key is valid
- Verify Qdrant connection is working
- Check API logs for errors

### Quick Start Checklist

- [ ] API service deployed to Cloud Run (or running)
- [ ] API URL obtained and working (test with curl)
- [ ] Frontend components copied to exueed.com
- [ ] Environment variable `API_URL` set in frontend
- [ ] Navigation/routing set up for 3 tabs
- [ ] Qdrant database has embeddings (run `python3 check_embeddings.py`)
- [ ] Neo4j database is accessible
- [ ] Test each tab works

### Example: Full Integration

If your exueed.com uses Next.js App Router:

```typescript
// app/layout.tsx
export default function RootLayout({ children }) {
  return (
    <html>
      <body>
        <nav>
          <a href="/search">Search</a>
          <a href="/agent">Agent</a>
          <a href="/patient-comparison">Compare</a>
        </nav>
        {children}
      </body>
    </html>
  )
}

// app/search/page.tsx - Use SearchTab.tsx component
// app/agent/page.tsx - Use AgentTab.tsx component  
// app/patient-comparison/page.tsx - Use PatientComparisonTab.tsx component
```

### Need Help?

1. **Check API logs**: `gcloud run services logs read exueed-api --limit 50`
2. **Test API directly**: Use curl commands above
3. **Verify database connections**: Run `python3 test_setup.py`
4. **Check frontend console**: Open browser DevTools to see errors

Your website should now be fully functional with all three tabs connected to your vector database!

