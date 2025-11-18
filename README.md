# Exueed Oncology RAG System

A production-ready Retrieval-Augmented Generation (RAG) system for oncology clinical trial documents, enabling semantic search, patient matching, and AI-powered question answering.

## 🎯 Overview

This system processes clinical trial PDFs, extracts structured content, generates embeddings using PubMedBERT, and stores them in:
- **Qdrant** (Vector DB) - 28,064+ document chunks for semantic search
- **Neo4j Aura** (Graph DB) - 3,885 documents with 37,730+ relationships for graph queries

The API provides three main features:
1. **Agent/Chatbot** - Answer complex oncology questions using RAG
2. **Patient Matching** - Find relevant documents based on patient characteristics
3. **Semantic Search** - Search across all documents with cancer type filtering

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Docker (for local Neo4j/Qdrant testing)
- GCP account (for production deployment)
- Neo4j Aura account (free tier available)
- Qdrant Cloud account

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd eX-ingest
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
nano .env
```

Required variables:
- `OPENAI_API_KEY` - For RAG responses
- `QDRANT_URL` - Your Qdrant Cloud URL
- `QDRANT_API_KEY` - Your Qdrant API key
- `NEO4J_URI` - Your Neo4j Aura URI (e.g., `neo4j+s://xxx.databases.neo4j.io`)
- `NEO4J_USERNAME` - Usually `neo4j`
- `NEO4J_PASSWORD` - Your Neo4j Aura password
- `GROQ_API_KEY` - (Optional) For faster/cheaper RAG responses

### 3. Process Documents

Documents are already processed and stored in GCP bucket `processed-files-exextract`. To process new documents:

```bash
python3 batch_process_documents.py /path/to/pdfs/
```

### 4. Embed Documents

Embed processed documents into Qdrant and Neo4j:

```bash
python3 embed_documents.py
```

This will:
- Load processed JSONs from GCP bucket
- Generate PubMedBERT embeddings
- Store in Qdrant (vector search)
- Store relationships in Neo4j (graph queries)

### 5. Run API Locally

```bash
python3 api_service.py
# Or with uvicorn:
uvicorn api_service:app --host 0.0.0.0 --port 8000
```

API will be available at `http://localhost:8000`

### 6. Deploy to Production

```bash
./quick_deploy.sh
```

This deploys to GCP Cloud Run. The API will be available at the provided URL.

## 📁 Project Structure

```
eX-ingest/
├── api_service.py              # FastAPI backend (deployed to Cloud Run)
├── embed_documents.py          # Embedding pipeline (Qdrant + Neo4j)
├── batch_process_documents.py  # Process multiple PDFs
├── process_document_complete.py # Process single PDF
├── patient_comparison.py       # Patient matching logic
├── chat_rag.py                 # RAG pipeline implementation
├── embed_and_search.py         # Search utilities
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Container for Cloud Run
├── quick_deploy.sh             # Deployment script
└── frontend_examples/          # React/Next.js component examples
```

## 🔌 API Endpoints

### Chat/Agent
```bash
POST /api/chat
{
  "query": "What are treatment options for prostate cancer?"
}
```

### Patient Matching
```bash
POST /api/patient/match
{
  "age": 72,
  "cancer_type": "prostate",
  "stage": "Stage II",
  "treatment_modality": "radiation"
}
```

### Semantic Search
```bash
POST /api/search
{
  "query": "immunotherapy outcomes",
  "cancer_type": "lung",
  "limit": 10
}
```

### Stats
```bash
GET /api/stats
```

## 🏗️ Architecture

```
┌─────────────┐
│   PDFs      │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│  Processing     │ (OCR, extraction, indexing)
│  Pipeline       │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  GCP Bucket     │ (processed-files-exextract)
│  (JSONs)        │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  Embedding      │ (PubMedBERT)
│  Pipeline       │
└──────┬──────────┘
       │
       ├──────────────┬──────────────┐
       ▼              ▼              ▼
┌──────────┐   ┌──────────┐   ┌──────────┐
│  Qdrant  │   │  Neo4j   │   │  API     │
│ (Vector) │   │  (Graph) │   │ (FastAPI)│
└──────────┘   └──────────┘   └──────────┘
       │              │              │
       └──────────────┴──────────────┘
                      │
                      ▼
              ┌──────────────┐
              │  exueed.com  │
              │  (Frontend)  │
              └──────────────┘
```

## 🔧 Key Components

### Embedding Pipeline (`embed_documents.py`)
- Loads processed JSONs from GCP
- Generates PubMedBERT embeddings (768-dim)
- Creates multiple chunk types (summary, treatment, results, tables)
- Stores in Qdrant with metadata
- Creates graph relationships in Neo4j

### API Service (`api_service.py`)
- FastAPI backend
- RAG pipeline with Groq/OpenAI
- Patient matching with multi-field filtering
- Semantic search with cancer type filtering
- Neo4j graph queries for ontology expansion

### Patient Matching (`patient_comparison.py`)
- Multi-criteria matching (age, stage, histology, markers, etc.)
- Scoring and boosting logic
- Treatment option aggregation

## 📊 Current Status

- ✅ **3,885 documents** processed and embedded
- ✅ **28,064 chunks** in Qdrant
- ✅ **37,730 relationships** in Neo4j
- ✅ **API deployed** to Cloud Run
- ✅ **Production-ready** (all cloud services)

## 🧪 Testing

```bash
# Test API connection
./test_api.sh

# Check embeddings
python3 check_embeddings.py

# Test search
python3 test_search.py
```

## 📚 Documentation

- `EMBEDDING_SETUP.md` - Detailed embedding setup guide
- `DEPLOYMENT_GUIDE.md` - Deployment instructions
- `FRONTEND_INTEGRATION.md` - Frontend integration guide
- `NEO4J_AURA_SETUP.md` - Neo4j Aura setup
- `PRODUCTION_SETUP.md` - Production configuration

## 🔐 Security Notes

- Never commit `.env` files
- API keys are stored in GCP Secret Manager (production)
- Neo4j and Qdrant use secure cloud connections
- CORS configured for `exueed.com` only

## 👥 Team Access

Teammates can:
1. Clone this repo
2. Set up `.env` with shared credentials
3. Run `python3 check_embeddings.py` to verify connections
4. Use `view_chunks.py` to explore Qdrant data
5. Deploy updates with `./quick_deploy.sh`

## 🐛 Troubleshooting

**API not connecting to Neo4j:**
- Check `NEO4J_URI` is Aura URI (not localhost)
- Verify credentials in `.env`

**Embeddings not found:**
- Run `python3 embed_documents.py` to populate
- Check Qdrant collection exists

**Deployment fails:**
- Check all env vars in `.env`
- Verify Docker build succeeds locally

## 📝 License

[Your License Here]

## 🙏 Acknowledgments

- PubMedBERT model by Microsoft
- Qdrant for vector search
- Neo4j for graph database
- FastAPI for API framework

