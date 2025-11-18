from qdrant_client import QdrantClient
import os
from dotenv import load_dotenv

load_dotenv()

client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

COLLECTION = "oncology_documents"

points, _ = client.scroll(
    collection_name=COLLECTION,
    limit=20000,
    with_payload=True,
    with_vectors=False
)

cancer_types = {}

for p in points:
    ct = p.payload.get("cancer_type", "UNKNOWN")
    cancer_types[ct] = cancer_types.get(ct, 0) + 1

print("\n📌 CANCER TYPES IN QDRANT:\n")
for ct, count in cancer_types.items():
    print(f"- {ct}  ({count} chunks)")

