#!/usr/bin/env python3
"""
Create indexes on Qdrant collection for better filtering performance.
"""

import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

load_dotenv()

print("🔧 Creating indexes on Qdrant collection...")
print("=" * 70)

client = QdrantClient(
    url=os.getenv('QDRANT_URL'),
    api_key=os.getenv('QDRANT_API_KEY')
)

collection_name = "oncology_documents"

# Fields to index for filtering
indexes_to_create = [
    ("cancer_type", qm.PayloadSchemaType.KEYWORD),
    ("chunk_type", qm.PayloadSchemaType.KEYWORD),
    ("section", qm.PayloadSchemaType.KEYWORD),
    ("doc_id", qm.PayloadSchemaType.KEYWORD),
    ("treatment_modality", qm.PayloadSchemaType.KEYWORD),
]

print(f"\nCreating indexes on collection: {collection_name}\n")

for field_name, field_type in indexes_to_create:
    try:
        client.create_payload_index(
            collection_name=collection_name,
            field_name=field_name,
            field_schema=field_type
        )
        print(f"✅ Created index on: {field_name} ({field_type})")
    except Exception as e:
        if "already exists" in str(e).lower() or "duplicate" in str(e).lower():
            print(f"⏭️  Index already exists: {field_name}")
        else:
            print(f"⚠️  Could not create index on {field_name}: {e}")

print("\n" + "=" * 70)
print("✅ Index creation complete!")
print("\nYou can now filter searches by:")
print("  - cancer_type")
print("  - chunk_type")
print("  - section")
print("  - doc_id")
print("  - treatment_modality")

