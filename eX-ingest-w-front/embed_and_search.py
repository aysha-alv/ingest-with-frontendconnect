import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from transformers import AutoTokenizer, AutoModel
import torch
from groq import Groq

# ---------------------------------------
# Load environment variables
# ---------------------------------------
load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ---------------------------------------
# Clients
# ---------------------------------------
qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)

COLLECTION = "oncology_documents"

# ---------------------------------------
# Load PubMedBERT
# ---------------------------------------
print("Loading PubMedBERT model...")
tokenizer = AutoTokenizer.from_pretrained(
    "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext"
)
model = AutoModel.from_pretrained(
    "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext"
)
model.eval()


# ---------------------------------------
# Embed Query
# ---------------------------------------
def embed_query(text):
    tokens = tokenizer(text, return_tensors="pt",
                       truncation=True, max_length=512)
    with torch.no_grad():
        output = model(**tokens).last_hidden_state
    return output[:, 0, :].squeeze().numpy().tolist()


# ---------------------------------------
# Improved Retrieval from Qdrant
# ---------------------------------------
def retrieve_chunks(question, limit=30):
    print(f"\n🔍 Embedding query: {question}")
    vector = embed_query(question)

    print("🔎 Retrieving chunks from Qdrant...")

    # Prefer treatment sections
    flt = Filter(
        should=[
            FieldCondition(
                key="section",
                match=MatchValue(value="treatment")
            ),
            FieldCondition(
                key="section",
                match=MatchValue(value="# Methods")
            ),
            FieldCondition(
                key="section",
                match=MatchValue(value="## Radiotherapy")
            )
        ]
    )

    results = qdrant.query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=limit,
        with_payload=True,
        with_vectors=False,
        query_filter=flt
    )

    return results.points


# ---------------------------------------
# Build Context
# ---------------------------------------
def build_context(points):
    ctx = ""
    for i, p in enumerate(points, 1):
        ctx += f"\n\n### Source {i} ({p.payload.get('doc_id')}, {p.payload.get('section')}):\n"
        ctx += p.payload.get("text", "")
    return ctx


# ---------------------------------------
# Full RAG Flow
# ---------------------------------------
def rag_answer(question, limit=30):
    points = retrieve_chunks(question, limit=limit)

    if not points:
        return "No relevant info found."

    ctx = build_context(points)

    prompt = f"""
You are a medical oncology expert.

Answer ONLY using the evidence in the CONTEXT.
If the answer is not present in context, say "Not found in the retrieved documents."

CONTEXT:
{ctx}

QUESTION:
{question}

Provide a precise medical answer with citations like (Source 1), (Source 2).
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


# ---------------------------------------
# CLI
# ---------------------------------------
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage:")
        print("  python3 embed_and_search.py search \"your question\"")
        print("  python3 embed_and_search.py rag \"your question\"")
        exit()

    mode = sys.argv[1]
    question = " ".join(sys.argv[2:])

    if mode == "search":
        points = retrieve_chunks(question)
        for p in points[:10]:
            print("\n---")
            print(f"Doc: {p.payload.get('doc_id')}")
            print(f"Section: {p.payload.get('section')}")
            print(p.payload.get("text")[:400])
            print("---")

    elif mode == "rag":
        answer = rag_answer(question)
        print("\n💬 FINAL RAG ANSWER:\n")
        print(answer)

    else:
        print("Unknown mode. Use 'search' or 'rag'.")

