# Team Access Guide - Viewing Chunks

## For Teammates: How to Access and View Embeddings

### Quick Setup

1. **Get access credentials from team lead:**
   - Qdrant Cloud URL
   - Qdrant API Key
   - (Optional) Neo4j credentials

2. **Clone repository:**
```bash
git clone <repository-url>
cd eX-ingest
```

3. **Create `.env` file:**
```bash
# Copy from team lead or use shared credentials
QDRANT_URL=https://78a6e055-65a0-45d8-80b4-1ef77e18b973.us-east4-0.gcp.cloud.qdrant.io:6333
QDRANT_API_KEY=your_shared_api_key_here
```

4. **Install dependencies:**
```bash
pip install qdrant-client sentence-transformers python-dotenv
```

5. **View chunks:**
```bash
python view_chunks.py view --limit 10
```

## Commands

### View Chunks
```bash
# View all chunks (first 10)
python view_chunks.py view

# View more chunks
python view_chunks.py view --limit 50

# Filter by cancer type
python view_chunks.py view --cancer-type prostate --limit 20

# Filter by chunk type
python view_chunks.py view --chunk-type paragraph --limit 10

# View specific document
python view_chunks.py view --doc-id doi_10.1016_j.radonc.2018.04.017

# Combine filters
python view_chunks.py view --cancer-type prostate --chunk-type document_summary --limit 5
```

### Semantic Search
```bash
# Search for content
python view_chunks.py search "prostate cancer treatment"

# Search with limit
python view_chunks.py search "radiation therapy outcomes" --limit 10
```

## Qdrant Cloud Privacy

### Is the Cluster Private?

**Yes, your Qdrant Cloud cluster is private by default:**
- ✅ Requires API key authentication
- ✅ Only accessible via HTTPS
- ✅ No public access without credentials

### Sharing Access

**Safe to share:**
- ✅ QDRANT_URL (endpoint URL)
- ✅ QDRANT_API_KEY (read access)
- ✅ `view_chunks.py` script

**What teammates can do:**
- ✅ View/search chunks
- ✅ Read embeddings
- ✅ Query the database

**What teammates CANNOT do (without write permissions):**
- ❌ Modify embeddings
- ❌ Delete chunks
- ❌ Change collection structure

### Best Practices

1. **Use separate API keys** for different team members (if Qdrant Cloud supports it)
2. **Rotate keys** if someone leaves the team
3. **Monitor usage** in Qdrant Cloud dashboard
4. **Use API service** for production access (more control)

## Alternative: Access via API Service

If the API service is deployed, teammates can access via HTTP:

```bash
# Search
curl -X POST "https://your-api-url.com/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 10}'

# Chat
curl -X POST "https://your-api-url.com/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What are treatment options?"}'
```

## Troubleshooting

### "Connection refused" or "Authentication failed"
- Check QDRANT_URL is correct
- Verify QDRANT_API_KEY is valid
- Ensure you're using HTTPS (not HTTP)

### "Collection not found"
- Collection name is `oncology_documents`
- Verify collection exists in Qdrant Cloud dashboard

### "Module not found"
- Install dependencies: `pip install qdrant-client sentence-transformers`

