# Storage Architecture & Frontend Connection

## Where Embeddings Are Stored

### ✅ Qdrant (Vector Database) - EMBEDDINGS HERE
- **Location**: Embeddings are stored **ONLY in Qdrant**
- **What's stored**:
  - Vector embeddings (768-dimensional from PubMedBERT)
  - Chunk text (with doc_id and authors prepended)
  - Metadata (doc_id, cancer_type, section, chunk_type, etc.)
- **Collection name**: `oncology_documents`
- **How to check**: 
  ```python
  from qdrant_client import QdrantClient
  client = QdrantClient(url=os.getenv('QDRANT_URL'))
  collection = client.get_collection("oncology_documents")
  print(f"Points in collection: {collection.points_count}")
  ```

### ❌ Neo4j (Graph Database) - NO EMBEDDINGS
- **Location**: Neo4j stores **document metadata and relationships**, NOT embeddings
- **What's stored**:
  - Document nodes (with metadata: cancer_type, age_range, treatment_modality, etc.)
  - CancerType nodes
  - Treatment nodes
  - OntologyTerm nodes (ICD10, SNOMED codes)
  - Relationships between documents and these entities
- **Purpose**: Used for graph-based queries (ontology matching, treatment relationships)
- **NOT used for**: Vector similarity search (that's Qdrant's job)

## Architecture Summary

```
┌─────────────────┐
│  PDF Documents  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  embed_documents│
│      .py        │
└────────┬────────┘
         │
         ├──────────────────┐
         │                  │
         ▼                  ▼
    ┌─────────┐      ┌──────────┐
    │ Qdrant  │      │  Neo4j   │
    │         │      │          │
    │ Vectors │      │ Metadata │
    │ Embeddings│    │ Relations│
    └─────────┘      └──────────┘
         │                  │
         └──────────┬───────┘
                    │
                    ▼
            ┌──────────────┐
            │  API Service │
            │  (FastAPI)   │
            └──────┬───────┘
                   │
                   ▼
            ┌──────────────┐
            │   Frontend   │
            │  (exueed.com)│
            └──────────────┘
```

## Frontend & Agent Connection

### Current API URL

According to `FIX_NEO4J_AND_API.md`, your deployed API is:
```
https://exueed-api-4mb2et4raa-uc.a.run.app
```

### Frontend Configuration

Your frontend needs to set the API URL. Update your frontend `.env.local` or environment variables:

```bash
# In your frontend project (exueed.com)
API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
```

### Agent Endpoint

The agent/chatbot endpoint is already implemented:
- **Endpoint**: `POST /api/chat`
- **Request**:
  ```json
  {
    "query": "What are treatment options for prostate cancer?",
    "conversation_history": []
  }
  ```
- **Response**:
  ```json
  {
    "response": "Based on the clinical trials...",
    "sources": [
      {
        "doc_id": "doi_10.1016_j.radonc.2018.06.002",
        "cancer_type": "prostate",
        "section": "results",
        "score": 0.85
      }
    ],
    "confidence": 0.82
  }
  ```

### Frontend Integration

The frontend example code is in `frontend_examples/AgentTab.tsx`. To connect:

1. **Set API URL** in your frontend:
   ```typescript
   const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://exueed-api-4mb2et4raa-uc.a.run.app';
   ```

2. **Use the chat endpoint**:
   ```typescript
   const response = await axios.post(`${API_URL}/api/chat`, {
     query: userQuestion,
     conversation_history: conversationHistory
   });
   ```

3. **Display response**:
   ```typescript
   setMessages([...messages, {
     role: 'assistant',
     content: response.data.response
   }]);
   setSources(response.data.sources);
   ```

### Available Endpoints

1. **Agent/Chat**: `POST /api/chat`
   - For chatbot/agent queries
   - Uses Qdrant for semantic search
   - Uses Neo4j for ontology matching
   - Returns LLM-generated response with sources

2. **Search**: `POST /api/search`
   - Direct semantic search
   - Returns matching document chunks

3. **Patient Comparison**: `POST /api/patient-comparison`
   - Find documents matching patient characteristics
   - Filters by age, cancer type, treatment modality

4. **Stats**: `GET /api/stats`
   - Database statistics
   - Document counts, etc.

## Testing Connection

### Test API from command line:
```bash
# Test root endpoint
curl https://exueed-api-4mb2et4raa-uc.a.run.app/

# Test chat endpoint
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What are treatment options for prostate cancer?", "conversation_history": []}'
```

### Test from frontend:
```typescript
// In your React component
const testConnection = async () => {
  try {
    const response = await fetch('https://exueed-api-4mb2et4raa-uc.a.run.app/');
    const data = await response.json();
    console.log('API connected:', data);
  } catch (error) {
    console.error('API connection failed:', error);
  }
};
```

## CORS Configuration

The API is configured to allow requests from:
- `https://exueed.com`
- `https://www.exueed.com`

If you're testing locally, you may need to temporarily add `http://localhost:3000` to the CORS origins in `api_service.py`.

## Summary

✅ **Embeddings**: Stored in **Qdrant only** (not Neo4j)
✅ **Metadata**: Stored in **Neo4j** (document relationships, ontology terms)
✅ **Agent**: Already implemented at `/api/chat`
✅ **Frontend**: Needs to connect to `https://exueed-api-4mb2et4raa-uc.a.run.app`
✅ **Connection**: Set `API_URL` environment variable in frontend

