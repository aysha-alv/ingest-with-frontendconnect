# Fix Neo4j URI and API URL

## ✅ Your API URL

Your deployed API is at:
```
https://exueed-api-4mb2et4raa-uc.a.run.app
```

**Test it:**
```bash
curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats
```

## 🔧 Fix Neo4j URI

### Option 1: If you have Neo4j Aura (Cloud)

1. Go to https://console.neo4j.io/
2. Log in and select your database
3. Click on your database instance
4. Find the "Connection URI" - it looks like:
   ```
   neo4j+s://xxxxx.databases.neo4j.io
   ```
5. Update your `.env` file:
   ```bash
   NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_aura_password
   ```

### Option 2: If Neo4j is on a GCP VM

1. Get your VM's external IP:
   ```bash
   gcloud compute instances list
   ```
2. Update your `.env`:
   ```bash
   NEO4J_URI=bolt://YOUR_VM_EXTERNAL_IP:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_password
   ```

### Option 3: Check what you currently have

Run this to check your Neo4j connection:
```bash
python3 check_neo4j_uri.py
```

## 📝 Update Frontend

In your exueed.com frontend `.env.local`:
```bash
API_URL=https://exueed-api-4mb2et4raa-uc.a.run.app
```

## 🚀 Redeploy API with Correct Neo4j URI

After updating your `.env` file with the correct Neo4J_URI:

```bash
cd /Users/aysha/Desktop/eX-ingest
./quick_deploy.sh
```

Or manually:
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

## ✅ Quick Test Commands

```bash
# Test API root
curl https://exueed-api-4mb2et4raa-uc.a.run.app/

# Test search
curl -X POST https://exueed-api-4mb2et4raa-uc.a.run.app/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer", "limit": 3}'

# Test stats (after fixing Neo4j)
curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats
```

