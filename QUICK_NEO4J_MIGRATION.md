# Quick Neo4j Migration Guide

## Option 1: Neo4j Aura (Easiest - 10 minutes)

### 1. Sign Up
- Go to: https://neo4j.com/cloud/aura/
- Create free account
- Click "Create Database"

### 2. Create Database
- Name: `exueed-oncology`
- Region: `us-central1` (or closest to GCP)
- Tier: Free (50K nodes - enough for your 3,885 docs!)
- Set password

### 3. Get Connection String
You'll get:
```
neo4j+s://xxxxx.databases.neo4j.io
Username: neo4j
Password: (your password)
```

### 4. Run Migration
```bash
cd /Users/aysha/Desktop/eX-ingest
python3 migrate_neo4j_to_cloud.py
```

Enter your Aura connection details when prompted.

### 5. Update .env
```bash
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
```

### 6. Redeploy
```bash
./quick_deploy.sh
```

Done! ✅

## Option 2: Re-run Embedding (If Migration Fails)

If migration doesn't work, just re-run the embedding pipeline with cloud Neo4j URI:

1. **Set Aura URI in `.env`** (before running)
2. **Run embedding**:
   ```bash
   python3 embed_documents.py
   ```
3. **This will populate Aura** with all your documents

## What Gets Migrated

- ✅ 3,885 Document nodes
- ✅ 8 CancerType nodes
- ✅ 5 Treatment nodes
- ✅ 26 OntologyTerm nodes
- ✅ 410 Document → CancerType relationships
- ✅ 1,166 Document → Treatment relationships
- ✅ 1,901 Document → OntologyTerm relationships

## After Migration

Your API stats will show:
```json
{
  "vector_db_documents": 28064,
  "neo4j_documents": 3885,
  "neo4j_connected": true,
  "cancer_types": ["prostate", "gyn", ...],
  "treatments": [...],
  "status": "healthy"
}
```

## Cost

**Free tier is enough!** You have:
- 3,885 documents (well under 50K limit)
- ~3,500 relationships (well under 175K limit)

No cost for now! 🎉

