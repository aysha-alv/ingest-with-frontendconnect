#!/usr/bin/env python3
"""
Quick verification script to check all connections are working.
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("🔍 Verifying Setup...")
print("=" * 70)

# Test 1: Qdrant
print("\n1. Testing Qdrant Cloud...")
try:
    from qdrant_client import QdrantClient
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')
    
    if not qdrant_url or not qdrant_key:
        print("   ⚠️  QDRANT_URL or QDRANT_API_KEY not set in .env")
    else:
        client = QdrantClient(url=qdrant_url, api_key=qdrant_key)
        collections = client.get_collections()
        print(f"   ✓ Connected to Qdrant Cloud")
        print(f"   ✓ Collections: {len(collections.collections)}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 2: Neo4j
print("\n2. Testing Neo4j...")
try:
    from neo4j import GraphDatabase
    neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    neo4j_user = os.getenv('NEO4J_USER', 'neo4j')
    neo4j_password = os.getenv('NEO4J_PASSWORD')
    
    if not neo4j_password:
        print("   ⚠️  NEO4J_PASSWORD not set in .env")
    else:
        driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_user, neo4j_password))
        driver.verify_connectivity()
        driver.close()
        print(f"   ✓ Connected to Neo4j at {neo4j_uri}")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Test 3: PubMedBERT
print("\n3. Testing PubMedBERT model...")
try:
    from sentence_transformers import SentenceTransformer
    print("   Loading model (first time may take a minute)...")
    model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
    test_embedding = model.encode("test", convert_to_numpy=True)
    print(f"   ✓ PubMedBERT loaded (embedding size: {len(test_embedding)})")
except Exception as e:
    print(f"   ✗ Error: {e}")
    print("   Install with: pip install sentence-transformers transformers torch")

# Test 4: GCP
print("\n4. Testing GCP bucket access...")
try:
    from google.cloud import storage
    bucket_name = os.getenv('GCP_BUCKET_NAME')
    if not bucket_name:
        print("   ⚠️  GCP_BUCKET_NAME not set in .env")
    else:
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        # Try to list one blob
        list(bucket.list_blobs(max_results=1))
        print(f"   ✓ Can access GCP bucket: {bucket_name}")
except Exception as e:
    print(f"   ✗ Error: {e}")

print("\n" + "=" * 70)
print("✅ Verification complete!")
print("\nIf all tests passed, you're ready to run:")
print("  python embed_documents.py --gcp")

