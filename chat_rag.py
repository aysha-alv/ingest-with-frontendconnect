import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from transformers import AutoTokenizer, AutoModel
import torch
from groq import Groq

load_dotenv()

# Load keys
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)

COLLECTION = "oncology_documents"

# Load PubMedBERT for query embedding
tokenizer = AutoTokenizer.from_pretrained(
    "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext"
)
model = AutoModel.from_pretrained(
    "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext"
)
model.eval()

def embed_query(text):
    tokens = tokenizer(text, return_tensors="pt",
                       truncation=True, max_length=512)
    with torch.no_grad():
        output = model(**tokens).last_hidden_state
    return output[:, 0, :].squeeze().numpy().tolist()

def retrieve_chunks(question, limit=20):
    vector = embed_query(question)

    flt = Filter(
        should=[
            FieldCondition(key="section", match=MatchValue(value="treatment")),
            FieldCondition(key="section", match=MatchValue(value="# Methods")),
            FieldCondition(key="section", match=MatchValue(value="## Radiotherapy"))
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

def build_context(points):
    ctx = ""
    for i, p in enumerate(points, 1):
        ctx += f"\n\n### Source {i} ({p.payload.get('doc_id')}, {p.payload.get('section')}):\n"
        ctx += p.payload.get("text", "")
    return ctx

def rag(question):
    points = retrieve_chunks(question)
    if not points:
        return "No relevant documents found."

    ctx = build_context(points)

    prompt = f"""
You are an oncology expert. Answer ONLY using the context.

CONTEXT:
{ctx}

QUESTION:
{question}

Give a precise medical answer with citations (Source 1), (Source 2).
"""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


# -----------------------------
# SIMPLE CHAT LOOP
# -----------------------------
print("\n🩺 Oncology RAG Chat Ready!")
print("Type your question, or type 'exit' to quit.\n")

while True:
    question = input("You: ")

    if question.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    answer = rag(question)
    print("\n🔍 Answer:\n")
    print(answer)
    print("\n" + "-"*80 + "\n")

