# Setup Guide for Team Members

## 🚀 Quick Setup (5 minutes)

### 1. Clone Repository
```bash
git clone <repo-url>
cd eX-ingest
```

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
nano .env  # Add your API keys
```

**Get credentials from team lead:**
- OpenAI API key
- Qdrant URL and API key
- Neo4j Aura URI and password
- GCP credentials (if processing new documents)

### 4. Verify Setup
```bash
python3 check_embeddings.py
```

Should show:
- ✅ Qdrant: Connected (28,064 chunks)
- ✅ Neo4j: Connected (3,885 documents)
- ✅ PubMedBERT: Loaded

### 5. Test API Locally
```bash
uvicorn api_service:app --host 0.0.0.0 --port 8000
```

Visit: `http://localhost:8000/docs`

## 📊 Current System Status

- **Documents**: 3,885 clinical trial papers
- **Chunks**: 28,064 embedded chunks in Qdrant
- **Relationships**: 37,730 in Neo4j
- **API**: Deployed at `https://exueed-api-4mb2et4raa-uc.a.run.app`

## 🔍 Exploring the Data

### View Chunks in Qdrant
```bash
python3 view_chunks.py
```

### Check Neo4j Relationships
```bash
python3 check_neo4j_relationships.py
```

### Test Search
```bash
python3 test_search.py
```

## 🧪 Testing Endpoints

### Chat/Agent
```bash
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What are treatment options for prostate cancer?"}'
```

### Patient Matching
```bash
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/patient/match \
  -H "Content-Type: application/json" \
  -d '{"age": 72, "cancer_type": "prostate", "stage": "Stage II"}'
```

### Stats
```bash
curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats
```

## 📝 Common Tasks

### Process New Documents
```bash
python3 batch_process_documents.py /path/to/pdfs/
```

### Re-embed Documents
```bash
python3 embed_documents.py
```

### Deploy API Updates
```bash
./quick_deploy.sh
```

## 🐛 Troubleshooting

**"Module not found" errors:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**"Connection refused" to Qdrant/Neo4j:**
- Check `.env` has correct URLs
- Verify API keys are valid
- Check internet connection

**"No documents found":**
- Documents are in GCP bucket, not local
- Run `embed_documents.py` to load them

## 📚 Next Steps

1. Read `README.md` for full documentation
2. Check `api_service.py` for API implementation
3. Review `embed_documents.py` for embedding pipeline
4. See `frontend_examples/` for React components

## 💬 Questions?

Contact the team lead or check the documentation files:
- `EMBEDDING_SETUP.md`
- `DEPLOYMENT_GUIDE.md`
- `FRONTEND_INTEGRATION.md`

