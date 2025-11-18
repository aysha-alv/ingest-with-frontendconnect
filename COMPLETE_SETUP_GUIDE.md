# Complete Setup Guide - Step by Step

## ✅ What's Already Done

1. ✅ Embeddings now include `doc_id` and `authors` at the top of each chunk text
2. ✅ API endpoints are implemented (agent, search, patient comparison)
3. ✅ Frontend examples are ready

## 📋 Step-by-Step Instructions

### STEP 1: Re-Embed All Documents with New Format

**Why**: Your existing embeddings don't have `doc_id` in the text. You need to re-embed everything.

**What to do**:

```bash
cd /Users/aysha/Desktop/eX-ingest

# Option A: Re-embed from GCP (if your documents are in GCP bucket)
python3 embed_documents.py --gcp

# Option B: Re-embed from local files
python3 embed_documents.py
```

**What this does**:
- Loads all processed documents
- Creates chunks with `doc_id` and `authors` prepended to text
- Stores embeddings in Qdrant
- Stores metadata in Neo4j

**Expected output**:
```
✓ Connected to Qdrant collection: oncology_documents
✓ Connected to Neo4j
📁 Processing processed_prostate (X documents)...
✓ Stored X chunks for doi_XXX in Qdrant
✓ Stored doi_XXX in Neo4j
...
✓ Processed X documents
```

**Time**: This may take 30-60 minutes depending on number of documents.

---

### STEP 2: Verify Your Environment Variables

**Check your `.env` file** (in `/Users/aysha/Desktop/eX-ingest/.env`):

```bash
# Required for embeddings
QDRANT_URL=https://your-qdrant-cluster.qdrant.io  # or http://localhost:6333
QDRANT_API_KEY=your_qdrant_api_key  # if using cloud

NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io  # or bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_neo4j_password

# Required for API
OPENAI_API_KEY=your_openai_key

# Optional for GCP sync
GCP_BUCKET_NAME=your-bucket-name
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
```

**To check your Neo4j URI**:
```bash
python3 check_neo4j_uri.py
```

**To verify Qdrant connection**:
```bash
python3 verify_collection.py
```

---

### STEP 3: Deploy/Update Your API

**If API is already deployed** (Cloud Run):

```bash
cd /Users/aysha/Desktop/eX-ingest

# Make sure your .env has all the correct values
# Then redeploy:
./quick_deploy.sh
```

**Or manually deploy**:
```bash
gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="OPENAI_API_KEY=$OPENAI_API_KEY,QDRANT_URL=$QDRANT_URL,QDRANT_API_KEY=$QDRANT_API_KEY,NEO4J_URI=$NEO4J_URI,NEO4J_USER=neo4j,NEO4J_PASSWORD=$NEO4J_PASSWORD" \
  --memory 2Gi \
  --cpu 2
```

**Your API URL** (from FIX_NEO4J_AND_API.md):
```
https://exueed-api-4mb2et4raa-uc.a.run.app
```

---

### STEP 4: Test the API Endpoints

**Test 1: Root endpoint**:
```bash
curl https://exueed-api-4mb2et4raa-uc.a.run.app/
```

**Expected**: JSON with API info

**Test 2: Stats endpoint**:
```bash
curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats
```

**Expected**: Document counts, cancer types, treatments

**Test 3: Agent/Chat endpoint**:
```bash
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are treatment options for prostate cancer?",
    "conversation_history": []
  }'
```

**Expected**: Response with answer, sources, and confidence

**Test 4: Patient Comparison endpoint**:
```bash
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/patient-comparison \
  -H "Content-Type: application/json" \
  -d '{
    "age": 70,
    "cancer_type": "prostate",
    "treatment_modality": "radiation"
  }'
```

**Expected**: Matching documents with patient characteristics

**Test 5: Search endpoint**:
```bash
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "prostate cancer radiation therapy",
    "cancer_type": "prostate",
    "limit": 5
  }'
```

**Expected**: Search results with relevance scores

---

### STEP 5: Connect Your Frontend

**In your frontend project** (exueed.com):

#### 5.1: Set Environment Variable

Create or update `.env.local`:
```bash
NEXT_PUBLIC_API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
```

Or if using other framework:
```bash
API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
```

#### 5.2: Use the Frontend Examples

Copy the components from `frontend_examples/`:

1. **AgentTab.tsx** - For chatbot/agent
2. **SearchTab.tsx** - For semantic search
3. **PatientComparisonTab.tsx** - For patient matching

**Update the API URL in each file**:
```typescript
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://exueed-api-4mb2et4raa-uc.a.run.app';
```

#### 5.3: Agent Tab Integration

```typescript
// In your AgentTab component
const handleSend = async () => {
  const response = await axios.post(`${API_URL}/api/chat`, {
    query: userQuestion,
    conversation_history: conversationHistory
  });
  
  // response.data.response - the answer
  // response.data.sources - array of source documents
  // response.data.confidence - confidence score
};
```

#### 5.4: Patient Comparison Integration

```typescript
// In your PatientComparisonTab component
const handleCompare = async () => {
  const response = await axios.post(`${API_URL}/api/patient-comparison`, {
    age: patientAge,
    cancer_type: selectedCancerType,
    treatment_modality: selectedTreatment,
    stage: patientStage
  });
  
  // response.data.matching_documents - matching docs
  // response.data.treatment_options - available treatments
  // response.data.patient_characteristics - aggregated data
};
```

#### 5.5: Search Integration

```typescript
// In your SearchTab component
const handleSearch = async () => {
  const response = await axios.post(`${API_URL}/api/search`, {
    query: searchQuery,
    cancer_type: selectedCancerType, // optional
    limit: 20
  });
  
  // response.data.results - search results
  // response.data.total - total count
};
```

---

### STEP 6: Verify Everything Works

#### 6.1: Check Embeddings Have doc_id

```bash
python3 view_chunks.py view --limit 3
```

**Look for**: Chunks should start with "Document ID: doi_XXX"

#### 6.2: Test Agent from Frontend

1. Open your website
2. Go to Agent/Chat tab
3. Ask: "What are treatment options for prostate cancer?"
4. **Expected**: Answer with source documents listed

#### 6.3: Test Patient Comparison

1. Go to Patient Comparison tab
2. Enter:
   - Age: 70
   - Cancer Type: prostate
   - Treatment: radiation
3. Click "Find Matching Documents"
4. **Expected**: List of matching documents with scores

#### 6.4: Test Search

1. Go to Search tab
2. Search: "prostate cancer radiation therapy"
3. **Expected**: Relevant document chunks with scores

---

### STEP 7: Troubleshooting

#### Problem: "No results found"

**Check**:
1. Are embeddings in Qdrant? Run `python3 verify_collection.py`
2. Is Qdrant URL correct in `.env`?
3. Did you re-embed after adding doc_id?

#### Problem: "Connection refused" or API errors

**Check**:
1. Is API deployed? Test: `curl https://exueed-api-4mb2et4raa-uc.a.run.app/`
2. Are environment variables set in Cloud Run?
3. Check API logs: `gcloud run services logs read exueed-api`

#### Problem: Frontend can't connect

**Check**:
1. Is CORS configured? API allows `https://exueed.com` and `https://www.exueed.com`
2. Is API_URL set correctly in frontend?
3. Check browser console for errors

#### Problem: Neo4j connection errors

**Check**:
1. Run `python3 check_neo4j_uri.py`
2. Is NEO4J_URI correct? (should be cloud URI, not localhost)
3. Is NEO4J_PASSWORD correct?

---

## 📊 Summary Checklist

- [ ] Re-embedded all documents with doc_id in text
- [ ] Verified .env file has all correct values
- [ ] Tested Neo4j connection (`check_neo4j_uri.py`)
- [ ] Tested Qdrant connection (`verify_collection.py`)
- [ ] Deployed/updated API to Cloud Run
- [ ] Tested API endpoints (curl commands)
- [ ] Set API_URL in frontend environment
- [ ] Integrated frontend components
- [ ] Tested Agent tab from website
- [ ] Tested Patient Comparison tab from website
- [ ] Tested Search tab from website

---

## 🎯 Quick Reference

**API URL**: `https://exueed-api-4mb2et4raa-uc.a.run.app`

**Endpoints**:
- Agent: `POST /api/chat`
- Search: `POST /api/search`
- Patient Comparison: `POST /api/patient-comparison`
- Stats: `GET /api/stats`

**Key Files**:
- Embeddings: `embed_documents.py`
- API: `api_service.py`
- Frontend examples: `frontend_examples/`

**Environment Variables**:
- `QDRANT_URL` - Your Qdrant cluster URL
- `QDRANT_API_KEY` - Qdrant API key (if cloud)
- `NEO4J_URI` - Neo4j connection URI
- `NEO4J_USER` - Neo4j username (usually "neo4j")
- `NEO4J_PASSWORD` - Neo4j password
- `OPENAI_API_KEY` - OpenAI API key

---

## 🚀 You're Done!

Once all steps are complete:
1. ✅ Embeddings have doc_id in text
2. ✅ Agent works with semantic search
3. ✅ Patient comparison filters by age, cancer type, treatment
4. ✅ Frontend connected and working
5. ✅ All endpoints tested and functional

