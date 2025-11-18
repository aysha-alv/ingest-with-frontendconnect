#!/usr/bin/env python3
"""
View and explore chunks in Qdrant Cloud.
Safe for teammates to use - only reads data, doesn't modify anything.
"""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

load_dotenv()

def view_chunks(doc_id: str = None, cancer_type: str = None, chunk_type: str = None, limit: int = 10):
    """
    View chunks from Qdrant Cloud.
    
    Args:
        doc_id: Filter by specific document ID
        cancer_type: Filter by cancer type
        chunk_type: Filter by chunk type (paragraph, document_summary, etc.)
        limit: Number of chunks to show
    """
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')
    
    if not qdrant_url or not qdrant_key:
        print("❌ QDRANT_URL and QDRANT_API_KEY must be set in .env file")
        return
    
    client = QdrantClient(url=qdrant_url, api_key=qdrant_key)
    collection_name = "oncology_documents"
    
    print("🔍 Viewing Chunks from Qdrant Cloud")
    print("=" * 70)
    
    # Build filter
    from qdrant_client.models import Filter, FieldCondition, MatchValue
    
    filter_conditions = []
    if doc_id:
        filter_conditions.append(FieldCondition(key="doc_id", match=MatchValue(value=doc_id)))
    if cancer_type:
        filter_conditions.append(FieldCondition(key="cancer_type", match=MatchValue(value=cancer_type)))
    if chunk_type:
        filter_conditions.append(FieldCondition(key="chunk_type", match=MatchValue(value=chunk_type)))
    
    qdrant_filter = Filter(must=filter_conditions) if filter_conditions else None
    
    # Scroll through chunks
    try:
        scroll_response = client.scroll(
            collection_name=collection_name,
            scroll_filter=qdrant_filter,
            limit=limit,
            with_payload=True,
            with_vectors=False  # Don't load vectors, just metadata
        )
        
        points = scroll_response[0]
        
        if not points:
            print(f"\n⚠️  No chunks found with filters:")
            if doc_id: print(f"   doc_id: {doc_id}")
            if cancer_type: print(f"   cancer_type: {cancer_type}")
            if chunk_type: print(f"   chunk_type: {chunk_type}")
            return
        
        print(f"\n📊 Found {len(points)} chunks:\n")
        print("=" * 70)
        
        for i, point in enumerate(points, 1):
            payload = point.payload
            print(f"\n{i}. Chunk ID: {point.id}")
            print(f"   Document: {payload.get('doc_id', 'N/A')}")
            print(f"   Cancer type: {payload.get('cancer_type', 'N/A')}")
            print(f"   Chunk type: {payload.get('chunk_type', 'N/A')}")
            print(f"   Section: {payload.get('section', 'N/A')}")
            if payload.get('paragraph_id') is not None:
                print(f"   Paragraph ID: {payload.get('paragraph_id')}")
                print(f"   Paragraph ref: {payload.get('paragraph_ref', 'N/A')[:60]}")
            if payload.get('table_id'):
                print(f"   Table ID: {payload.get('table_id')}")
                print(f"   Table: {payload.get('table_title', 'N/A')}")
            
            text = payload.get('text', '')
            text_preview = text[:300].replace('\n', ' ')
            print(f"   Text preview: {text_preview}...")
            print(f"   Full text length: {len(text)} chars")
            print("-" * 70)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def search_chunks(query: str, limit: int = 5):
    """Search chunks using semantic search."""
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')
    
    if not qdrant_url or not qdrant_key:
        print("❌ QDRANT_URL and QDRANT_API_KEY must be set in .env file")
        return
    
    client = QdrantClient(url=qdrant_url, api_key=qdrant_key)
    collection_name = "oncology_documents"
    
    print(f"🔍 Semantic Search: '{query}'")
    print("=" * 70)
    
    # Load model
    print("📦 Loading PubMedBERT model...")
    model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
    
    # Generate embedding
    query_embedding = model.encode(query, convert_to_numpy=True).tolist()
    
    # Search
    search_response = client.query_points(
        collection_name=collection_name,
        query=query_embedding,
        limit=limit,
        with_payload=True
    )
    
    print(f"\n📊 Found {len(search_response.points)} results:\n")
    print("=" * 70)
    
    for i, point in enumerate(search_response.points, 1):
        payload = point.payload
        print(f"\n{i}. Score: {point.score:.4f}")
        print(f"   Document: {payload.get('doc_id', 'N/A')}")
        print(f"   Cancer type: {payload.get('cancer_type', 'N/A')}")
        print(f"   Chunk type: {payload.get('chunk_type', 'N/A')}")
        print(f"   Section: {payload.get('section', 'N/A')}")
        
        text = payload.get('text', '')
        text_preview = text[:200].replace('\n', ' ')
        print(f"   Text: {text_preview}...")
        print("-" * 70)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python view_chunks.py view [--doc-id DOC_ID] [--cancer-type TYPE] [--chunk-type TYPE] [--limit N]")
        print("  python view_chunks.py search '<query>' [--limit N]")
        print("\nExamples:")
        print("  python view_chunks.py view --cancer-type prostate --limit 10")
        print("  python view_chunks.py view --chunk-type paragraph --limit 5")
        print("  python view_chunks.py view --doc-id doi_10.1016_j.radonc.2018.04.017")
        print("  python view_chunks.py search 'prostate cancer treatment'")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "view":
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--doc-id", help="Filter by document ID")
        parser.add_argument("--cancer-type", help="Filter by cancer type")
        parser.add_argument("--chunk-type", help="Filter by chunk type")
        parser.add_argument("--limit", type=int, default=10, help="Number of chunks to show")
        args = parser.parse_args(sys.argv[2:])
        
        view_chunks(
            doc_id=args.doc_id,
            cancer_type=args.cancer_type,
            chunk_type=args.chunk_type,
            limit=args.limit
        )
    elif command == "search":
        query = sys.argv[2] if len(sys.argv) > 2 else "treatment outcomes"
        limit = 5
        if "--limit" in sys.argv:
            idx = sys.argv.index("--limit")
            if idx + 1 < len(sys.argv):
                limit = int(sys.argv[idx + 1])
        
        search_chunks(query, limit=limit)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)

