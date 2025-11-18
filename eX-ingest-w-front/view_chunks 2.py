#!/usr/bin/env python3
"""
View embedded chunks in Qdrant Cloud.
Multiple viewing options: list, search, filter, browse by document.
"""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from typing import Optional

load_dotenv()

def view_all_chunks(limit: int = 10, offset: int = 0):
    """List all chunks with pagination."""
    client = QdrantClient(
        url=os.getenv('QDRANT_URL'),
        api_key=os.getenv('QDRANT_API_KEY')
    )
    
    collection_name = "oncology_documents"
    
    # Scroll through collection
    scroll_result = client.scroll(
        collection_name=collection_name,
        limit=limit,
        offset=offset,
        with_payload=True,
        with_vectors=False  # Don't load full vectors (they're large)
    )
    
    print(f"📊 Viewing Chunks (showing {offset+1} to {offset+len(scroll_result[0])})")
    print("=" * 70)
    
    for i, point in enumerate(scroll_result[0], 1):
        payload = point.payload
        print(f"\n{i}. Chunk ID: {point.id}")
        print(f"   Document: {payload.get('doc_id', 'N/A')}")
        print(f"   Chunk type: {payload.get('chunk_type', 'N/A')}")
        print(f"   Cancer type: {payload.get('cancer_type', 'N/A')}")
        print(f"   Section: {payload.get('section', 'N/A')}")
        if payload.get('paragraph_id') is not None:
            print(f"   Paragraph ID: {payload.get('paragraph_id')}")
            print(f"   Paragraph ref: {payload.get('paragraph_ref', 'N/A')[:60]}...")
        
        text = payload.get('text', '')
        text_preview = text[:200].replace('\n', ' ')
        print(f"   Text preview: {text_preview}...")
        print("-" * 70)
    
    print(f"\nTotal points in collection: {scroll_result[1]}")
    return scroll_result[0], scroll_result[1]


def view_chunks_by_document(doc_id: str, limit: int = 20):
    """View all chunks for a specific document."""
    client = QdrantClient(
        url=os.getenv('QDRANT_URL'),
        api_key=os.getenv('QDRANT_API_KEY')
    )
    
    collection_name = "oncology_documents"
    
    # Filter by document ID
    filter_conditions = Filter(
        must=[
            FieldCondition(
                key="doc_id",
                match=MatchValue(value=doc_id)
            )
        ]
    )
    
    scroll_result = client.scroll(
        collection_name=collection_name,
        scroll_filter=filter_conditions,
        limit=limit,
        with_payload=True,
        with_vectors=False
    )
    
    chunks = scroll_result[0]
    print(f"📄 Chunks for Document: {doc_id}")
    print("=" * 70)
    print(f"Found {len(chunks)} chunks\n")
    
    for i, point in enumerate(chunks, 1):
        payload = point.payload
        print(f"{i}. Chunk Type: {payload.get('chunk_type', 'N/A')}")
        print(f"   Section: {payload.get('section', 'N/A')}")
        if payload.get('paragraph_id') is not None:
            print(f"   Paragraph ID: {payload.get('paragraph_id')}")
        
        text = payload.get('text', '')
        text_preview = text[:150].replace('\n', ' ')
        print(f"   Text: {text_preview}...")
        print("-" * 70)
    
    return chunks


def view_chunks_by_type(chunk_type: str, limit: int = 20):
    """View chunks by type (e.g., 'paragraph', 'document_summary')."""
    client = QdrantClient(
        url=os.getenv('QDRANT_URL'),
        api_key=os.getenv('QDRANT_API_KEY')
    )
    
    collection_name = "oncology_documents"
    
    filter_conditions = Filter(
        must=[
            FieldCondition(
                key="chunk_type",
                match=MatchValue(value=chunk_type)
            )
        ]
    )
    
    scroll_result = client.scroll(
        collection_name=collection_name,
        scroll_filter=filter_conditions,
        limit=limit,
        with_payload=True,
        with_vectors=False
    )
    
    chunks = scroll_result[0]
    print(f"📋 Chunks of Type: {chunk_type}")
    print("=" * 70)
    print(f"Found {len(chunks)} chunks\n")
    
    for i, point in enumerate(chunks, 1):
        payload = point.payload
        print(f"{i}. Document: {payload.get('doc_id', 'N/A')}")
        print(f"   Section: {payload.get('section', 'N/A')}")
        text = payload.get('text', '')[:150].replace('\n', ' ')
        print(f"   Text: {text_preview}...")
        print("-" * 70)
    
    return chunks


def view_collection_stats():
    """Show collection statistics."""
    client = QdrantClient(
        url=os.getenv('QDRANT_URL'),
        api_key=os.getenv('QDRANT_API_KEY')
    )
    
    collection_name = "oncology_documents"
    collection = client.get_collection(collection_name)
    
    print("📊 Qdrant Collection Statistics")
    print("=" * 70)
    print(f"Collection: {collection_name}")
    print(f"Total points (chunks): {collection.points_count}")
    print(f"Vector size: {collection.config.params.vectors.size}")
    print(f"Distance metric: {collection.config.params.vectors.distance}")
    
    # Count by chunk type
    print(f"\n📈 Chunk Type Distribution:")
    
    chunk_types = {}
    scroll_result = client.scroll(
        collection_name=collection_name,
        limit=10000,  # Sample
        with_payload=True,
        with_vectors=False
    )
    
    for point in scroll_result[0]:
        chunk_type = point.payload.get('chunk_type', 'unknown')
        chunk_types[chunk_type] = chunk_types.get(chunk_type, 0) + 1
    
    for chunk_type, count in sorted(chunk_types.items(), key=lambda x: x[1], reverse=True):
        print(f"   {chunk_type}: {count}")
    
    # Count by cancer type
    print(f"\n📈 Cancer Type Distribution:")
    cancer_types = {}
    for point in scroll_result[0]:
        cancer_type = point.payload.get('cancer_type', 'N/A')
        cancer_types[cancer_type] = cancer_types.get(cancer_type, 0) + 1
    
    for cancer_type, count in sorted(cancer_types.items(), key=lambda x: x[1], reverse=True):
        print(f"   {cancer_type}: {count}")
    
    # Count unique documents
    doc_ids = set()
    for point in scroll_result[0]:
        doc_id = point.payload.get('doc_id')
        if doc_id:
            doc_ids.add(doc_id)
    
    print(f"\n📈 Unique Documents: {len(doc_ids)}")
    print(f"   (Sampled from first {len(scroll_result[0])} chunks)")


def view_documents():
    """List all unique documents."""
    client = QdrantClient(
        url=os.getenv('QDRANT_URL'),
        api_key=os.getenv('QDRANT_API_KEY')
    )
    
    collection_name = "oncology_documents"
    
    # Scroll through to get unique document IDs
    doc_ids = set()
    scroll_result = client.scroll(
        collection_name=collection_name,
        limit=10000,
        with_payload=True,
        with_vectors=False
    )
    
    for point in scroll_result[0]:
        doc_id = point.payload.get('doc_id')
        if doc_id:
            doc_ids.add(doc_id)
    
    print(f"📚 Unique Documents in Collection")
    print("=" * 70)
    print(f"Total documents: {len(doc_ids)}\n")
    
    for i, doc_id in enumerate(sorted(doc_ids)[:20], 1):
        print(f"{i}. {doc_id}")
    
    if len(doc_ids) > 20:
        print(f"\n... and {len(doc_ids) - 20} more documents")
    
    return sorted(doc_ids)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python3 view_chunks.py stats          - Show collection statistics")
        print("  python3 view_chunks.py list [limit]   - List all chunks (default: 10)")
        print("  python3 view_chunks.py docs           - List all unique documents")
        print("  python3 view_chunks.py doc <doc_id>   - View chunks for a document")
        print("  python3 view_chunks.py type <type>    - View chunks by type")
        print("\nExamples:")
        print("  python3 view_chunks.py stats")
        print("  python3 view_chunks.py list 20")
        print("  python3 view_chunks.py doc doi_10.1016_j.radonc.2018.04.017")
        print("  python3 view_chunks.py type paragraph")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "stats":
        view_collection_stats()
    elif command == "list":
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        view_all_chunks(limit=limit)
    elif command == "docs":
        view_documents()
    elif command == "doc":
        if len(sys.argv) < 3:
            print("Error: Please provide a document ID")
            print("Example: python3 view_chunks.py doc doi_10.1016_j.radonc.2018.04.017")
            sys.exit(1)
        doc_id = sys.argv[2]
        view_chunks_by_document(doc_id)
    elif command == "type":
        if len(sys.argv) < 3:
            print("Error: Please provide a chunk type")
            print("Example: python3 view_chunks.py type paragraph")
            sys.exit(1)
        chunk_type = sys.argv[2]
        view_chunks_by_type(chunk_type)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
