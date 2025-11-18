# Neo4j Cloud Setup for Production

## Current Situation

✅ **Neo4j is populated locally** - 3,885 documents with relationships
❌ **API can't connect** - Neo4j URI is `localhost` (won't work in Cloud Run)

## Why Stats Show 0

The deployed API shows `neo4j_documents: 0` because:
- Neo4j URI is set to `neo4j://localhost:7687`
- Cloud Run containers can't access `localhost` (it's the container's localhost, not your Mac)
- The API gracefully skips Neo4j when URI is localhost

## Solution: Set Up Cloud Neo4j

You have 3 options:

### Option 1: Neo4j Aura (Recommended - Easiest)

1. **Sign up**: https://neo4j.com/cloud/aura/
2. **Create free instance** (or paid for production)
3. **Get connection URI** (looks like: `neo4j+s://xxxxx.databases.neo4j.io`)
4. **Update `.env`**:
   ```
   NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your-password
   ```
5. **Migrate data** from local Neo4j to Aura (or re-run embedding pipeline)

### Option 2: Neo4j on GCP VM

1. **Create GCP VM** with Neo4j installed
2. **Expose Neo4j port** (7687) via firewall rules
3. **Update `.env`** with VM's external IP:
   ```
   NEO4J_URI=neo4j://YOUR-VM-IP:7687
   ```

### Option 3: Keep Using Qdrant Only (Current)

The API works great with just Qdrant! Neo4j is mainly for:
- Advanced relationship queries
- Ontology term lookups
- Treatment option aggregation

**Current functionality without Neo4j:**
- ✅ Chat/RAG (uses Qdrant)
- ✅ Semantic search (uses Qdrant)
- ✅ Patient matching (uses Qdrant)
- ⚠️ Treatment options (would be better with Neo4j)

## Quick Fix: Update Stats Message

The stats endpoint now shows `neo4j_connected: false` when Neo4j isn't available, so it's clear what's happening.

## Next Steps

1. **For now**: API works with Qdrant only (28,064 chunks ready!)
2. **Later**: Set up Neo4j Aura and migrate data
3. **Redeploy**: After setting up cloud Neo4j, redeploy API

## Status

✅ **API deployed and working** (Qdrant only)
✅ **Stats endpoint fixed** (shows connection status)
⏳ **Neo4j cloud setup** (optional, for full functionality)

