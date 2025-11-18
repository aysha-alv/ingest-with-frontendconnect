#!/bin/bash
# Script to add Qdrant configuration to .env file

ENV_FILE=".env"
QDRANT_URL="https://78a6e055-65a0-45d8-80b4-1ef77e18b973.us-east4-0.gcp.cloud.qdrant.io:6333"
QDRANT_API_KEY="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.SCAN44zmF9A9BKCck5gtogUpO7GOJaD2hZYJdKtt0to"

echo "Updating .env file with Qdrant configuration..."

# Check if QDRANT_URL already exists
if grep -q "QDRANT_URL" "$ENV_FILE"; then
    echo "QDRANT_URL already exists, updating..."
    # Use sed to update (macOS compatible)
    sed -i '' "s|QDRANT_URL=.*|QDRANT_URL=$QDRANT_URL|" "$ENV_FILE"
else
    echo "QDRANT_URL not found, adding..."
    echo "" >> "$ENV_FILE"
    echo "# Qdrant Cloud Configuration" >> "$ENV_FILE"
    echo "QDRANT_URL=$QDRANT_URL" >> "$ENV_FILE"
fi

# Check if QDRANT_API_KEY already exists
if grep -q "QDRANT_API_KEY" "$ENV_FILE"; then
    echo "QDRANT_API_KEY already exists, updating..."
    sed -i '' "s|QDRANT_API_KEY=.*|QDRANT_API_KEY=$QDRANT_API_KEY|" "$ENV_FILE"
else
    echo "QDRANT_API_KEY not found, adding..."
    echo "QDRANT_API_KEY=$QDRANT_API_KEY" >> "$ENV_FILE"
fi

echo "✓ .env file updated!"
echo ""
echo "Current Qdrant configuration:"
grep "QDRANT" "$ENV_FILE"

