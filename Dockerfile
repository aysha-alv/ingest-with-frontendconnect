FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first (for better caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download PubMedBERT model during build (avoids rate limiting at runtime)
# This caches the model in the Docker image
RUN python3 -c "from sentence_transformers import SentenceTransformer; print('Downloading PubMedBERT model...'); SentenceTransformer('microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext'); print('✅ Model downloaded and cached')"

# Copy application files
COPY api_service.py .
COPY patient_comparison.py .
COPY start_api.sh .

# Make startup script executable
RUN chmod +x start_api.sh

# Expose port
EXPOSE 8000

# Health check (simpler, waits longer for startup)
HEALTHCHECK --interval=30s --timeout=30s --start-period=180s --retries=3 \
  CMD curl -f http://localhost:${PORT:-8000}/ || exit 1

# Run API using startup script (pre-loads model)
# Use PORT env var (Cloud Run sets this)
CMD ["./start_api.sh"]

