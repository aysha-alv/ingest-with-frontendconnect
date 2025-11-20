# How to Restart/Redeploy Your Frontend

## Step 1: Find Your Frontend Location

Your frontend is likely in one of these locations:
- `/Users/aysha/Desktop/CDS-Capstone-Fork/exueed-production/frontend`
- `/Users/aysha/Desktop/CAP/CDS-Capstone/exueed-production/frontend`

## Step 2: Update Environment Variables

### If Frontend is Local (on your computer):

1. **Navigate to frontend directory:**
   ```bash
   cd /Users/aysha/Desktop/CDS-Capstone-Fork/exueed-production/frontend
   # OR
   cd /Users/aysha/Desktop/CAP/CDS-Capstone/exueed-production/frontend
   ```

2. **Create or update `.env.local` file:**
   ```bash
   # Create the file if it doesn't exist
   touch .env.local
   
   # Add these lines (or update if they exist)
   echo "API_URL=https://exueed-api-794803318556.us-central1.run.app" >> .env.local
   echo "NEXT_PUBLIC_API_URL=https://exueed-api-794803318556.us-central1.run.app" >> .env.local
   ```

3. **Restart the dev server:**
   ```bash
   # Stop current server (Ctrl+C if running)
   # Then start it:
   npm run dev
   # OR
   yarn dev
   # OR
   pnpm dev
   ```

### If Frontend is Deployed (Vercel/Netlify):

#### For Vercel:
1. Go to https://vercel.com
2. Select your project (exueed.com)
3. Go to **Settings** → **Environment Variables**
4. Add/Update:
   - `API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
   - `NEXT_PUBLIC_API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
5. Click **Save**
6. Go to **Deployments** tab
7. Click **Redeploy** on the latest deployment

#### For Netlify:
1. Go to https://app.netlify.com
2. Select your site (exueed.com)
3. Go to **Site configuration** → **Environment variables**
4. Add/Update:
   - `API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
   - `NEXT_PUBLIC_API_URL` = `https://exueed-api-794803318556.us-central1.run.app`
5. Click **Save**
6. Go to **Deploys** tab
7. Click **Trigger deploy** → **Deploy site**

## Step 3: Verify It Works

### Test from Browser Console (on exueed.com):

Open browser console (F12) on exueed.com and run:

```javascript
// Test API connection
fetch('https://exueed-api-794803318556.us-central1.run.app/health')
  .then(r => r.json())
  .then(data => console.log('✅ API connected:', data))
  .catch(err => console.error('❌ Error:', err));
```

### Test Search Functionality:
1. Go to search page on exueed.com
2. Enter: "prostate cancer treatment"
3. Should see results

### Test Chat:
1. Go to chat/agent page
2. Ask: "What are treatment options for prostate cancer?"
3. Should get AI response

## Quick Commands Summary

### Local Development:
```bash
# 1. Go to frontend directory
cd /path/to/frontend

# 2. Update .env.local
echo "API_URL=https://exueed-api-794803318556.us-central1.run.app" > .env.local
echo "NEXT_PUBLIC_API_URL=https://exueed-api-794803318556.us-central1.run.app" >> .env.local

# 3. Restart dev server
npm run dev
```

### Deployed (Vercel/Netlify):
- Update environment variables in dashboard
- Trigger redeploy

## Troubleshooting

**If you get CORS errors:**
- ✅ Already fixed - API CORS is configured for exueed.com
- Make sure you're testing from the exact domain (exueed.com or www.exueed.com)

**If API doesn't respond:**
- Check API is running: `curl https://exueed-api-794803318556.us-central1.run.app/health`
- Check frontend environment variables are set correctly

**If frontend shows old API URL:**
- Clear browser cache
- Hard refresh (Ctrl+Shift+R or Cmd+Shift+R)
- Restart dev server if local

