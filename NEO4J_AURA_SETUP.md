# Neo4j Aura Setup - Step by Step

## Quick Setup Guide

### Step 1: Create Neo4j Aura Account

1. Go to: https://neo4j.com/cloud/aura/
2. Click "Start Free" or "Sign Up"
3. Create account (or sign in)

### Step 2: Create Database

1. **Click "Create Database"**
2. **Choose:**
   - **Database Type**: Neo4j AuraDB (Free tier available)
   - **Name**: `exueed-oncology`
   - **Region**: Choose closest to your GCP region (us-central1 or us-east)
   - **Version**: Latest (5.x)

3. **Set password** (save this!)
4. **Click "Create"**

### Step 3: Get Connection Details

After creation, you'll see:
- **Connection URI**: `neo4j+s://xxxxx.databases.neo4j.io`
- **Username**: `neo4j`
- **Password**: (the one you set)

**Copy these!**

### Step 4: Migrate Data

Run the migration script:

```bash
cd /Users/aysha/Desktop/eX-ingest
python3 migrate_neo4j_to_cloud.py
```

The script will:
1. Export all data from local Neo4j
2. Save a backup JSON file
3. Import to Neo4j Aura
4. Verify the import

### Step 5: Update .env

Update your `.env` file:

```bash
# Old (localhost)
# NEO4J_URI=neo4j://localhost:7687

# New (Aura)
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-aura-password
```

### Step 6: Test Connection

```bash
cd /Users/aysha/Desktop/eX-ingest
python3 -c "
from neo4j import GraphDatabase
import os
from dotenv import load_dotenv
load_dotenv()

driver = GraphDatabase.driver(
    os.getenv('NEO4J_URI'),
    auth=(os.getenv('NEO4J_USER', 'neo4j'), os.getenv('NEO4J_PASSWORD'))
)

with driver.session() as session:
    result = session.run('MATCH (d:Document) RETURN count(d) as count')
    print(f'✅ Connected! Documents: {result.single()[\"count\"]}')
"
```

### Step 7: Redeploy API

```bash
cd /Users/aysha/Desktop/eX-ingest
./quick_deploy.sh
```

Now the API will connect to Neo4j Aura!

## Alternative: Re-run Embedding Pipeline

If migration doesn't work, you can re-run the embedding pipeline:

```bash
cd /Users/aysha/Desktop/eX-ingest
python3 embed_documents.py
```

But set `NEO4J_URI` to your Aura URI first in `.env`.

## Cost

- **Free Tier**: 50K nodes, 175K relationships (good for testing)
- **Paid Tiers**: Start at ~$65/month (for production)

Your current data:
- 3,885 documents (nodes)
- ~3,500 relationships

**Free tier should work!** ✅

## Status After Migration

✅ **Neo4j in cloud** (accessible from Cloud Run)
✅ **All relationships preserved**
✅ **API can connect**
✅ **Stats endpoint will show correct counts**

