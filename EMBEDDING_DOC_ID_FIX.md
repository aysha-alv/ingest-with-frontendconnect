# Embedding Fix: Adding doc_id to Chunk Text

## Problem
Previously, chunks had `doc_id` only in metadata, not in the actual text that gets embedded. This meant embeddings didn't inherently contain document identification, making it harder to keep chunks together and identify their source.

## Solution
Modified `embed_documents.py` to prepend `doc_id` (and authors if available) to each chunk's text **before embedding**. This ensures:

1. ✅ Every embedding contains the document ID in its text
2. ✅ Authors are included when available
3. ✅ All chunk types (paragraphs, sections, tables) get the same treatment

## Changes Made

### 1. Added `extract_authors()` method
- Extracts authors from structured content (title/first section)
- Falls back to document index paragraphs if not found
- Uses regex patterns to find author information

### 2. Added `prepend_doc_metadata_to_text()` method
- Prepends document ID and authors to chunk text
- Format:
  ```
  Document ID: {doc_id}
  Authors: {authors}
  
  {original_chunk_text}
  ```

### 3. Updated all chunk creation points
- Document summary chunks
- Paragraph-level chunks (from document_index)
- Treatment sections
- Results/Outcomes sections
- Conclusions sections
- Patient characteristics tables
- Outcomes tables
- All structured tables

## Example Output

**Before:**
```
Chunk text: "Patients were treated with radiation therapy..."
```

**After:**
```
Document ID: doi_10.1016_j.radonc.2018.06.002
Authors: M. Mambretti, C. Rancati

Patients were treated with radiation therapy...
```

## Impact

- ✅ Embeddings now contain document identification
- ✅ Better semantic grouping of chunks from same document
- ✅ Easier retrieval and source attribution
- ✅ Authors included when available for better context

## Next Steps

When you re-run `embed_documents.py`, all new embeddings will include doc_id and authors in the text. Existing embeddings will need to be re-embedded to get this benefit.

---

# About Localhost Neo4j URI

## Question: "What did I load everything into if the URI is localhost?"

If your `.env` file has `NEO4J_URI=bolt://localhost:7687`, your data was loaded into:

### Option 1: Local Neo4j Instance
- **Location**: A Neo4j database running on your local machine
- **How to check**: 
  ```bash
  # Check if Neo4j is running locally
  ps aux | grep neo4j
  # Or check if port 7687 is in use
  lsof -i :7687
  ```
- **Access**: 
  - Browser: http://localhost:7474 (if Neo4j Browser is running)
  - Command line: `cypher-shell -a bolt://localhost:7687 -u neo4j -p YOUR_PASSWORD`

### Option 2: Docker Container
- **Location**: Neo4j running in a Docker container on your machine
- **How to check**:
  ```bash
  docker ps | grep neo4j
  ```
- **Data location**: Inside the Docker container's data directory

### Option 3: Previous Cloud Instance (URI not updated)
- **Possibility**: You may have loaded data into a cloud Neo4j instance, but your `.env` file still shows localhost
- **Check**: Run `python3 check_neo4j_uri.py` to see what you're actually connected to

## How to Find Your Data

1. **Check current connection**:
   ```bash
   python3 check_neo4j_uri.py
   ```

2. **Query Neo4j to see what's there**:
   ```bash
   # If localhost works
   cypher-shell -a bolt://localhost:7687 -u neo4j -p YOUR_PASSWORD
   # Then run:
   MATCH (d:Document) RETURN count(d) as doc_count;
   ```

3. **If you created a new Neo4j Aura project**:
   - The URI would be different (like `neo4j+s://xxxxx.databases.neo4j.io`)
   - Your old data is in the old instance
   - You'll need to either:
     - Update `.env` to point to the old instance, OR
     - Re-embed documents to the new instance

## Recommendation

1. Run `python3 check_neo4j_uri.py` to see where you're actually connected
2. If it's localhost and you want cloud, create a Neo4j Aura instance and update your `.env`
3. If you have data in an old cloud instance, you can either:
   - Keep using that instance (update `.env` with correct URI)
   - Or re-embed everything to the new instance

