#!/usr/bin/env python3
"""
Check embeddings in Qdrant Cloud and Neo4j.
"""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from neo4j import GraphDatabase

load_dotenv()

print("🔍 Checking Embeddings...")
print("=" * 70)

# Check Qdrant
print("\n1. Checking Qdrant Cloud...")
try:
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')
    
    client = QdrantClient(url=qdrant_url, api_key=qdrant_key)
    collection_name = "oncology_documents"
    
    # Get collection info
    collection = client.get_collection(collection_name)
    print(f"   ✓ Collection: {collection_name}")
    print(f"   ✓ Total points (chunks): {collection.points_count}")
    print(f"   ✓ Vector size: {collection.config.params.vectors.size}")
    print(f"   ✓ Distance: {collection.config.params.vectors.distance}")
    
    # Get a few sample points
    scroll_result = client.scroll(
        collection_name=collection_name,
        limit=5,
        with_payload=True,
        with_vectors=False  # Don't load full vectors, just metadata
    )
    
    if scroll_result[0]:
        print(f"\n   Sample chunks (first 5):")
        for i, point in enumerate(scroll_result[0], 1):
            payload = point.payload
            print(f"\n   {i}. ID: {point.id[:50]}...")
            print(f"      Document: {payload.get('doc_id', 'N/A')}")
            print(f"      Chunk type: {payload.get('chunk_type', 'N/A')}")
            print(f"      Cancer type: {payload.get('cancer_type', 'N/A')}")
            print(f"      Section: {payload.get('section', 'N/A')}")
            text_preview = payload.get('text', '')[:100].replace('\n', ' ')
            print(f"      Text: {text_preview}...")
    else:
        print("   ⚠️  No embeddings found in collection")
        
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()

# Check Neo4j
print("\n2. Checking Neo4j...")
try:
    neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
    neo4j_password = os.getenv('NEO4J_PASSWORD')
    
    driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
    
    with driver.session() as session:
        # Count documents
        result = session.run("MATCH (d:Document) RETURN count(d) as count")
        doc_count = result.single()["count"]
        print(f"   ✓ Documents in Neo4j: {doc_count}")
        
        # Count chunks
        result = session.run("MATCH (d:Document)-[:HAS_CHUNK]->(c:Chunk) RETURN count(c) as count")
        chunk_count = result.single()["count"]
        print(f"   ✓ Chunks linked to documents: {chunk_count}")
        
        # Sample documents
        result = session.run("""
            MATCH (d:Document)
            OPTIONAL MATCH (d)-[:HAS_CHUNK]->(c:Chunk)
            RETURN d.doc_id as doc_id, d.title as title, count(c) as chunk_count
            LIMIT 5
        """)
        
        print(f"\n   Sample documents:")
        for record in result:
            print(f"      - {record['doc_id']}: {record['chunk_count']} chunks")
            if record['title']:
                print(f"        Title: {record['title'][:60]}...")
    
    driver.close()
    
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()

# Test search
print("\n3. Testing semantic search...")
try:
    from sentence_transformers import SentenceTransformer
    
    print("   Loading PubMedBERT model...")
    model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
    
    query = "prostate cancer treatment outcomes"
    query_embedding = model.encode(query, convert_to_numpy=True).tolist()
    
    search_response = client.query_points(
        collection_name=collection_name,
        query=query_embedding,  # Direct vector list
        limit=3,
        with_payload=True
    )
    # Convert to list format
    results = []
    for point in search_response.points:
        results.append(type('Result', (), {
            'score': point.score,
            'payload': point.payload
        })())
    search_results = results
    
    if search_results:
        print(f"\n   Search results for: '{query}'")
        for i, result in enumerate(search_results, 1):
            payload = result.payload
            print(f"\n   {i}. Score: {result.score:.4f}")
            print(f"      Document: {payload.get('doc_id', 'N/A')}")
            print(f"      Chunk type: {payload.get('chunk_type', 'N/A')}")
            print(f"      Section: {payload.get('section', 'N/A')}")
            text_preview = payload.get('text', '')[:150].replace('\n', ' ')
            print(f"      Text: {text_preview}...")
    else:
        print("   ⚠️  No search results")
        
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 70)
print("✅ Check complete!")
print("\nNext steps:")
print("- View full dashboard: https://cloud.qdrant.io/")
print("- Query embeddings via API: python api_service.py")
print("- Run patient comparison: python patient_comparison.py")

