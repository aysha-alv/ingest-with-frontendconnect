# ✅ Deployment Timeout Fix

## Problem
The container was timing out because:
1. **PubMedBERT model loading** takes 1-2 minutes on first startup
2. **Health check** was too aggressive (5s start period)
3. **Memory** might have been insufficient (2Gi)

## Fixes Applied

### 1. Startup Script (`start_api.sh`)
- Pre-loads the model before starting the server
- Shows progress in logs
- Handles PORT environment variable

### 2. Updated Dockerfile
- Increased health check start period to 180s (3 minutes)
- Uses startup script instead of direct uvicorn command
- Added curl for health checks

### 3. Increased Resources
- Memory: 2Gi → 4Gi (model needs more memory)
- Timeout: 300s → 900s (15 minutes)

### 4. Better Logging
- Added print statements to show model loading progress
- Easier to debug in Cloud Run logs

## Deploy Again

The deployment should work now:

```bash
cd /Users/aysha/Desktop/eX-ingest
./quick_deploy.sh
```

## What to Expect

1. **Building** - Takes 2-3 minutes
2. **Model Loading** - Takes 1-2 minutes (you'll see logs)
3. **Server Starting** - Takes 10-20 seconds
4. **Health Check** - Waits up to 3 minutes for startup

Total: ~5-6 minutes for first deployment

## If It Still Fails

Check the logs:
```bash
gcloud run services logs read exueed-api --region us-central1 --limit 50
```

Look for:
- Model loading messages
- Any error messages
- Port binding issues

