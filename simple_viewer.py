from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
import os
import sys
from dotenv import load_dotenv

load_dotenv()

client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

COLLECTION = "oncology_documents"

def show_chunks(limit=20):
    """Show first N chunks with clean formatting."""
    points, total = client.scroll(
        collection_name=COLLECTION,
        limit=limit,
        with_payload=True,
        with_vectors=False
    )

    print(f"\n📄 Showing {len(points)} chunks (out of ~{total})")
    print("=" * 80)

    for i, p in enumerate(points, 1):
        payload = p.payload
        text = payload.get("text", "").replace("\n", " ")

        print(f"\n🔹 Chunk {i}")
        print(f"ID: {p.id}")
        print(f"Doc: {payload.get('doc_id')}")
        print(f"Type: {payload.get('chunk_type')}")
        print(f"Cancer: {payload.get('cancer_type')}")
        print(f"Section: {payload.get('section')}")
        print(f"Text: {text}...")
        print("-" * 80)


def show_chunks_by_type(chunk_type, limit=20):
    """Filter viewer by chunk_type."""
    flt = Filter(
        must=[FieldCondition(
            key="chunk_type",
            match=MatchValue(value=chunk_type)
        )]
    )

    points, total = client.scroll(
        collection_name=COLLECTION,
        limit=limit,
        with_payload=True,
        with_vectors=False,
        scroll_filter=flt
    )

    print(f"\n📄 Showing {len(points)} chunks of type '{chunk_type}'")
    print("=" * 80)

    for i, p in enumerate(points, 1):
        payload = p.payload
        text = payload.get("text", "")[:200].replace("\n", " ")

        print(f"\n🔹 Chunk {i}")
        print(f"Doc: {payload.get('doc_id')}")
        print(f"Section: {payload.get('section')}")
        print(f"Text: {text}...")
        print("-" * 80)


if __name__ == "__main__":
    # If no argument → show default chunks
    if len(sys.argv) == 1:
        show_chunks()
    else:
        chunk_type = sys.argv[1]
        show_chunks_by_type(chunk_type)

