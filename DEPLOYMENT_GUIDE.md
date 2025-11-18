# Deployment Guide - Connecting exueed.com to Your Embeddings

## Overview
This guide shows how to deploy the API service so that exueed.com can query your Qdrant Cloud embeddings and Neo4j database.

## Architecture

```
exueed.com (Frontend)
    ↓ HTTP/HTTPS
API Service (api_service.py)
    ↓
    ├─→ Qdrant Cloud (embeddings)
    └─→ Neo4j (relationships)
```

## Step 1: Deploy API Service

### Option A: Deploy to GCP Cloud Run (Recommended)

**Why Cloud Run:**
- ✅ Serverless (pay per request)
- ✅ Auto-scales
- ✅ HTTPS by default
- ✅ Easy to deploy
- ✅ Free tier available

**Deploy Steps:**

1. **Create Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY api_service.py .
COPY embed_documents.py .
COPY patient_comparison.py .

# Expose port
EXPOSE 8000

# Run API
CMD ["uvicorn", "api_service:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. **Deploy to Cloud Run:**
```bash
# Build and deploy
gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="QDRANT_URL=your_url,QDRANT_API_KEY=your_key,NEO4J_URI=bolt://your-neo4j,NEO4J_USER=neo4j,NEO4J_PASSWORD=your_password,OPENAI_API_KEY=your_key"
```

3. **Get your API URL:**
After deployment, you'll get a URL like:
```
https://exueed-api-xxxxx-uc.a.run.app
```

### Option B: Deploy to VM/Server

1. **SSH into your server**
2. **Clone repository and install dependencies:**
```bash
git clone <your-repo>
cd eX-ingest
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Set environment variables:**
```bash
# Create .env file with all credentials
nano .env
```

4. **Run with systemd (production):**
```bash
# Create service file
sudo nano /etc/systemd/system/exueed-api.service
```

```ini
[Unit]
Description=Exueed Oncology API
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/eX-ingest
Environment="PATH=/path/to/eX-ingest/venv/bin"
ExecStart=/path/to/eX-ingest/venv/bin/uvicorn api_service:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable exueed-api
sudo systemctl start exueed-api
```

### Option C: Use Existing Server (if you have one)

Just run:
```bash
cd /path/to/eX-ingest
source venv/bin/activate
uvicorn api_service:app --host 0.0.0.0 --port 8000
```

## Step 2: Configure CORS for exueed.com

The API already has CORS configured for:
- `https://exueed.com`
- `http://localhost:3000` (development)

If your frontend is on a different domain, update `api_service.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://exueed.com",
        "https://www.exueed.com",  # Add if needed
        "http://localhost:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Step 3: Frontend Integration

### Example: React/Next.js Frontend

```javascript
// In your frontend code
const API_URL = 'https://your-api-url.com';  // Your deployed API URL

// Search documents
async function searchDocuments(query, cancerType = null) {
  const response = await fetch(`${API_URL}/api/search`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      query: query,
      cancer_type: cancerType,
      limit: 10
    })
  });
  
  const data = await response.json();
  return data.results;
}

// Chat with agent
async function chatWithAgent(query, conversationHistory = []) {
  const response = await fetch(`${API_URL}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      query: query,
      conversation_history: conversationHistory
    })
  });
  
  const data = await response.json();
  return data;
}

// Patient comparison
async function comparePatient(patientProfile) {
  const response = await fetch(`${API_URL}/api/patient-comparison`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      age: patientProfile.age,
      cancer_type: patientProfile.cancerType,
      treatment_modality: patientProfile.treatmentModality
    })
  });
  
  const data = await response.json();
  return data;
}
```

## Step 4: Environment Variables

Your deployed API needs these in `.env` or environment:

```bash
# Qdrant Cloud
QDRANT_URL=https://78a6e055-65a0-45d8-80b4-1ef77e18b973.us-east4-0.gcp.cloud.qdrant.io:6333
QDRANT_API_KEY=your_api_key

# Neo4j
NEO4J_URI=bolt://your-neo4j-host:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# OpenAI (for chat responses)
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o

# GCP (if loading from bucket)
GCP_BUCKET_NAME=processed-files-exextract
GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
```

## Step 5: Test Deployment

```bash
# Test search endpoint
curl -X POST "https://your-api-url.com/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer treatment", "limit": 5}'

# Test chat endpoint
curl -X POST "https://your-api-url.com/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are treatment options for prostate cancer?"}'

# Test stats
curl "https://your-api-url.com/api/stats"
```

## API Endpoints Available

1. **`POST /api/search`** - Semantic search
2. **`POST /api/chat`** - Chatbot/agent
3. **`POST /api/patient-comparison`** - Patient matching
4. **`GET /api/stats`** - Database statistics
5. **`GET /docs`** - Interactive API documentation

## Security Considerations

1. **API Keys**: Never expose API keys in frontend code
2. **Rate Limiting**: Add rate limiting for production
3. **Authentication**: Add API key authentication if needed
4. **HTTPS**: Always use HTTPS in production

## Qdrant Cloud Access Control

### Is Your Qdrant Cluster Private?

**Qdrant Cloud clusters are private by default**, but accessible via:
- ✅ API key authentication
- ✅ HTTPS endpoint

### Sharing Access with Teammates

**Option 1: Share API Key (Read-Only)**
- Give teammates the Qdrant URL and API key
- They can use `view_chunks.py` to view data
- They cannot modify data (unless you give write permissions)

**Option 2: Create Read-Only API Key (if Qdrant Cloud supports it)**
- Check Qdrant Cloud dashboard for API key management
- Create separate keys for different team members

**Option 3: Use API Service (Recommended)**
- Deploy `api_service.py` 
- Teammates access via API endpoints
- You control access via API authentication

## Teammate Access Script

Teammates can use `view_chunks.py`:

1. **Clone repository:**
```bash
git clone <your-repo>
cd eX-ingest
```

2. **Create `.env` file:**
```bash
QDRANT_URL=https://78a6e055-65a0-45d8-80b4-1ef77e18b973.us-east4-0.gcp.cloud.qdrant.io:6333
QDRANT_API_KEY=your_shared_api_key
```

3. **Install dependencies:**
```bash
pip install qdrant-client sentence-transformers python-dotenv
```

4. **View chunks:**
```bash
# View all chunks
python view_chunks.py view --limit 20

# Filter by cancer type
python view_chunks.py view --cancer-type prostate --limit 10

# Filter by chunk type
python view_chunks.py view --chunk-type paragraph --limit 5

# View specific document
python view_chunks.py view --doc-id doi_10.1016_j.radonc.2018.04.017

# Semantic search
python view_chunks.py search "prostate cancer treatment"
```

## Quick Deployment Checklist

- [ ] Deploy `api_service.py` to Cloud Run/VM/Server
- [ ] Set environment variables (QDRANT_URL, QDRANT_API_KEY, etc.)
- [ ] Test API endpoints
- [ ] Update frontend to call API URL
- [ ] Configure CORS for exueed.com domain
- [ ] Share QDRANT_API_KEY with teammates (if needed)
- [ ] Test end-to-end: Frontend → API → Qdrant/Neo4j

## Troubleshooting

### CORS Errors
- Check `allow_origins` in `api_service.py`
- Ensure frontend domain matches exactly

### Connection Errors
- Verify QDRANT_URL and QDRANT_API_KEY are correct
- Check network/firewall settings
- Test Qdrant connection: `python verify_collection.py`

### Authentication Errors
- Verify API keys are set correctly
- Check Qdrant Cloud dashboard for key status

