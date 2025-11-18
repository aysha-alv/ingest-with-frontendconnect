# Quick Start Checklist - What You Need To Do

## 🎯 Your Action Items (In Order)

### 1. Re-Embed Documents (REQUIRED)
```bash
cd /Users/aysha/Desktop/eX-ingest
python3 embed_documents.py --gcp
# OR if loading from local:
python3 embed_documents.py
```
**Why**: Old embeddings don't have `doc_id` in text. New ones do.

**Time**: 30-60 minutes

---

### 2. Verify Connections
```bash
# Check Neo4j
python3 check_neo4j_uri.py

# Check Qdrant
python3 verify_collection.py
```
**Fix any errors before proceeding.**

---

### 3. Deploy API
```bash
cd /Users/aysha/Desktop/eX-ingest
./quick_deploy.sh
```
**Or manually**:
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

**Your API URL**: `https://exueed-api-4mb2et4raa-uc.a.run.app`

---

### 4. Test API
```bash
# Test root
curl https://exueed-api-4mb2et4raa-uc.a.run.app/

# Test agent
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer treatment", "conversation_history": []}'
```

---

### 5. Connect Frontend

**In your frontend project**:

1. **Set environment variable**:
   ```bash
   # .env.local or .env
   NEXT_PUBLIC_API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
   ```

2. **Use frontend examples**:
   - Copy `frontend_examples/AgentTab.tsx`
   - Copy `frontend_examples/PatientComparisonTab.tsx`
   - Copy `frontend_examples/SearchTab.tsx`

3. **Update API URL in each file**:
   ```typescript
   const API_URL = process.env.NEXT_PUBLIC_API_URL || 'https://exueed-api-4mb2et4raa-uc.a.run.app';
   ```

---

## ✅ What's Already Done

- ✅ Embeddings code updated to include `doc_id` and `authors` in chunk text
- ✅ API endpoints implemented (agent, search, patient comparison)
- ✅ Patient comparison filtering fixed for treatment_modality lists
- ✅ Frontend examples ready to use

---

## 📋 Verification Checklist

After completing steps above, verify:

- [ ] Embeddings have doc_id in text (run `python3 view_chunks.py view --limit 1`)
- [ ] API responds (curl test above)
- [ ] Agent endpoint works (curl test above)
- [ ] Frontend connects to API
- [ ] Agent tab works on website
- [ ] Patient comparison tab works on website
- [ ] Search tab works on website

---

## 🆘 If Something Doesn't Work

1. **Check logs**: `gcloud run services logs read exueed-api`
2. **Check environment variables**: Make sure all are set in Cloud Run
3. **Check connections**: Run `check_neo4j_uri.py` and `verify_collection.py`
4. **Check embeddings**: Run `view_chunks.py` to see if doc_id is in text

---

## 📞 Quick Reference

**API URL**: `https://exueed-api-4mb2et4raa-uc.a.run.app`

**Endpoints**:
- Agent: `POST /api/chat`
- Search: `POST /api/search`  
- Patient Comparison: `POST /api/patient-comparison`
- Stats: `GET /api/stats`

**Files to check**:
- `.env` - Environment variables
- `embed_documents.py` - Embedding code (already updated)
- `api_service.py` - API code (already updated)
- `frontend_examples/` - Frontend components (ready to use)

