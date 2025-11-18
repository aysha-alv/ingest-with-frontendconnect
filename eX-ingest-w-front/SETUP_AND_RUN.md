# Setup and Run Guide - Embedding Pipeline

## Current Status ✅
- ✅ Qdrant Cloud: Connected (4,077+ embeddings)
- ✅ Neo4j: Connected
- ✅ PubMedBERT: Loaded
- ✅ Indexes: Created on key fields

## 1. Run Embedding Pipeline

### From GCP Bucket (Recommended)
```bash
cd /Users/aysha/Desktop/eX-ingest
python3 embed_documents.py --gcp
```

### From Local Files
```bash
python3 embed_documents.py  # (without --gcp flag)
```

**What it does:**
- Loads `{doc_name}_structured_content.json`
- Loads `{doc_name}_document_index.json` (paragraph-level)
- Loads `{doc_name}_table_dictionaries.json` (table data)
- Creates chunks at multiple granularities
- Embeds with PubMedBERT (768-dim)
- Stores in Qdrant Cloud
- Stores relationships in Neo4j

## 2. Create/Update Indexes

### Initial Setup (One-time)
```bash
python3 create_indexes.py
```

**Indexes created:**
- `cancer_type` - Filter by cancer type
- `chunk_type` - Filter by chunk type (paragraph, document_summary, etc.)
- `section` - Filter by section name
- `doc_id` - Filter by document ID
- `treatment_modality` - Filter by treatment type

### Add New Indexes (When You Add Fields)
If you add new fields to chunks (e.g., `table_type`, `biomarker`, etc.), update `create_indexes.py`:

```python
indexes_to_create = [
    ("cancer_type", qm.PayloadSchemaType.KEYWORD),
    ("chunk_type", qm.PayloadSchemaType.KEYWORD),
    # ... existing indexes ...
    ("table_type", qm.PayloadSchemaType.KEYWORD),  # NEW
    ("biomarker", qm.PayloadSchemaType.KEYWORD),   # NEW
]
```

Then run: `python3 create_indexes.py`

## 3. Query Embeddings

### Test Search
```bash
# Basic semantic search
python3 test_search.py "prostate cancer treatment"

# Filter by cancer type (requires index)
python3 test_search.py "radiation therapy outcomes" prostate

# Search with filters
python3 test_search.py "patient survival rates" head_and_neck
```

### Check Embeddings
```bash
python3 check_embeddings.py
```

### Start API Service
```bash
python3 api_service.py
# Visit: http://localhost:8000/docs
```

## 4. Adding New Indexing Structures

### When You Add Tables/Other Structures

The code already handles:
- ✅ Paragraph-level chunks from `document_index.json`
- ✅ Table chunks from `document_index.json` → `tables` array
- ✅ Patient characteristics from `table_dictionaries.json`
- ✅ Outcomes from `table_dictionaries.json`

### To Add NEW Chunk Types:

**Step 1: Update `create_embedding_chunks()` method** in `embed_documents.py`:

```python
# Example: Add biomarker chunks
if document_index and "biomarkers" in document_index:
    for biomarker in document_index.get("biomarkers", []):
        chunks.append({
            "text": biomarker.get("description", ""),
            "chunk_type": "biomarker",
            "metadata": {
                **metadata,
                "biomarker_name": biomarker.get("name"),
                "biomarker_type": biomarker.get("type"),
                "chunk_granularity": "biomarker"
            }
        })
```

**Step 2: Create index** (if you want to filter by it):
```python
# In create_indexes.py
indexes_to_create = [
    # ... existing ...
    ("biomarker_name", qm.PayloadSchemaType.KEYWORD),  # NEW
]
```

**Step 3: Run embedding pipeline:**
```bash
python3 embed_documents.py --gcp
```

**Step 4: Update indexes:**
```bash
python3 create_indexes.py
```

## 5. Verification Checklist

After running embeddings:

```bash
# 1. Check embeddings exist
python3 verify_collection.py

# 2. Check total counts
python3 check_embeddings.py

# 3. Test search
python3 test_search.py "treatment outcomes"

# 4. Verify paragraph alignment
python3 show_chunking_alignment.py
```

## 6. Current Chunk Types

Your pipeline creates these chunk types:

1. **`document_summary`** - Title + abstract + purpose + results
2. **`paragraph`** - Individual paragraphs (1:1 with document_index.json)
3. **`treatment_section`** - Treatment/Methods sections
4. **`outcomes_section`** - Results/Outcomes sections
5. **`conclusions_section`** - Conclusions sections
6. **`table`** - Individual tables from document_index.json
7. **`table_patient_characteristics`** - Patient data from tables
8. **`table_outcomes`** - Outcomes data from tables

## 7. Future Enhancements

### Adding Sentence-Level Chunks
If you want sentence-level chunks (from `document_index.json` → `sentences`):

```python
# In create_embedding_chunks()
if document_index and "sentences" in document_index:
    for sent in document_index.get("sentences", []):
        sent_text = sent.get("text", "").strip()
        if not sent_text or len(sent_text) < 20:
            continue
        
        chunks.append({
            "text": sent_text,
            "chunk_type": "sentence",
            "metadata": {
                **metadata,
                "sentence_id": sent.get("id"),
                "paragraph_id": sent.get("paragraph_id"),
                "paragraph_ref": sent.get("paragraph_ref"),
                "chunk_granularity": "sentence"
            }
        })
```

### Adding Figure/Caption Chunks
If you add figure data:

```python
# In create_embedding_chunks()
if document_index and "figures" in document_index:
    for fig in document_index.get("figures", []):
        chunks.append({
            "text": f"{fig.get('title', '')} {fig.get('caption', '')}",
            "chunk_type": "figure",
            "metadata": {
                **metadata,
                "figure_id": fig.get("id"),
                "figure_number": fig.get("figure_number"),
                "chunk_granularity": "figure"
            }
        })
```

## 8. Troubleshooting

### Index Not Found Error
```bash
# Recreate indexes
python3 create_indexes.py
```

### Missing Paragraphs
- Check that `document_index.json` exists and has `paragraphs` array
- Verify file paths are correct in GCP bucket

### Empty Results
- Verify embeddings were created: `python3 verify_collection.py`
- Check Qdrant collection has points
- Test search without filters first

## 9. Production Deployment

### API Service
```bash
# Start with uvicorn
uvicorn api_service:app --host 0.0.0.0 --port 8000

# Or with gunicorn (production)
gunicorn api_service:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Environment Variables
Ensure `.env` has:
```
QDRANT_URL=https://your-cluster.qdrant.io:6333
QDRANT_API_KEY=your_api_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
GCP_BUCKET_NAME=processed-files-exextract
```

## Next Steps

1. ✅ **Run embeddings**: `python3 embed_documents.py --gcp`
2. ✅ **Create indexes**: `python3 create_indexes.py`
3. ✅ **Test search**: `python3 test_search.py "your query"`
4. ✅ **Start API**: `python3 api_service.py`
5. ✅ **Integrate with frontend**: Connect to `http://localhost:8000/api/*` endpoints

