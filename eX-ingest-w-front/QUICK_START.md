# Quick Start - Run & Query Your Embeddings

## ✅ Current Status
- **14,257 chunks** embedded in Qdrant Cloud
- **3,885 documents** in Neo4j
- **All indexes created** (cancer_type, chunk_type, section, doc_id, treatment_modality)
- **Search working** with filtering

## 🚀 How to Run & Query

### 1. Run Embedding Pipeline (from GCP)
```bash
cd /Users/aysha/Desktop/eX-ingest
python3 embed_documents.py --gcp
```
This will:
- Load JSONs from GCP bucket (`processed_documents/{cancer_type}/{doc_folder}/`)
- Create chunks from:
  - `{doc_name}_structured_content.json` → document summaries, sections
  - `{doc_name}_document_index.json` → paragraph-level chunks (1:1 alignment)
  - `{doc_name}_table_dictionaries.json` → table chunks, patient characteristics
- Embed with PubMedBERT (768-dim vectors)
- Store in Qdrant Cloud + Neo4j

### 2. Create/Update Indexes (if adding new fields)
```bash
python3 create_indexes.py
```
Only needed when:
- First time setup
- Adding new metadata fields to filter by

### 3. Test Search
```bash
# Basic semantic search
python3 test_search.py "prostate cancer treatment"

# Filter by cancer type
python3 test_search.py "treatment outcomes" prostate

# Check embeddings
python3 check_embeddings.py
```

### 4. Start API Service
```bash
python3 api_service.py
# Visit: http://localhost:8000/docs
```

## 📊 What Gets Embedded

From **structured_content.json**:
- Document summaries (title + abstract)
- Treatment sections
- Results/Outcomes sections  
- Conclusions sections

From **document_index.json**:
- **Paragraph-level chunks** (1:1 alignment with paragraphs)
  - Each paragraph = ONE chunk
  - Preserves: paragraph_id, paragraph_ref, section
  - Perfect traceability back to index
- Table chunks (if tables exist)

From **table_dictionaries.json**:
- Patient characteristics
- Outcomes data

## 🔍 Query Examples

### Via Python Script
```bash
python3 test_search.py "radiation therapy side effects"
python3 test_search.py "patient survival rates" prostate
```

### Via API (after starting api_service.py)
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer treatment", "cancer_type": "prostate", "limit": 10}'
```

## 🔧 Adding New Indexing Structures

### When you add tables/biomarkers/etc to document_index.json:

1. **Update `create_embedding_chunks()`** in `embed_documents.py`:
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
                   "biomarker_id": biomarker.get("id"),  # Preserve ID!
                   "chunk_granularity": "biomarker"
               }
           })
   ```

2. **Add index** (if filtering needed):
   ```python
   # In create_indexes.py
   indexes_to_create = [
       # ... existing ...
       ("biomarker_name", qm.PayloadSchemaType.KEYWORD),  # NEW
   ]
   ```

3. **Re-run**:
   ```bash
   python3 embed_documents.py --gcp
   python3 create_indexes.py  # If added new indexes
   ```

## ✅ Key Points

1. **Paragraph-level chunks maintain 1:1 alignment** with `document_index.json`
   - Each paragraph ID maps to exactly one chunk
   - All metadata preserved (paragraph_id, paragraph_ref, section)

2. **Multi-granularity chunks** provide:
   - Document-level (summaries)
   - Paragraph-level (fine-grained)
   - Section-level (treatment, results, conclusions)
   - Table-level (structured data)

3. **All chunks traceable** via metadata back to source files

4. **Indexes enable filtering** by:
   - cancer_type
   - chunk_type
   - section
   - doc_id
   - treatment_modality

## 🐛 Fixed Issues

✅ **Deprecation warnings** - Updated to use `query_points()` instead of `search()`
✅ **Index creation** - Script creates all necessary indexes
✅ **Path detection** - Handles different GCP bucket structures
✅ **Paragraph alignment** - Perfect 1:1 mapping with document_index.json

## Next Steps

1. ✅ **Your system is ready!** 14K+ embeddings working
2. Start API: `python3 api_service.py`
3. Integrate with frontend: Connect to API endpoints
4. Add more documents: Run `embed_documents.py --gcp` when you add new JSONs to GCP

