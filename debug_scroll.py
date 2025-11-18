from qdrant_client import QdrantClient
from dotenv import load_dotenv
import os

load_dotenv()

client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

COLLECTION = "oncology_documents"

points, total = client.scroll(
    collection_name=COLLECTION,
    limit=5,
    with_vectors=False,
    with_payload=True
)

print("\n=== RAW POINTS DUMP ===\n")
for p in points:
    print(p)
    print("\n-------------------------\n")

