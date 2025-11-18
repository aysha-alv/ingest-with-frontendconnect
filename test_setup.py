#!/usr/bin/env python3
"""
Quick test script to verify setup before running full pipeline.
Tests PubMedBERT model loading without needing Qdrant/Neo4j.
"""

import os
from dotenv import load_dotenv

load_dotenv()

print("🔍 Testing Setup...")
print("=" * 70)

# Test 1: PubMedBERT model
print("\n1. Testing PubMedBERT model loading...")
try:
    from sentence_transformers import SentenceTransformer
    print("   Loading model (this may take a minute on first run)...")
    model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
    print("   ✓ PubMedBERT model loaded successfully")
    
    # Test embedding
    test_text = "prostate cancer treatment"
    embedding = model.encode(test_text, convert_to_numpy=True)
    print(f"   ✓ Generated embedding: {len(embedding)} dimensions")
    
except Exception as e:
    print(f"   ✗ Error: {e}")
    print("   Install with: pip install sentence-transformers transformers torch")

# Test 2: Qdrant connection
print("\n2. Testing Qdrant connection...")
try:
    from qdrant_client import QdrantClient
    qdrant_url = os.getenv('QDRANT_URL', 'http://localhost:6333')
    qdrant_api_key = os.getenv('QDRANT_API_KEY')
    
    if qdrant_api_key:
        client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
    else:
        client = QdrantClient(url=qdrant_url)
    
    # Try to get collections
    collections = client.get_collections()
    print(f"   ✓ Connected to Qdrant at {qdrant_url}")
    print(f"   ✓ Found {len(collections.collections)} collections")
    
except Exception as e:
    print(f"   ✗ Qdrant connection failed: {e}")
    print("   Options:")
    print("   - Start Docker Desktop and run: docker run -d --name qdrant -p 6333:6333 qdrant/qdrant")
    print("   - Or use Qdrant Cloud: https://cloud.qdrant.io/")

# Test 3: Neo4j connection
print("\n3. Testing Neo4j connection...")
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
    print(f"   ✗ Neo4j connection failed: {e}")
    print("   Options:")
    print("   - Start Docker: docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest")
    print("   - Or use Neo4j Aura: https://neo4j.com/cloud/aura/")

# Test 4: GCP connection
print("\n4. Testing GCP bucket access...")
try:
    from google.cloud import storage
    bucket_name = os.getenv('GCP_BUCKET_NAME')
    
    if not bucket_name:
        print("   ⚠️  GCP_BUCKET_NAME not set in .env")
    else:
        client = storage.Client()
        bucket = client.bucket(bucket_name)
        # Just check if we can access it
        list(bucket.list_blobs(max_results=1))
        print(f"   ✓ Can access GCP bucket: {bucket_name}")
        
except Exception as e:
    print(f"   ✗ GCP access failed: {e}")
    print("   Make sure GOOGLE_APPLICATION_CREDENTIALS is set or using VM metadata")

print("\n" + "=" * 70)
print("✅ Setup test complete!")
print("\nNext steps:")
print("1. Fix any connection issues above")
print("2. Run: python embed_documents.py --gcp")

