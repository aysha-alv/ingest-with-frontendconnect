# Deploy API from Local Terminal (Recommended)

## ✅ Deploy from Local Terminal

**Best Practice**: Deploy from your local Mac terminal. This is the standard way and gives you:
- ✅ Full control over deployment
- ✅ Easy access to your `.env` file
- ✅ Better error messages
- ✅ Ability to test before deploying

## Quick Deploy Steps

### 1. Make sure you're in the right directory
```bash
cd /Users/aysha/Desktop/eX-ingest
```

### 2. Check your .env file
Make sure you have all required variables:
```bash
cat .env | grep -E "OPENAI_API_KEY|QDRANT_URL|NEO4J_URI"
```

Required:
- `OPENAI_API_KEY`
- `QDRANT_URL`
- `QDRANT_API_KEY`
- `NEO4J_URI`
- `NEO4J_USER` (default: neo4j)
- `NEO4J_PASSWORD`

Optional (but recommended):
- `GROQ_API_KEY` (for faster/cheaper RAG)

### 3. Run the deployment script
```bash
./quick_deploy.sh
```

This will:
1. ✅ Load your `.env` variables
2. ✅ Build the Docker image
3. ✅ Deploy to GCP Cloud Run
4. ✅ Show you the API URL

### 4. Update Frontend

After deployment, you'll get an API URL like:
```
https://exueed-api-XXXXX.us-central1.run.app
```

Update your frontend `.env.local`:
```bash
API_URL=https://exueed-api-XXXXX.us-central1.run.app
NEXT_PUBLIC_API_URL=https://exueed-api-XXXXX.us-central1.run.app
```

## Alternative: Manual Deployment

If the script doesn't work, deploy manually:

```bash
# Set your project
gcloud config set project cds-capston

# Deploy
gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="OPENAI_API_KEY=your_key,QDRANT_URL=your_url,QDRANT_API_KEY=your_key,NEO4J_URI=your_uri,NEO4J_USER=neo4j,NEO4J_PASSWORD=your_pass" \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300
```

## Troubleshooting

### Error: "export: `#': not a valid identifier"
✅ **Fixed!** The script now handles comments properly.

### Error: "Missing required environment variables"
Check your `.env` file has all required variables.

### Error: "Permission denied"
Make sure you're authenticated:
```bash
gcloud auth login
gcloud config set project cds-capston
```

## After Deployment

1. **Test the API:**
   ```bash
   curl https://your-api-url.run.app/
   ```

2. **Test Patient Matching:**
   ```bash
   curl -X POST https://your-api-url.run.app/api/patient/match \
     -H "Content-Type: application/json" \
     -d '{"age":70,"cancer_type":"prostate"}'
   ```

3. **Update Frontend:**
   - Update `.env.local` with the API URL
   - Redeploy frontend if needed

## Status

✅ **Deploy from local terminal** (recommended)
✅ **Script fixed** (handles .env comments properly)
✅ **Ready to deploy**

