#!/usr/bin/env python3
"""Quick verification that collection exists and has points."""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient

load_dotenv()

client = QdrantClient(
    url=os.getenv('QDRANT_URL'),
    api_key=os.getenv('QDRANT_API_KEY')
)

collection_name = "oncology_documents"

# List all collections
collections = client.get_collections()
print(f"📋 All collections:")
for coll in collections.collections:
    print(f"   - {coll.name}")

# Get specific collection info
try:
    collection = client.get_collection(collection_name)
    print(f"\n✅ Collection '{collection_name}' exists!")
    print(f"   Points (embeddings): {collection.points_count}")
    print(f"   Vector size: {collection.config.params.vectors.size}")
    
    if collection.points_count > 0:
        print(f"\n🎉 SUCCESS! Your embeddings are loaded!")
        print(f"   You have {collection.points_count} embedded chunks ready for search.")
    else:
        print(f"\n⚠️  Collection exists but is empty. Run: python embed_documents.py --gcp")
        
except Exception as e:
    print(f"\n❌ Error: {e}")

