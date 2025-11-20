#!/bin/bash

# Quick deployment script for exueed.com API

set -e

echo "🚀 Deploying Exueed API to Cloud Run..."
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ Error: .env file not found!"
    echo "Please create a .env file with:"
    echo "  OPENAI_API_KEY=..."
    echo "  QDRANT_URL=..."
    echo "  QDRANT_API_KEY=..."
    echo "  NEO4J_URI=..."
    echo "  NEO4J_USER=neo4j"
    echo "  NEO4J_PASSWORD=..."
    exit 1
fi

# Load environment variables (handle comments and empty lines properly)
# Read .env file and export variables
while IFS= read -r line || [ -n "$line" ]; do
    # Skip comments and empty lines
    line_trimmed=$(echo "$line" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
    if [[ "$line_trimmed" =~ ^# ]] || [[ -z "$line_trimmed" ]]; then
        continue
    fi
    # Export the variable (handle KEY=VALUE format)
    if [[ "$line_trimmed" =~ ^[A-Za-z_][A-Za-z0-9_]*= ]]; then
        export "$line_trimmed" 2>/dev/null || true
    fi
done < .env

# Check required variables
if [ -z "$OPENAI_API_KEY" ] || [ -z "$QDRANT_URL" ]; then
    echo "❌ Error: Missing required environment variables in .env"
    echo "Required: OPENAI_API_KEY, QDRANT_URL"
    exit 1
fi

# Check Neo4j (warn if localhost - won't work in Cloud Run)
if [ -z "$NEO4J_URI" ]; then
    echo "⚠️  Warning: NEO4J_URI not set (patient matching may not work fully)"
elif [[ "$NEO4J_URI" == *"localhost"* ]] || [[ "$NEO4J_URI" == *"127.0.0.1"* ]]; then
    echo "⚠️  Warning: NEO4J_URI is set to localhost ($NEO4J_URI)"
    echo "   This won't work in Cloud Run. You need a cloud Neo4j instance."
    echo "   Options: Neo4j Aura, Neo4j on GCP VM, or Neo4j Cloud"
    echo "   Continuing deployment anyway (some features may not work)..."
fi

# Optional: GROQ_API_KEY (for faster RAG)
if [ -z "$GROQ_API_KEY" ]; then
    echo "⚠️  Warning: GROQ_API_KEY not set (will use OpenAI for RAG)"
fi

echo "✅ Environment variables loaded"
echo ""

# Deploy to Cloud Run
echo "📦 Building and deploying to Cloud Run..."
echo "   This will take a few minutes..."

# Build env vars string
ENV_VARS="OPENAI_API_KEY=$OPENAI_API_KEY,QDRANT_URL=$QDRANT_URL,QDRANT_API_KEY=$QDRANT_API_KEY"

# Add Neo4j if set (and not localhost for production)
# Handle both NEO4J_USER and NEO4J_USERNAME
NEO4J_USER_VAL=${NEO4J_USER:-${NEO4J_USERNAME:-neo4j}}
if [ -n "$NEO4J_URI" ] && [[ ! "$NEO4J_URI" == *"localhost"* ]] && [[ ! "$NEO4J_URI" == *"127.0.0.1"* ]]; then
    ENV_VARS="$ENV_VARS,NEO4J_URI=$NEO4J_URI,NEO4J_USER=$NEO4J_USER_VAL,NEO4J_PASSWORD=${NEO4J_PASSWORD}"
elif [ -n "$NEO4J_URI" ]; then
    echo "⚠️  Skipping localhost Neo4j URI for Cloud Run deployment"
fi

# Add GROQ_API_KEY if set
if [ -n "$GROQ_API_KEY" ]; then
    ENV_VARS="$ENV_VARS,GROQ_API_KEY=$GROQ_API_KEY"
fi

gcloud run deploy exueed-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="$ENV_VARS" \
  --memory 4Gi \
  --cpu 2 \
  --timeout 900 \
  --port 8000 \
  --min-instances 0 \
  --max-instances 10 \
  --cpu-boost

echo ""
echo "✅ Deployment complete!"
echo ""

# Get the service URL
SERVICE_URL=$(gcloud run services describe exueed-api --platform managed --region us-central1 --format 'value(status.url)' 2>/dev/null || echo "")

if [ -n "$SERVICE_URL" ]; then
    echo "🌐 Your API is live at:"
    echo "   $SERVICE_URL"
    echo ""
    echo "📝 Next steps:"
    echo "1. Update frontend .env.local with:"
    echo "   API_URL=$SERVICE_URL"
    echo "   NEXT_PUBLIC_API_URL=$SERVICE_URL"
    echo ""
    echo "2. Test the API:"
    echo "   curl $SERVICE_URL/"
    echo ""
    echo "3. Test patient matching:"
    echo "   curl -X POST $SERVICE_URL/api/patient/match -H 'Content-Type: application/json' -d '{\"age\":70,\"cancer_type\":\"prostate\"}'"
    echo ""
    echo "4. Update your exueed.com frontend to use this API URL"
else
    echo "⚠️  Could not get service URL. Check deployment status:"
    echo "   gcloud run services list --platform managed --region us-central1"
fi

