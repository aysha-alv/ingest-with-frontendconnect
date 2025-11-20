# Deploy Frontend to Google Cloud Run

## ✅ Quick Deploy

Since you're using Google Cloud Run (like your API), deploy the frontend with one command:

```bash
cd /Users/aysha/Desktop/eX-ingest/frontend
./deploy_frontend.sh
```

That's it! The script will:
1. Build your Next.js app
2. Deploy to Cloud Run
3. Set environment variables
4. Give you the live URL

## 📋 What Gets Deployed

- ✅ All pages (Search, Agent, Patient Comparison, Knowledge)
- ✅ Production API URL configured
- ✅ Environment variables set
- ✅ Standalone build (optimized for Cloud Run)

## 🔗 After Deployment

1. **Get your frontend URL** (shown after deployment)
2. **Connect exueed.com domain:**
   - Go to [Cloud Run Console](https://console.cloud.google.com/run?project=cds-capston)
   - Click on `exueed-frontend`
   - Go to "Custom Domains" tab
   - Click "Add Mapping"
   - Add `exueed.com` and `www.exueed.com`

## 🔄 Update API URL (if needed)

If your API URL changes, update and redeploy:

```bash
export API_URL=https://your-new-api-url.run.app
export NEXT_PUBLIC_API_URL=https://your-new-api-url.run.app
./deploy_frontend.sh
```

Or edit `deploy_frontend.sh` and change the API_URL variable.

## 🧪 Test Locally First (Optional)

Before deploying, test locally:

```bash
cd /Users/aysha/Desktop/eX-ingest/frontend
npm install
npm run dev
```

Visit `http://localhost:3000` and test all features.

## 📝 Manual Deployment (Alternative)

If you prefer to deploy manually:

```bash
cd /Users/aysha/Desktop/eX-ingest/frontend

gcloud run deploy exueed-frontend \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --port 8080 \
    --set-env-vars "API_URL=https://exueed-api-794803318556.us-central1.run.app,NEXT_PUBLIC_API_URL=https://exueed-api-794803318556.us-central1.run.app"
```

## ✅ Verify Deployment

After deployment, test:
- Home page: `/`
- Search: `/search`
- Agent/Chat: `/agent`
- Patient Comparison: `/patient-comparison`
- Knowledge: `/knowledge`

All should connect to your API and work correctly!

