# Embedding & Neo4j Setup Guide for exueed.com

This guide walks you through setting up the embedding pipeline, Neo4j, and API service for exueed.com.

## Architecture Overview

```
GCP Bucket (JSONs by cancer type)
    ↓
Embedding Pipeline (embed_documents.py)
    ↓
Vector DB (Chroma) + Neo4j
    ↓
API Service (api_service.py)
    ↓
exueed.com Website
```

## Prerequisites

1. **GCP Bucket** with processed documents organized by cancer type:
   ```
   gs://your-bucket/processed_documents/
   ├── processed_prostate/
   ├── processed_gyn/
   ├── processed_gi/
   └── ...
   ```

2. **Neo4j Database** (local or cloud)
   - Local: Download Neo4j Desktop or use Docker
   - Cloud: Sign up for Neo4j Aura (https://neo4j.com/cloud/aura/)

3. **Python 3.8+** with virtual environment

## Step 1: Install Dependencies

```bash
cd /Users/aysha/Desktop/eX-ingest
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Step 2: Setup Qdrant

### Option A: Docker (Recommended for Development)

```bash
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

Access Qdrant UI at: http://localhost:6333/dashboard

### Option B: Qdrant Cloud (Recommended for Production)

1. Sign up at https://cloud.qdrant.io/
2. Create a free cluster
3. Get your API key and cluster URL

## Step 3: Configure Environment Variables

Add to your `.env` file:

```bash
# API Keys
OPENAI_API_KEY=your_openai_key  # For LLM responses (chat)
MISTRAL_API_KEY=your_mistral_key

# GCP Configuration
GCP_BUCKET_NAME=processed-files-exextract
GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json  # Optional if using VM metadata

# Neo4j Configuration
NEO4J_URI=bolt://localhost:7687  # or your Neo4j Aura URI
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password

# Qdrant Configuration
QDRANT_URL=http://localhost:6333  # or your Qdrant Cloud URL
QDRANT_API_KEY=  # Optional, required for Qdrant Cloud

# Embeddings: PubMedBERT (medical domain) - loaded automatically
# No API key needed - uses local model

# API Configuration
LOAD_FROM_GCP=true  # Set to false to load from local filesystem
```

## Step 4: Setup Neo4j

### Option A: Local Neo4j (Docker)

```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/your_password \
  neo4j:latest
```

Access Neo4j Browser at: http://localhost:7474

### Option B: Neo4j Aura (Cloud)

1. Sign up at https://neo4j.com/cloud/aura/
2. Create a free instance
3. Copy the connection URI and password
4. Update `.env` with your credentials

## Step 5: Run Embedding Pipeline

**Note:** First run will download PubMedBERT model (~400MB) - this is one-time.

### Load from GCP Bucket (Recommended)

```bash
python embed_documents.py --gcp
```

Or set `LOAD_FROM_GCP=true` in `.env` and run:

```bash
python embed_documents.py
```

### Load from Local Filesystem

```bash
python embed_documents.py
```

This will:
- Load all JSON files from GCP bucket (or local)
- Extract metadata (cancer type, age range, treatments)
- Create embeddings for each document chunk
- Store in Chroma vector DB
- Store relationships in Neo4j

**Expected output:**
```
✓ Connected to GCP bucket: processed-files-exextract
✓ Connected to Chroma vector DB
📁 Processing processed_prostate (90 documents)...
✓ Stored 6 chunks for doi_10.1001_jama.1995...
✓ Stored doi_10.1001_jama.1995... in Neo4j
...
✓ Processed 500 documents from GCP
```

## Step 6: Verify Setup

### Check Qdrant

```python
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
collection_info = client.get_collection("oncology_documents")
print(f"Total points: {collection_info.points_count}")
```

### Check Neo4j

Open Neo4j Browser (http://localhost:7474) and run:

```cypher
MATCH (d:Document) RETURN count(d) as total_documents
MATCH (c:CancerType) RETURN c.name as cancer_types
MATCH (t:Treatment) RETURN t.name as treatments
```

## Step 7: Start API Service

```bash
python api_service.py
```

Or with uvicorn directly:

```bash
uvicorn api_service:app --host 0.0.0.0 --port 8000 --reload
```

API will be available at: http://localhost:8000

### API Endpoints

- `GET /` - Health check
- `POST /api/chat` - Chatbot/agent queries
- `POST /api/patient-comparison` - Patient matching
- `POST /api/search` - Semantic search
- `GET /api/stats` - Database statistics

### Test API

```bash
# Chat endpoint
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What treatment options for 70 year old with prostate cancer?"}'

# Patient comparison
curl -X POST "http://localhost:8000/api/patient-comparison" \
  -H "Content-Type: application/json" \
  -d '{"age": 70, "cancer_type": "prostate", "treatment_modality": "radiation"}'

# Search
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "radiation therapy outcomes", "cancer_type": "prostate", "limit": 10}'
```

## Step 7: Integrate with exueed.com

### Frontend Integration Example (React/Next.js)

```javascript
// api/oncology.js
const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function chatQuery(query, conversationHistory = []) {
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, conversation_history: conversationHistory })
  });
  return response.json();
}

export async function patientComparison(patientProfile) {
  const response = await fetch(`${API_BASE}/api/patient-comparison`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(patientProfile)
  });
  return response.json();
}

export async function searchDocuments(query, filters = {}) {
  const response = await fetch(`${API_BASE}/api/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, ...filters })
  });
  return response.json();
}
```

### Usage in Components

```javascript
// components/Chatbot.js
import { chatQuery } from '../api/oncology';

export default function Chatbot() {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState(null);
  
  const handleSubmit = async (e) => {
    e.preventDefault();
    const result = await chatQuery(query);
    setResponse(result);
  };
  
  return (
    <div>
      <form onSubmit={handleSubmit}>
        <input value={query} onChange={(e) => setQuery(e.target.value)} />
        <button type="submit">Ask</button>
      </form>
      {response && (
        <div>
          <p>{response.response}</p>
          <p>Sources: {response.sources.length} documents</p>
        </div>
      )}
    </div>
  );
}
```

## Step 8: Deploy to Production

### Option A: GCP Cloud Run

1. Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "api_service:app", "--host", "0.0.0.0", "--port", "8080"]
```

2. Deploy:
```bash
gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Option B: Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - NEO4J_URI=bolt://neo4j:7687
      - NEO4J_USER=neo4j
      - NEO4J_PASSWORD=${NEO4J_PASSWORD}
    depends_on:
      - neo4j
  
  neo4j:
    image: neo4j:latest
    ports:
      - "7474:7474"
      - "7687:7687"
    environment:
      - NEO4J_AUTH=neo4j/${NEO4J_PASSWORD}
    volumes:
      - neo4j_data:/data
      - neo4j_logs:/logs

volumes:
  neo4j_data:
  neo4j_logs:
```

## Troubleshooting

### Issue: "Qdrant collection not found"
**Solution:** The collection is created automatically on first run. If it doesn't exist, run the embedding pipeline first.

### Issue: "PubMedBERT model download slow"
**Solution:** First run downloads ~400MB model. This is one-time. For faster subsequent runs, model is cached.

### Issue: "Neo4j connection failed"
**Solution:** 
- Check Neo4j is running: `docker ps` or check Neo4j Aura dashboard
- Verify credentials in `.env`
- Test connection: `neo4j://localhost:7687` in Neo4j Browser

### Issue: "GCP bucket access denied"
**Solution:**
- Verify `GOOGLE_APPLICATION_CREDENTIALS` is set
- Or ensure VM has `--scopes=cloud-platform`
- Check bucket name matches `GCP_BUCKET_NAME` in `.env`

### Issue: "No documents found"
**Solution:**
- Verify JSON files are in GCP bucket under `processed_documents/{cancer_type}/`
- Check file naming: `{doc_name}_structured_content.json`
- Run with `--gcp` flag if loading from bucket

## Monitoring

### Check API Health

```bash
curl http://localhost:8000/api/stats
```

### View Neo4j Graph

Open Neo4j Browser and run:
```cypher
MATCH (d:Document)-[r]->(n)
RETURN d, r, n
LIMIT 50
```

## Next Steps

1. **Add more ontology mappings** in `embed_documents.py`
2. **Fine-tune chunking strategy** for better retrieval
3. **Add caching** for frequently asked questions
4. **Implement user authentication** for API
5. **Add analytics** to track query patterns

## Support

For issues or questions, check:
- Neo4j documentation: https://neo4j.com/docs/
- Chroma documentation: https://docs.trychroma.com/
- FastAPI documentation: https://fastapi.tiangolo.com/

