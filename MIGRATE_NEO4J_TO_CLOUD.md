# Migrate Neo4j to Cloud - Production Setup

## Current Status

✅ **Local Neo4j**: 3,885 documents with full relationships
- 410 Document → CancerType relationships
- 1,166 Document → Treatment relationships  
- 1,901 Document → OntologyTerm relationships
- 8 Cancer Types
- 5 Treatment modalities
- 26 Ontology Terms

❌ **Problem**: Localhost Neo4j won't work in Cloud Run

## Solution: Neo4j Aura (Recommended)

Neo4j Aura is the easiest cloud option - fully managed, no setup needed.

### Step 1: Create Neo4j Aura Instance

1. **Sign up**: https://neo4j.com/cloud/aura/
   - Free tier available (good for testing)
   - Paid tiers for production

2. **Create database**:
   - Choose region (us-east or us-central for GCP)
   - Set database name: `exueed-oncology`
   - Choose instance size

3. **Get connection details**:
   - Connection URI: `neo4j+s://xxxxx.databases.neo4j.io`
   - Username: `neo4j` (usually)
   - Password: (set during creation)

### Step 2: Export Data from Local Neo4j

Export your local Neo4j data:

```bash
# Option 1: Export using neo4j-admin (if you have access)
neo4j-admin database dump neo4j --to-path=./neo4j-export

# Option 2: Use APOC procedures to export
# (if APOC is installed)
```

### Step 3: Import Data to Neo4j Aura

```bash
# Using cypher-shell or Neo4j Browser
# Connect to Aura instance
# Run import commands
```

### Step 4: Update Environment Variables

Update your `.env` file:

```bash
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-aura-password
```

### Step 5: Redeploy API

```bash
cd /Users/aysha/Desktop/eX-ingest
./quick_deploy.sh
```

## Alternative: Neo4j on GCP VM

If you prefer to host Neo4j yourself on GCP:

1. **Create GCP VM** with Neo4j installed
2. **Expose port 7687** via firewall
3. **Migrate data** from local to VM
4. **Update `.env`** with VM's external IP

## Quick Migration Script

I'll create a script to help migrate your data.

