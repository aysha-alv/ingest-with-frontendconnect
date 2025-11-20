# Connect exueed.com to Your API

## ✅ API is Deployed and Working!

**API URL:** `https://exueed-api-794803318556.us-central1.run.app`

## Step 1: Update Frontend Environment Variables

In your **exueed.com frontend project**, update the environment variables:

### Option A: If using `.env.local` (local development)
```bash
API_URL=https://exueed-api-794803318556.us-central1.run.app
NEXT_PUBLIC_API_URL=https://exueed-api-794803318556.us-central1.run.app
```

### Option B: If using `.env.production` (production)
```bash
API_URL=https://exueed-api-794803318556.us-central1.run.app
NEXT_PUBLIC_API_URL=https://exueed-api-794803318556.us-central1.run.app
```

### Option C: If using Vercel/Netlify environment variables
1. Go to your deployment platform dashboard
2. Add environment variables:
   - `API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
   - `NEXT_PUBLIC_API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
3. Redeploy your frontend

## Step 2: Verify Frontend Code

Your frontend should be calling the API like this:

### Search (SearchTab.tsx)
```typescript
const API_URL = process.env.API_URL || process.env.NEXT_PUBLIC_API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

const response = await axios.post(`${API_URL}/api/search`, {
  query,
  cancer_type: cancerType || null,
  limit: 20
});
```

### Chat (AgentTab.tsx)
```typescript
const response = await axios.post(`${API_URL}/api/chat`, {
  query: currentInput,
  conversation_history
});
```

### Patient Comparison (PatientComparisonTab.tsx)
```typescript
const response = await axios.post(`${API_URL}/api/patient-comparison`, {
  age: age || null,
  cancer_type: cancerType || null,
  treatment_modality: treatmentModality || null
});
```

## Step 3: Test the Connection

### Test from Browser Console (on exueed.com)

Open browser console on exueed.com and run:

```javascript
// Test search
fetch('https://exueed-api-794803318556.us-central1.run.app/api/search', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'prostate cancer', limit: 3 })
})
.then(r => r.json())
.then(data => console.log('Search results:', data));

// Test chat
fetch('https://exueed-api-794803318556.us-central1.run.app/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'What are treatment options for prostate cancer?' })
})
.then(r => r.json())
.then(data => console.log('Chat response:', data));
```

If you see CORS errors, the API CORS is already configured for:
- `https://exueed.com`
- `https://www.exueed.com`

## Step 4: Restart/Redeploy Frontend

### If running locally:
```bash
# Stop the dev server (Ctrl+C)
# Then restart:
npm run dev
# or
yarn dev
```

### If deployed (Vercel/Netlify):
- The environment variables will be picked up on next deployment
- Or trigger a redeploy manually

## Step 5: Verify Everything Works

1. **Search Functionality:**
   - Go to search page on exueed.com
   - Enter a query like "prostate cancer treatment"
   - Should see results from your database

2. **Chat/Agent:**
   - Go to chat page
   - Ask: "What are treatment options for prostate cancer?"
   - Should get AI response with sources

3. **Patient Comparison:**
   - Go to patient matching page
   - Enter patient details
   - Should see matching documents

## Troubleshooting

### CORS Errors
- ✅ Already fixed - CORS configured for exueed.com
- If you see errors, check the exact domain matches

### Connection Errors
- Check API URL is correct in frontend
- Verify API is running: `curl https://exueed-api-794803318556.us-central1.run.app/health`

### No Results
- Check Qdrant has data: Already verified (28,064 embeddings)
- Check API logs if needed

## ✅ Summary

1. ✅ API deployed: `https://exueed-api-794803318556.us-central1.run.app`
2. ✅ All endpoints working
3. ✅ CORS configured for exueed.com
4. ⏳ **Next:** Update frontend environment variables
5. ⏳ **Then:** Test on exueed.com

Your API is ready! Just connect the frontend and you're done! 🎉

