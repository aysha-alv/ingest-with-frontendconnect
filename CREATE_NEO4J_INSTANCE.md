# How to Create Neo4j Aura Instance

## Step-by-Step Guide

### 1. Go to Neo4j Aura
Visit: **https://neo4j.com/cloud/aura/**

### 2. Sign Up / Log In
- Click "Get Started Free" or "Sign In"
- Use your email or Google account

### 3. Create Database
1. Click **"Create Database"** or **"New Instance"**
2. Choose **"Free Tier"** (50K nodes - enough for your data)
   - Your data: ~3,885 documents + relationships
   - Free tier is sufficient ✅

### 4. Configure Database
- **Name**: `exueed-oncology` (or any name you like)
- **Region**: Choose closest to your GCP region (e.g., `us-east-1` or `us-central1`)
- **Password**: **SAVE THIS PASSWORD!** You'll need it for `.env`

### 5. Wait for Creation
- Takes 2-3 minutes
- You'll see a "Creating..." status

### 6. Get Connection Details
Once created, you'll see:
- **Connection URI**: `neo4j+s://xxxxx.databases.neo4j.io`
- **Username**: Usually `neo4j`
- **Password**: The one you set in step 4

### 7. Update Your `.env` File

```bash
cd /Users/aysha/Desktop/eX-ingest
nano .env
```

**Replace this line:**
```
NEO4J_URI=neo4j://localhost:7687
```

**With your Aura URI:**
```
NEO4J_URI=neo4j+s://xxxxx.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_aura_password_here
```

**Note**: Aura uses `neo4j+s://` (secure) not `neo4j://`

### 8. Test Connection
```bash
python3 check_neo4j_uri.py
```

Should show: ✅ Connected to Neo4j Aura

### 9. Migrate Your Data
```bash
python3 migrate_neo4j_to_cloud.py
```

This will:
- Connect to your local Neo4j (localhost)
- Connect to your Aura instance
- Copy all nodes and relationships
- Verify the migration

### 10. Verify Migration
```bash
python3 check_embeddings.py
```

Should show Neo4j document count > 0

### 11. Redeploy API
```bash
./quick_deploy.sh
```

Now your API will connect to Neo4j Aura! ✅

## Quick Checklist

- [ ] Create Neo4j Aura account
- [ ] Create free database instance
- [ ] Save connection URI and password
- [ ] Update `.env` with Aura URI
- [ ] Run migration script
- [ ] Verify data migrated
- [ ] Redeploy API

## Cost

**Free Tier**: 
- 50,000 nodes
- 175,000 relationships
- Perfect for your use case! ✅

**Paid Plans**: Start at $65/month if you need more

## Troubleshooting

**"Connection refused"**
- Check URI format: `neo4j+s://` (not `neo4j://`)
- Verify password is correct
- Wait 2-3 minutes after creation

**"Authentication failed"**
- Username is usually `neo4j` (not your email)
- Double-check password

**"Can't connect to localhost"**
- Make sure you're using the Aura URI, not localhost
- Check `.env` file has correct values

## Next Steps After Migration

1. ✅ Test API: `curl https://exueed-api-4mb2et4raa-uc.a.run.app/api/stats`
2. ✅ Should show `"neo4j_documents": 3885` (or your actual count)
3. ✅ Test chat endpoint with a question
4. ✅ Test patient matching

Your system will be fully production-ready! 🚀

