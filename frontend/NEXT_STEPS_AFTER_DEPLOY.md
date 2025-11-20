# ✅ Frontend Deployed! Next Steps

## 🌐 Your Frontend is Live

**URL:** https://exueed-frontend-794803318556.us-central1.run.app

## 📋 Immediate Actions

### 1. Test the Frontend

Open these URLs in your browser:

- **Home:** https://exueed-frontend-794803318556.us-central1.run.app
- **Search:** https://exueed-frontend-794803318556.us-central1.run.app/search
- **Agent/Chat:** https://exueed-frontend-794803318556.us-central1.run.app/agent
- **Patient Comparison:** https://exueed-frontend-794803318556.us-central1.run.app/patient-comparison
- **Knowledge:** https://exueed-frontend-794803318556.us-central1.run.app/knowledge

### 2. Connect exueed.com Domain

#### Option A: Via Google Cloud Console (Easiest)

1. Go to [Cloud Run Console](https://console.cloud.google.com/run?project=cds-capston)
2. Click on the service: **exueed-frontend**
3. Click the **"MANAGE CUSTOM DOMAINS"** tab (or "Custom Domains")
4. Click **"ADD MAPPING"** or **"Map Domain"**
5. Enter:
   - `exueed.com`
   - `www.exueed.com`
6. Follow the DNS setup instructions (you'll get DNS records to add)
7. Add those DNS records to your domain registrar (where you bought exueed.com)
8. Wait 5-10 minutes for DNS to propagate

#### Option B: Via gcloud CLI

```bash
# Add exueed.com
gcloud run domain-mappings create \
  --service exueed-frontend \
  --domain exueed.com \
  --region us-central1

# Add www.exueed.com
gcloud run domain-mappings create \
  --service exueed-frontend \
  --domain www.exueed.com \
  --region us-central1

# Get DNS records to add
gcloud run domain-mappings describe exueed.com \
  --region us-central1
```

Then add the DNS records to your domain registrar.

### 3. Verify API Connection

1. Open the **Agent** page
2. Open browser DevTools (F12 or Cmd+Option+I)
3. Go to **Console** tab
4. Try asking a question in the agent
5. Check for any errors in the console
6. Verify network requests go to: `https://exueed-api-794803318556.us-central1.run.app`

### 4. Test All Features

#### ✅ Search Feature
- Go to `/search` or home page
- Enter a search query (e.g., "prostate cancer treatment")
- Verify results appear
- Check that sources are displayed

#### ✅ Agent/Chat Feature
- Go to `/agent`
- Ask a question (e.g., "What are the side effects of radiation therapy?")
- Verify response appears
- Check that sources are shown

#### ✅ Patient Comparison
- Go to `/patient-comparison`
- Enter patient details (age, cancer type, etc.)
- Click "Find Matching Trials"
- Verify matching trials appear

## 🔧 Troubleshooting

### Frontend loads but API calls fail

**Check:**
1. API is deployed and running: https://exueed-api-794803318556.us-central1.run.app
2. CORS is configured in `api_service.py` to allow `exueed.com`
3. Environment variables are set in Cloud Run

**Fix:**
```bash
# Check API status
curl https://exueed-api-794803318556.us-central1.run.app/health

# Check frontend environment variables
gcloud run services describe exueed-frontend \
  --region us-central1 \
  --format="value(spec.template.spec.containers[0].env)"
```

### Domain not connecting

**Check:**
1. DNS records are added correctly
2. DNS has propagated (can take up to 48 hours, usually 5-10 minutes)
3. Domain mapping is active in Cloud Run

**Verify DNS:**
```bash
# Check if DNS is pointing to Cloud Run
dig exueed.com
nslookup exueed.com
```

### Agent not responding

**Check:**
1. API is accessible: `curl https://exueed-api-794803318556.us-central1.run.app/health`
2. API logs for errors: `gcloud run services logs read exueed-api --limit 50`
3. Qdrant and Neo4j are accessible from Cloud Run

## 📝 Quick Reference

**Frontend URL:** https://exueed-frontend-794803318556.us-central1.run.app  
**API URL:** https://exueed-api-794803318556.us-central1.run.app  
**Cloud Run Console:** https://console.cloud.google.com/run?project=cds-capston

## ✅ Success Checklist

- [ ] Frontend loads at Cloud Run URL
- [ ] Search works and returns results
- [ ] Agent/Chat responds to questions
- [ ] Patient comparison finds matching trials
- [ ] Domain exueed.com connected (if applicable)
- [ ] All features work on exueed.com

## 🎉 You're Done!

Once the domain is connected and all features are tested, your website is live and ready to use!

