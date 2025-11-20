# Deploy Frontend to exueed.com

## ✅ Frontend Setup Complete!

Your frontend is now in `/Users/aysha/Desktop/eX-ingest/frontend` and configured to use the deployed API.

## Current Status

- ✅ Frontend copied to eX-ingest/frontend
- ✅ All API URLs updated to production: `https://exueed-api-794803318556.us-central1.run.app`
- ✅ .env.local configured
- ✅ All pages updated (Search, Agent, Patient Comparison)
- ✅ Home page updated to use vector search

## Deploy to exueed.com

### Option 1: Deploy with Vercel (Recommended)

1. **Install Vercel CLI** (if not installed):
   ```bash
   npm i -g vercel
   ```

2. **Deploy:**
   ```bash
   cd /Users/aysha/Desktop/eX-ingest/frontend
   vercel
   ```

3. **Set environment variables in Vercel dashboard:**
   - Go to your project settings
   - Add:
     - `API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
     - `NEXT_PUBLIC_API_URL` = `https://exueed-api-794803318556.us-central1.run.app`

4. **Connect to exueed.com domain:**
   - In Vercel dashboard → Settings → Domains
   - Add `exueed.com` and `www.exueed.com`

### Option 2: Deploy with Netlify

1. **Install Netlify CLI:**
   ```bash
   npm i -g netlify-cli
   ```

2. **Deploy:**
   ```bash
   cd /Users/aysha/Desktop/eX-ingest/frontend
   netlify deploy --prod
   ```

3. **Set environment variables in Netlify dashboard**

### Option 3: Build and Deploy Manually

1. **Build the frontend:**
   ```bash
   cd /Users/aysha/Desktop/eX-ingest/frontend
   npm install
   npm run build
   ```

2. **The `out` or `.next` folder contains the built site**

3. **Deploy to your hosting provider**

## Test Locally First

Before deploying, test locally:

```bash
cd /Users/aysha/Desktop/eX-ingest/frontend
npm install
npm run dev
```

Then visit `http://localhost:3000` and test:
- Search functionality
- Agent/Chat functionality
- Patient comparison functionality

## Environment Variables for Production

Make sure these are set in your deployment platform:

```bash
API_URL=https://exueed-api-794803318556.us-central1.run.app
NEXT_PUBLIC_API_URL=https://exueed-api-794803318556.us-central1.run.app
```

## Features Available

✅ **Search** (`/search`) - Semantic search across documents
✅ **Agent** (`/agent`) - AI chat with RAG
✅ **Patient Comparison** (`/patient-comparison`) - Find matching clinical trials
✅ **Home** (`/`) - Quick search interface

## Next Steps

1. Test locally: `npm run dev`
2. Deploy to Vercel/Netlify
3. Connect domain: exueed.com
4. Test all features on production

Your frontend is ready to deploy! 🚀

