#!/bin/bash

# Deploy Frontend to Google Cloud Run
# This script builds and deploys the Next.js frontend to Cloud Run

set -e

echo "🚀 Deploying Exueed Frontend to Cloud Run..."

# Get the directory of this script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: gcloud CLI not found. Please install it first."
    echo "   Visit: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Set project
PROJECT_ID="cds-capston"
REGION="us-central1"
SERVICE_NAME="exueed-frontend"

echo "📋 Configuration:"
echo "   Project: $PROJECT_ID"
echo "   Region: $REGION"
echo "   Service: $SERVICE_NAME"
echo ""

# Set the project
gcloud config set project "$PROJECT_ID" 2>/dev/null || echo "⚠️  Could not set project (may already be set)"

# Get API URL from environment or use default
API_URL="${API_URL:-https://exueed-api-794803318556.us-central1.run.app}"
NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-$API_URL}"

echo "🔗 API URL: $API_URL"
echo ""

# Check if Dockerfile exists
if [ ! -f "Dockerfile" ]; then
    echo "❌ Error: Dockerfile not found in frontend directory"
    exit 1
fi

# Build and deploy to Cloud Run
echo "📦 Building and deploying to Cloud Run..."
echo "   This will take a few minutes..."
echo ""

gcloud run deploy "$SERVICE_NAME" \
    --source . \
    --platform managed \
    --region "$REGION" \
    --allow-unauthenticated \
    --port 8080 \
    --timeout 300 \
    --memory 1Gi \
    --cpu 1 \
    --min-instances 0 \
    --max-instances 10 \
    --set-env-vars "API_URL=$API_URL,NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL" \
    --quiet

# Get the service URL
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" \
    --platform managed \
    --region "$REGION" \
    --format 'value(status.url)' 2>/dev/null || echo "")

if [ -n "$SERVICE_URL" ]; then
    echo ""
    echo "✅ Deployment complete!"
    echo "🌐 Your frontend is live at: $SERVICE_URL"
    echo ""
    echo "📝 Next steps:"
    echo "   1. Test the frontend: $SERVICE_URL"
    echo "   2. Connect your domain (exueed.com) to this service:"
    echo "      - Go to Cloud Run console"
    echo "      - Click on $SERVICE_NAME"
    echo "      - Go to 'Custom Domains' tab"
    echo "      - Add exueed.com and www.exueed.com"
    echo ""
    echo "   3. Or update DNS to point to:"
    echo "      $SERVICE_URL"
    echo ""
else
    echo ""
    echo "⚠️  Deployment completed, but couldn't get service URL."
    echo "   Check Cloud Run console:"
    echo "   https://console.cloud.google.com/run?project=$PROJECT_ID"
    echo ""
fi

