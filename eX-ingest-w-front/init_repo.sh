#!/bin/bash
# Initialize new git repository and prepare for first commit

set -e

echo "🚀 Initializing new git repository..."

# Initialize git
git init

# Add all files (respecting .gitignore)
git add .

# Show what will be committed
echo ""
echo "📋 Files to be committed:"
git status --short

echo ""
echo "✅ Repository initialized!"
echo ""
echo "Next steps:"
echo "1. Review the files above"
echo "2. Create .env file (copy from .env.example if needed)"
echo "3. Commit: git commit -m 'Initial commit: Exueed Oncology RAG System'"
echo "4. Add remote: git remote add origin <your-repo-url>"
echo "5. Push: git push -u origin main"
echo ""
echo "⚠️  Make sure .env is NOT committed (it's in .gitignore)"

