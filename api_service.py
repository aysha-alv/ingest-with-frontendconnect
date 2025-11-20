#!/usr/bin/env python3
"""
API Service for exueed.com
Provides endpoints for:
- Agent/chatbot queries
- Patient comparison
- Document search
"""

import os
import logging
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query as FastAPIQuery
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from neo4j import GraphDatabase
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue, MatchAny

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Optional: Groq for faster/cheaper RAG (falls back to OpenAI if not available)
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

load_dotenv()

app = FastAPI(title="Exueed Oncology API", version="1.0.0")

# CORS middleware for website integration
# Allow both custom domain and Cloud Run URL
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://exueed.com",
        "https://www.exueed.com",
        "https://exueed-frontend-794803318556.us-central1.run.app",  # Cloud Run frontend URL
        "https://exueed-frontend-4mb2et4raa-uc.a.run.app",  # Alternative Cloud Run URL format
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI client lazily to avoid blocking if key is missing
openai_client = None

def get_openai_client():
    """Lazy load OpenAI client to avoid blocking startup."""
    global openai_client
    if openai_client is None:
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set in environment")
        openai_client = OpenAI(api_key=api_key)
        logger.info("✅ OpenAI client initialized")
    return openai_client

# Load PubMedBERT model lazily (on first use) to avoid blocking startup
# This allows Cloud Run to start the container faster
embedding_model = None

def get_embedding_model():
    """Lazy load the embedding model on first use."""
    global embedding_model
    if embedding_model is None:
        print("🔄 Loading PubMedBERT model (first request)...")
        try:
            embedding_model = SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext')
            print("✅ PubMedBERT model loaded successfully")
        except Exception as e:
            logger.error(f"❌ Error loading PubMedBERT: {e}")
            raise
    return embedding_model

# Initialize Groq lazily if available (faster/cheaper alternative to OpenAI)
groq_client = None

def get_groq_client():
    """Lazy load Groq client to avoid blocking startup."""
    global groq_client
    if groq_client is None and GROQ_AVAILABLE:
        api_key = os.getenv('GROQ_API_KEY')
        if api_key:
            try:
                groq_client = Groq(api_key=api_key)
                logger.info("✅ Groq client initialized (using for RAG)")
            except Exception as e:
                logger.warning(f"⚠️  Groq initialization failed: {e}, falling back to OpenAI")
                groq_client = None
        else:
            logger.info("ℹ️  Groq not available, using OpenAI for RAG")
    return groq_client

# Initialize Qdrant lazily to avoid blocking startup
qdrant_client = None
qdrant_collection = "oncology_documents"

def get_qdrant_client():
    """Lazy load Qdrant client to avoid blocking startup."""
    global qdrant_client
    if qdrant_client is None:
        qdrant_url = os.getenv('QDRANT_URL', 'http://localhost:6333')
        qdrant_api_key = os.getenv('QDRANT_API_KEY')
        try:
            if qdrant_api_key:
                qdrant_client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
            else:
                qdrant_client = QdrantClient(url=qdrant_url)
            logger.info(f"✅ Qdrant client initialized: {qdrant_url}")
        except Exception as e:
            logger.error(f"❌ Qdrant initialization failed: {e}")
            raise
    return qdrant_client

# Initialize Neo4j (handle both NEO4J_USER and NEO4J_USERNAME)
neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
neo4j_user = os.getenv('NEO4J_USER') or os.getenv('NEO4J_USERNAME', 'neo4j')
neo4j_password = os.getenv('NEO4J_PASSWORD')

# Only initialize Neo4j if URI is not localhost (won't work in Cloud Run)
# Don't block startup - connect lazily on first use
neo4j_driver = None
def get_neo4j_driver():
    """Lazy load Neo4j driver to avoid blocking startup."""
    global neo4j_driver
    if neo4j_driver is None:
        neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        neo4j_user = os.getenv('NEO4J_USER') or os.getenv('NEO4J_USERNAME', 'neo4j')
        neo4j_password = os.getenv('NEO4J_PASSWORD')
        
        if neo4j_uri and not ('localhost' in neo4j_uri or '127.0.0.1' in neo4j_uri):
            try:
                neo4j_driver = GraphDatabase.driver(
                    neo4j_uri,
                    auth=(neo4j_user, neo4j_password)
                )
                # Test connection
                with neo4j_driver.session() as session:
                    session.run("RETURN 1")
                logger.info("✅ Neo4j connected")
            except Exception as e:
                logger.warning(f"⚠️  Neo4j connection failed: {e}")
                neo4j_driver = None
        else:
            logger.info("ℹ️  Neo4j URI is localhost - skipping (won't work in Cloud Run)")
    return neo4j_driver


# Request/Response models
class ChatRequest(BaseModel):
    query: str
    conversation_history: Optional[List[Dict]] = []


class ChatResponse(BaseModel):
    response: str
    sources: List[Dict]
    confidence: float


class PatientComparisonRequest(BaseModel):
    age: Optional[int] = None
    gender: Optional[str] = None  # Male, Female
    cancer_type: Optional[str] = None
    stage: Optional[str] = None  # Stage I, Stage II, Stage III, Stage IV
    histology: Optional[str] = None
    molecular_markers: Optional[str] = None  # Comma-separated
    performance_status: Optional[str] = None  # ECOG 0, ECOG 1, ECOG 2
    comorbidities: Optional[str] = None  # Comma-separated
    smoking_status: Optional[str] = None  # Never, Former, Current
    treatment_modality: Optional[str] = None


class PatientComparisonResponse(BaseModel):
    matching_documents: List[Dict]
    patient_characteristics: Dict
    treatment_options: List[Dict]
    outcomes: List[Dict]


class SearchRequest(BaseModel):
    query: str
    cancer_type: Optional[str] = None
    limit: int = 10


class SearchResponse(BaseModel):
    results: List[Dict]
    total: int


def generate_embedding(text: str) -> List[float]:
    """Generate PubMedBERT embedding for text."""
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_numpy=True)
    return embedding.tolist()


def retrieve_chunks_rag(question: str, limit: int = 20) -> List:
    """
    Enhanced retrieval using RAG pipeline approach.
    Tries filtered search first (prefers treatment sections), falls back to unfiltered if no results.
    """
    query_embedding = generate_embedding(question)
    client = get_qdrant_client()
    
    # First try with filter to prefer treatment-related sections
    flt = Filter(
        should=[
            FieldCondition(key="section", match=MatchValue(value="treatment")),
            FieldCondition(key="section", match=MatchValue(value="# Methods")),
            FieldCondition(key="section", match=MatchValue(value="## Radiotherapy")),
            FieldCondition(key="chunk_type", match=MatchValue(value="treatment")),
            FieldCondition(key="chunk_type", match=MatchValue(value="results")),
        ]
    )
    
    try:
        results = client.query_points(
            collection_name=qdrant_collection,
            query=query_embedding,
            limit=limit,
            with_payload=True,
            with_vectors=False,
            query_filter=flt
        )
        
        # If we got results, return them
        if results.points:
            return results.points
    except Exception as e:
        logger.warning(f"Filtered search failed: {e}, trying unfiltered")
    
    # Fallback: search without filter if filtered search returned no results
    logger.info("No results with filter, trying unfiltered search")
    results = client.query_points(
        collection_name=qdrant_collection,
        query=query_embedding,
        limit=limit,
        with_payload=True,
        with_vectors=False
    )
    
    return results.points


def build_rag_context(points: List) -> str:
    """Build context string from retrieved chunks (from chat_rag.py)."""
    ctx = ""
    for i, p in enumerate(points, 1):
        doc_id = p.payload.get('doc_id', 'unknown')
        section = p.payload.get('section', 'N/A')
        text = p.payload.get("text", "")
        ctx += f"\n\n### Source {i} ({doc_id}, {section}):\n{text}"
    return ctx


def generate_rag_response(question: str, context: str, use_groq: bool = True) -> str:
    """
    Generate RAG response using Groq (if available) or OpenAI.
    Uses a very flexible prompt that always provides helpful answers.
    """
    # Check if context is empty or too short
    if not context or len(context.strip()) < 50:
        return "No relevant documents found in the knowledge base for this question."
    
    prompt = f"""You are an expert oncology assistant. Answer the question using the provided clinical trial documents.

CLINICAL TRIAL DOCUMENTS:
{context}

QUESTION:
{question}

INSTRUCTIONS:
- ALWAYS provide a helpful answer using the available sources
- You MUST reference at least 3 different sources in your answer using proper citation format: [Source 1], [Source 2], [Source 3], etc.
- Format citations inline like this: "According to [Source 1]..." or "Studies show [Source 2, Source 3] that..."
- Be flexible and interpret the question broadly - use related information even if it's not an exact match
- For patient-specific questions (age, cancer type, Gleason scores, stages), provide general treatment options from similar cases
- If specific details aren't in the context, use the most relevant information available and explain it applies to similar cases
- Combine information from multiple sources to provide comprehensive answers
- NEVER say "Not found" or "not in the retrieved documents" - always provide the best available answer using the sources
- Focus on treatment options, outcomes, side effects, and evidence from the clinical trials provided
- If multiple treatment approaches exist, mention all relevant options from different sources
- At the end of your answer, include a "References" section listing all cited sources in order: [Source 1] doc_id, [Source 2] doc_id, etc.

Provide a comprehensive, evidence-based answer that cites at least 3 sources with properly formatted citations:
"""
    
    groq = get_groq_client()
    if use_groq and groq:
        try:
            response = groq.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"⚠️  Groq error: {e}, falling back to OpenAI")
            use_groq = False
    
    # Fallback to OpenAI
    client = get_openai_client()
    response = client.chat.completions.create(
        model=os.getenv('OPENAI_MODEL', 'gpt-4o'),
        messages=[
            {"role": "system", "content": "You are an expert oncology assistant. Answer questions based on the provided clinical trial documents."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )
    return response.choices[0].message.content


@app.get("/")
@app.get("/health")
def root():
    """Health check endpoint - responds immediately without loading model."""
    return {
        "message": "Exueed Oncology API",
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/api/chat",
            "agent_query": "/api/agent/query",
            "search": "/api/search",
            "patient_comparison": "/api/patient-comparison",
            "stats": "/api/stats"
        }
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Agent/chatbot endpoint for answering oncology questions using RAG pipeline.
    Uses enhanced retrieval from embed_and_search.py and chat_rag.py.
    Compatible with exueed.com frontend.
    """
    try:
        # Use enhanced RAG retrieval (from embed_and_search.py)
        # Get at least 30 documents to ensure we have enough for 3+ sources
        search_results = retrieve_chunks_rag(request.query, limit=30)
        
        if not search_results:
            return ChatResponse(
                response="No relevant documents found in the knowledge base.",
                sources=[],
                confidence=0.0
            )
        
        # Build context using RAG pipeline format (from chat_rag.py)
        context = build_rag_context(search_results)
        
        # Extract sources for response - ensure we include at least top 10 sources
        # This gives the LLM enough options to cite at least 3
        sources = []
        for i, result in enumerate(search_results[:15], 1):  # Include top 15 sources
            payload = result.payload
            score = getattr(result, 'score', 0.0)
            sources.append({
                "doc_id": payload.get('doc_id', 'unknown'),
                "cancer_type": payload.get('cancer_type', 'N/A'),
                "section": payload.get('section', 'N/A'),
                "chunk_type": payload.get('chunk_type', 'N/A'),
                "score": float(score)
            })
        
        # Query Neo4j for ontology relationships (optional enhancement)
        ontology_docs = []
        driver = get_neo4j_driver()
        if driver is not None:
            try:
                with driver.session() as session:
                    ontology_results = session.run("""
                        MATCH (d:Document)-[:HAS_ONTOLOGY_TERM]->(o:OntologyTerm)
                        WHERE toLower(o.code) CONTAINS toLower($query) OR toLower(o.name) CONTAINS toLower($query)
                        RETURN d.doc_id as doc_id, collect(o.code) as ontology_terms
                        LIMIT 5
                    """, query=request.query)
                    
                    ontology_docs = [record for record in ontology_results]
            except Exception as e:
                print(f"Neo4j ontology query error: {e}")
        
        # Generate response using RAG pipeline (Groq if available, else OpenAI)
        use_groq = get_groq_client() is not None
        answer = generate_rag_response(request.query, context, use_groq=use_groq)
        
        # Calculate confidence (based on Qdrant search scores)
        if search_results:
            scores = [getattr(r, 'score', 0.0) for r in search_results]
            avg_score = sum(scores) / len(scores) if scores else 0.0
            confidence = min(0.95, max(0.5, avg_score * 1.2))  # Scale cosine similarity to confidence
        else:
            confidence = 0.5
        
        return ChatResponse(
            response=answer,
            sources=sources,
            confidence=confidence
        )
    
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error. Please try again.")


@app.post("/api/agent/query")
@app.get("/api/agent/query")
async def agent_query(
    request: Optional[ChatRequest] = None,
    question: Optional[str] = FastAPIQuery(None, description="The question to answer (GET)"),
    mode: Optional[str] = FastAPIQuery("naive", description="Query mode (naive or enhanced)")
):
    """
    Agent/chatbot endpoint for answering oncology questions using RAG pipeline.
    Supports both POST (with ChatRequest body) and GET (with query params) for frontend compatibility.
    Uses enhanced retrieval from embed_and_search.py and chat_rag.py.
    """
    try:
        # Handle both POST (body) and GET (query params)
        if request and request.query:
            query_text = request.query
        elif question:
            query_text = question
        else:
            raise HTTPException(status_code=400, detail="Missing 'query' or 'question' parameter")
        
        # Use enhanced RAG retrieval (from embed_and_search.py)
        # Get at least 30 documents for better answers with multiple sources
        search_results = retrieve_chunks_rag(query_text, limit=30)
        
        if not search_results:
            return {
                "response": "No relevant documents found in the knowledge base.",
                "sources": [],
                "confidence": 0.0
            }
        
        # Build context using RAG pipeline format (from chat_rag.py)
        context = build_rag_context(search_results)
        
        # Extract sources for response - include top 15 to ensure LLM has options for 3+ sources
        sources = []
        for i, result in enumerate(search_results[:15], 1):  # Include top 15 sources
            payload = result.payload
            score = getattr(result, 'score', 0.0)
            sources.append({
                "doc_id": payload.get('doc_id', 'unknown'),
                "cancer_type": payload.get('cancer_type', 'N/A'),
                "section": payload.get('section', 'N/A'),
                "chunk_type": payload.get('chunk_type', 'N/A'),
                "score": float(score)
            })
        
        # Query Neo4j for ontology relationships (optional enhancement)
        ontology_docs = []
        driver = get_neo4j_driver()
        if driver is not None:
            try:
                with driver.session() as session:
                    ontology_results = session.run("""
                        MATCH (d:Document)-[:HAS_ONTOLOGY_TERM]->(o:OntologyTerm)
                        WHERE toLower(o.code) CONTAINS toLower($query) OR toLower(o.name) CONTAINS toLower($query)
                        RETURN d.doc_id as doc_id, collect(o.code) as ontology_terms
                        LIMIT 5
                    """, query=query_text)
                    
                    ontology_docs = [record for record in ontology_results]
            except Exception as e:
                print(f"Neo4j ontology query error: {e}")
        
        # Generate response using RAG pipeline (Groq if available, else OpenAI)
        use_groq = get_groq_client() is not None
        answer = generate_rag_response(query_text, context, use_groq=use_groq)
        
        # Calculate confidence (based on Qdrant search scores)
        if search_results:
            scores = [getattr(r, 'score', 0.0) for r in search_results]
            avg_score = sum(scores) / len(scores) if scores else 0.0
            confidence = min(0.95, max(0.5, avg_score * 1.2))  # Scale cosine similarity to confidence
        else:
            confidence = 0.5
        
        return {
            "response": answer,
            "sources": sources,
            "confidence": confidence
        }
    
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error. Please try again.")


@app.post("/api/patient-comparison", response_model=PatientComparisonResponse)
@app.post("/api/patient/match", response_model=PatientComparisonResponse)  # Alias for frontend compatibility
async def patient_comparison(request: PatientComparisonRequest):
    """
    Find documents matching patient characteristics for comparison.
    Supports all patient matching fields from https://exueed.com/patient-matching.html
    """
    try:
        # Build semantic query from patient characteristics
        query_parts = ["patient characteristics", "treatment outcomes"]
        if request.cancer_type:
            query_parts.append(request.cancer_type)
        if request.stage:
            query_parts.append(request.stage)
        if request.treatment_modality:
            query_parts.append(request.treatment_modality)
        
        query_text = " ".join(query_parts)
        query_embedding = generate_embedding(query_text)
        
        # Build Qdrant filter from patient characteristics
        filter_conditions = []
        if request.cancer_type:
            filter_conditions.append(
                FieldCondition(key="cancer_type", match=MatchValue(value=request.cancer_type))
            )
        if request.treatment_modality:
            filter_conditions.append(
                FieldCondition(
                    key="treatment_modality",
                    match=MatchAny(any=[request.treatment_modality])
                )
            )
        
        qdrant_filter = Filter(must=filter_conditions) if filter_conditions else None
        
        # Search Qdrant with filters
        client = get_qdrant_client()
        search_response = client.query_points(
            collection_name=qdrant_collection,
            query=query_embedding,
            query_filter=qdrant_filter,
            limit=50,  # Get more results to filter by additional criteria
            with_payload=True
        )
        search_results = search_response.points
        
        # Filter and score by all patient characteristics
        matching_docs = []
        for result in search_results:
            payload = result.payload
            score = float(result.score) if hasattr(result, 'score') else 0.0
            
            # Filter by age range
            if request.age:
                age_range = payload.get('age_range', '')
                if age_range:
                    try:
                        if '-' in age_range:
                            min_age, max_age = map(int, age_range.split('-'))
                            if not (min_age <= request.age <= max_age):
                                continue  # Skip if age doesn't match
                            else:
                                score *= 1.2  # Boost score for age match
                    except:
                        pass
            
            # Boost score for cancer type match
            if request.cancer_type and payload.get('cancer_type') == request.cancer_type:
                score *= 1.3
            
            # Boost score for treatment modality match
            if request.treatment_modality:
                doc_treatments = payload.get('treatment_modality', [])
                if isinstance(doc_treatments, str):
                    doc_treatments = [t.strip() for t in doc_treatments.split(',')]
                elif isinstance(doc_treatments, list):
                    doc_treatments = [str(t) for t in doc_treatments]
                
                if request.treatment_modality.lower() in [t.lower() for t in doc_treatments]:
                    score *= 1.2
            
            # Check for stage, histology, molecular markers, performance status, comorbidities, smoking in text
            text_content = payload.get('text', '').lower()
            
            if request.stage and request.stage.lower() in text_content:
                score *= 1.1
            
            if request.histology and request.histology.lower() in text_content:
                score *= 1.1
            
            if request.molecular_markers:
                markers = [m.strip().lower() for m in request.molecular_markers.split(',')]
                found_markers = sum(1 for m in markers if m in text_content)
                if found_markers > 0:
                    score *= (1 + 0.1 * found_markers)  # Boost for each matching marker
            
            if request.performance_status:
                ps_terms = ['ecog', 'performance status', request.performance_status.lower()]
                if any(term in text_content for term in ps_terms):
                    score *= 1.1
            
            if request.comorbidities:
                comorbidities = [c.strip().lower() for c in request.comorbidities.split(',')]
                found_comorbidities = sum(1 for c in comorbidities if c in text_content)
                if found_comorbidities > 0:
                    score *= (1 + 0.1 * found_comorbidities)
            
            if request.smoking_status:
                smoking_terms = ['smoking', 'smoker', request.smoking_status.lower()]
                if any(term in text_content for term in smoking_terms):
                    score *= 1.05
            
            treatment_modality = payload.get('treatment_modality', 'N/A')
            if isinstance(treatment_modality, list):
                treatment_modality = ', '.join(treatment_modality)
            
            matching_docs.append({
                "doc_id": payload.get('doc_id', 'unknown'),
                "cancer_type": payload.get('cancer_type', 'N/A'),
                "age_range": payload.get('age_range', 'N/A'),
                "treatment_modality": treatment_modality,
                "section": payload.get('section', 'N/A'),
                "content": payload.get('text', '')[:500],
                "score": score
            })
        
        # Sort by score and take top matches
        matching_docs.sort(key=lambda x: x['score'], reverse=True)
        matching_docs = matching_docs[:20]  # Top 20 matches
        
        # Query Neo4j for patient characteristics (only if connected)
        treatment_options = []
        driver = get_neo4j_driver()
        if driver is not None:
            try:
                with driver.session() as session:
                    # Get treatment options
                    treatment_query = """
                        MATCH (d:Document)-[:DESCRIBES_TREATMENT]->(t:Treatment)
                    """
                    if request.cancer_type:
                        treatment_query += """
                            MATCH (d)-[:HAS_CANCER_TYPE]->(c:CancerType {name: $cancer_type})
                        """
                    treatment_query += """
                        RETURN DISTINCT t.name as treatment, count(d) as doc_count
                        ORDER BY doc_count DESC
                        LIMIT 10
                    """
                    
                    treatment_results = session.run(
                        treatment_query,
                        cancer_type=request.cancer_type
                    )
                    
                    treatment_options = [
                        {"treatment": record['treatment'], "document_count": record['doc_count']}
                        for record in treatment_results
                    ]
            except Exception as e:
                print(f"Neo4j treatment query error: {e}")
        
        # Aggregate patient characteristics
        patient_characteristics = {
            "age_ranges": list(set(doc.get('age_range', '') for doc in matching_docs if doc.get('age_range'))),
            "cancer_types": list(set(doc.get('cancer_type', '') for doc in matching_docs if doc.get('cancer_type'))),
            "treatment_modalities": list(set(doc.get('treatment_modality', '') for doc in matching_docs if doc.get('treatment_modality')))
        }
        
        # Get outcomes (simplified - would need more sophisticated extraction)
        outcomes = [
            {
                "doc_id": doc['doc_id'],
                "summary": doc['content'][:200]
            }
            for doc in matching_docs if doc.get('section') == 'outcomes'
        ]
        
        return PatientComparisonResponse(
            matching_documents=matching_docs[:10],
            patient_characteristics=patient_characteristics,
            treatment_options=treatment_options,
            outcomes=outcomes
        )
    
    except Exception as e:
        logger.error(f"Error in patient_comparison endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error. Please try again.")


@app.post("/api/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Semantic search across all documents.
    """
    try:
        query_embedding = generate_embedding(request.query)
        
        # Build Qdrant filter
        qdrant_filter = None
        if request.cancer_type:
            qdrant_filter = Filter(
                must=[FieldCondition(key="cancer_type", match=MatchValue(value=request.cancer_type))]
            )
        
        # Search Qdrant
        client = get_qdrant_client()
        search_response = client.query_points(
            collection_name=qdrant_collection,
            query=query_embedding,  # Direct vector list
            query_filter=qdrant_filter,
            limit=request.limit,
            with_payload=True
        )
        search_results = search_response.points
        
        formatted_results = []
        for result in search_results:
            payload = result.payload
            formatted_results.append({
                "doc_id": payload.get('doc_id', 'unknown'),
                "cancer_type": payload.get('cancer_type', 'N/A'),
                "section": payload.get('section', 'N/A'),
                "content": payload.get('text', '')[:500],
                "relevance_score": result.score
            })
        
        return SearchResponse(
            results=formatted_results,
            total=len(formatted_results)
        )
    
    except Exception as e:
        logger.error(f"Error in patient_comparison endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error. Please try again.")


@app.get("/api/stats")
async def get_stats():
    """
    Get database statistics.
    Shows Qdrant and Neo4j document counts.
    """
    try:
        # Qdrant stats
        client = get_qdrant_client()
        collection_info = client.get_collection(qdrant_collection)
        count = collection_info.points_count
        
        # Neo4j stats (only if connected)
        doc_count = 0
        cancer_types = []
        treatments = []
        neo4j_connected = False
        
        driver = get_neo4j_driver()
        if driver is not None:
            try:
                with driver.session() as session:
                    doc_result = session.run("MATCH (d:Document) RETURN count(d) as count")
                    doc_count = doc_result.single()['count'] if doc_result.peek() else 0
                    
                    cancer_type_results = session.run("MATCH (c:CancerType) RETURN c.name as name")
                    cancer_types = [c['name'] for c in cancer_type_results if c.get('name')]
                    
                    treatment_results = session.run("MATCH (t:Treatment) RETURN t.name as name")
                    treatments = [t['name'] for t in treatment_results if t.get('name')]
                
                neo4j_connected = True
            except Exception as e:
                print(f"Neo4j stats error: {e}")
                neo4j_connected = False
        else:
            print("ℹ️  Neo4j not connected (localhost URI skipped for Cloud Run)")
        
        return {
            "vector_db_documents": count,
            "neo4j_documents": doc_count,
            "neo4j_connected": neo4j_connected,
            "cancer_types": cancer_types,
            "treatments": treatments,
            "status": "healthy"
        }
    except Exception as e:
        logger.error(f"Error in patient_comparison endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error. Please try again.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

