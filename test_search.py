#!/usr/bin/env python3
"""
Test semantic search on your embeddings.
"""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

load_dotenv()

def search_embeddings(query: str, limit: int = 5, cancer_type: str = None):
    """Search embeddings with optional cancer type filter."""
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')
    
    client = QdrantClient(url=qdrant_url, api_key=qdrant_key)
    collection_name = "oncology_documents"
    
    # Load model
    print(f"📦 Loading PubMedBERT model...")
    model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
    
    # Generate query embedding
    query_embedding = model.encode(query, convert_to_numpy=True).tolist()
    
    # Search
    print(f"🔍 Searching for: '{query}'")
    if cancer_type:
        print(f"   Filter: cancer_type = {cancer_type} (will try to apply)")
    
    from qdrant_client.http import models as qm
    
    filter_conditions = None
    if cancer_type:
        try:
            # Try to create index if it doesn't exist (non-blocking)
            try:
                client.create_payload_index(
                    collection_name=collection_name,
                    field_name="cancer_type",
                    field_schema=qm.PayloadSchemaType.KEYWORD
                )
                print(f"   ✓ Created index on cancer_type field")
            except Exception as idx_error:
                # Index might already exist, that's fine
                if "already exists" not in str(idx_error).lower():
                    pass  # Ignore other errors
            
            filter_conditions = qm.Filter(
                must=[
                    qm.FieldCondition(
                        key="cancer_type",
                        match=qm.MatchValue(value=cancer_type)
                    )
                ]
            )
        except Exception as e:
            print(f"   ⚠️  Could not create filter (index may not exist): {e}")
            print(f"   Searching without filter...")
            filter_conditions = None
    
    try:
        # Use query_points - query can be list[float] directly
        search_response = client.query_points(
            collection_name=collection_name,
            query=query_embedding,  # Direct vector list
            query_filter=filter_conditions,
            limit=limit,
            with_payload=True
        )
        # Convert to list of results with score
        results = []
        for point in search_response.points:
            results.append(type('Result', (), {
                'score': point.score,
                'payload': point.payload,
                'id': point.id
            })())
        search_results = results
    except Exception as search_error:
        # If filter fails, try without filter
        if "index required" in str(search_error).lower() or "not found" in str(search_error).lower():
            print(f"   ⚠️  Filter not available (index missing), searching without filter...")
            search_response = client.query_points(
                collection_name=collection_name,
                query=query_embedding,  # Direct vector list
                limit=limit,
                with_payload=True
            )
            # Convert to list
            results = []
            for point in search_response.points:
                results.append(type('Result', (), {
                    'score': point.score,
                    'payload': point.payload,
                    'id': point.id
                })())
            search_results = results
        else:
            raise
    
    print(f"\n📊 Found {len(search_results)} results:\n")
    print("=" * 70)
    
    for i, result in enumerate(search_results, 1):
        payload = result.payload
        print(f"\n{i}. Score: {result.score:.4f}")
        print(f"   Document: {payload.get('doc_id', 'N/A')}")
        print(f"   Cancer type: {payload.get('cancer_type', 'N/A')}")
        print(f"   Chunk type: {payload.get('chunk_type', 'N/A')}")
        print(f"   Section: {payload.get('section', 'N/A')}")
        if payload.get('paragraph_ref'):
            print(f"   Paragraph ref: {payload.get('paragraph_ref')}")
        
        text = payload.get('text', '')
        text_preview = text[:200].replace('\n', ' ')
        print(f"   Text preview: {text_preview}...")
        print("-" * 70)
    
    return search_results

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python test_search.py '<your query>' [cancer_type]")
        print("\nExamples:")
        print("  python test_search.py 'prostate cancer treatment'")
        print("  python test_search.py 'radiation therapy side effects' prostate")
        print("  python test_search.py 'patient survival outcomes' head_and_neck")
        sys.exit(1)
    
    query = sys.argv[1]
    cancer_type = sys.argv[2] if len(sys.argv) > 2 else None
    
    search_embeddings(query, limit=5, cancer_type=cancer_type)

