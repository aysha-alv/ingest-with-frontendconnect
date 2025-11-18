# Quick Deploy - Connect exueed.com to Your API

## TL;DR - Fastest Way

### 1. Deploy API to GCP Cloud Run (5 minutes)

```bash
# Install gcloud CLI if needed
# Then deploy:
gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="QDRANT_URL=https://78a6e055-65a0-45d8-80b4-1ef77e18b973.us-east4-0.gcp.cloud.qdrant.io:6333,QDRANT_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.SCAN44zmF9A9BKCck5gtogUpO7GOJaD2hZYJdKtt0to,NEO4J_URI=bolt://localhost:7687,NEO4J_USER=neo4j,NEO4J_PASSWORD=your_password,OPENAI_API_KEY=your_key"
```

**You'll get a URL like:** `https://exueed-api-xxxxx-uc.a.run.app`

### 2. Update Frontend (exueed.com)

In your frontend code, point to the API:

```javascript
const API_BASE = 'https://exueed-api-xxxxx-uc.a.run.app';

// Search
fetch(`${API_BASE}/api/search`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'prostate cancer treatment' })
});

// Chat
fetch(`${API_BASE}/api/chat`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'What are treatment options?' })
});
```

### 3. Done! ✅

Your frontend can now query embeddings via the API.

## Qdrant Cloud Privacy

**Your cluster is PRIVATE** - requires API key to access.

**To share with teammates:**
1. Share QDRANT_URL and QDRANT_API_KEY
2. They use `view_chunks.py` script
3. They can view/search but NOT modify (read-only)

**Test teammate access:**
```bash
python view_chunks.py view --limit 10
python view_chunks.py search "prostate cancer"
```

## Files Created

- ✅ `view_chunks.py` - For teammates to view chunks
- ✅ `DEPLOYMENT_GUIDE.md` - Full deployment instructions
- ✅ `TEAM_ACCESS.md` - Guide for teammates
- ✅ `Dockerfile` - For containerized deployment

