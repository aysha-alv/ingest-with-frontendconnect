#!/usr/bin/env python3
"""
Helper script to show how to add new chunk types when you extend indexing.
"""

print("""
📝 How to Add New Chunk Types When Extending Indexing
=====================================================

When you add new structures to document_index.json or other JSON files,
follow these steps to create chunks for them:

STEP 1: Update create_embedding_chunks() in embed_documents.py
---------------------------------------------------------------

Add your new chunk creation logic. Examples:

### Example 1: Add sentence-level chunks
----------------------------------------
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

### Example 2: Add biomarker chunks (if you add biomarkers to indexing)
----------------------------------------------------------------------
if document_index and "biomarkers" in document_index:
    for biomarker in document_index.get("biomarkers", []):
        chunks.append({
            "text": biomarker.get("description", ""),
            "chunk_type": "biomarker",
            "metadata": {
                **metadata,
                "biomarker_name": biomarker.get("name"),
                "biomarker_type": biomarker.get("type"),
                "test_method": biomarker.get("test_method"),
                "chunk_granularity": "biomarker"
            }
        })

### Example 3: Add figure/chart chunks
-------------------------------------
if document_index and "figures" in document_index:
    for fig in document_index.get("figures", []):
        fig_text = f"{fig.get('title', '')} {fig.get('caption', '')}"
        chunks.append({
            "text": fig_text,
            "chunk_type": "figure",
            "metadata": {
                **metadata,
                "figure_id": fig.get("id"),
                "figure_number": fig.get("figure_number"),
                "figure_type": fig.get("type", "chart"),
                "chunk_granularity": "figure"
            }
        })

STEP 2: Add Indexes for New Fields (Optional)
---------------------------------------------

If you want to FILTER by new metadata fields, update create_indexes.py:

indexes_to_create = [
    ("cancer_type", qm.PayloadSchemaType.KEYWORD),
    # ... existing indexes ...
    ("biomarker_name", qm.PayloadSchemaType.KEYWORD),  # NEW
    ("biomarker_type", qm.PayloadSchemaType.KEYWORD),  # NEW
    ("figure_type", qm.PayloadSchemaType.KEYWORD),     # NEW
]

Then run: python3 create_indexes.py

STEP 3: Re-run Embedding Pipeline
----------------------------------
python3 embed_documents.py --gcp

This will create chunks for your new indexing structures.

STEP 4: Test Your New Chunks
-----------------------------
python3 test_search.py "your query"
python3 check_embeddings.py  # Check chunk_type distribution

=====================================================
✅ Key Principles:
1. Each chunk needs: text, chunk_type, metadata
2. Preserve original IDs/references from indexing
3. Add chunk_granularity to metadata
4. Keep 1:1 alignment for structured data (like paragraphs)
""")

