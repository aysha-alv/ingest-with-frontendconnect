# Qdrant Setup Guide

## What is Qdrant?

Qdrant is a production-ready vector database that outperforms Chroma for production use:
- ✅ Better performance and scalability
- ✅ Advanced filtering capabilities
- ✅ Cloud and self-hosted options
- ✅ Production-grade reliability

## Installation Options

### Option 1: Docker (Recommended for Development)

```bash
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

Access Qdrant UI at: http://localhost:6333/dashboard

### Option 2: Qdrant Cloud (Recommended for Production)

1. Sign up at https://cloud.qdrant.io/
2. Create a free cluster
3. Get your API key and cluster URL
4. Update `.env`:
   ```bash
   QDRANT_URL=https://your-cluster.qdrant.io
   QDRANT_API_KEY=your_api_key
   ```

### Option 3: Local Installation

```bash
# macOS
brew install qdrant

# Linux
curl -fsSL https://get.qdrant.io | sh

# Run
qdrant
```

## Configuration

Add to your `.env` file:

```bash
# Qdrant Configuration
QDRANT_URL=http://localhost:6333  # or your cloud URL
QDRANT_API_KEY=                   # Optional for cloud
```

## Verification

Test Qdrant connection:

```python
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
collections = client.get_collections()
print(f"Connected! Collections: {collections}")
```

## Migration from Chroma

If you have existing Chroma data:
1. Export embeddings from Chroma
2. Run embedding pipeline with Qdrant
3. Old Chroma data will be replaced

## Performance Comparison

| Feature | Chroma | Qdrant |
|---------|--------|--------|
| Production-ready | ⚠️ | ✅ |
| Scalability | Limited | Excellent |
| Filtering | Basic | Advanced |
| Cloud option | ❌ | ✅ |
| Performance | Good | Excellent |

## Troubleshooting

### Issue: "Connection refused"
**Solution:** Make sure Qdrant is running:
```bash
docker ps | grep qdrant
# Or check Qdrant status
curl http://localhost:6333/health
```

### Issue: "Collection not found"
**Solution:** Collection is created automatically on first run of `embed_documents.py`

### Issue: "Out of memory"
**Solution:** For large datasets, use Qdrant Cloud or increase Docker memory:
```bash
docker run -d --name qdrant \
  -p 6333:6333 -p 6334:6334 \
  --memory=4g \
  qdrant/qdrant
```

