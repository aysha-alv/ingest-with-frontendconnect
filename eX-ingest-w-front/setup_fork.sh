#!/bin/bash
# Setup script to fork and push to original repository

set -e

echo "🔀 Fork Setup Script"
echo "===================="
echo ""

# Get original repo URL
echo "Enter the original repository URL:"
echo "Example: https://github.com/original-owner/repo-name.git"
read -p "Original repo URL: " ORIGINAL_REPO

if [ -z "$ORIGINAL_REPO" ]; then
    echo "❌ Error: Repository URL is required"
    exit 1
fi

# Extract owner and repo name
REPO_NAME=$(basename "$ORIGINAL_REPO" .git)
OWNER=$(echo "$ORIGINAL_REPO" | sed -E 's|https://github.com/([^/]+)/.*|\1|')

echo ""
echo "📋 Repository info:"
echo "   Original: $ORIGINAL_REPO"
echo "   Owner: $OWNER"
echo "   Repo: $REPO_NAME"
echo ""

# Get GitHub username
echo "Enter your GitHub username:"
read -p "Your GitHub username: " YOUR_USERNAME

if [ -z "$YOUR_USERNAME" ]; then
    echo "❌ Error: GitHub username is required"
    exit 1
fi

YOUR_FORK="https://github.com/$YOUR_USERNAME/$REPO_NAME.git"

echo ""
echo "📝 Next steps:"
echo ""
echo "1. Fork the repository on GitHub:"
echo "   Go to: $ORIGINAL_REPO"
echo "   Click the 'Fork' button (top right)"
echo ""
echo "2. After forking, press Enter to continue..."
read -p "Press Enter when you've forked the repo..."

echo ""
echo "🔧 Setting up git remotes..."

# Add your fork as origin
git remote add origin "$YOUR_FORK" 2>/dev/null || git remote set-url origin "$YOUR_FORK"

# Add original as upstream
git remote add upstream "$ORIGINAL_REPO" 2>/dev/null || git remote set-url upstream "$ORIGINAL_REPO"

echo "✅ Remotes configured:"
git remote -v

echo ""
echo "🚀 Pushing to your fork..."
git branch -M main
git push -u origin main

echo ""
echo "✅ Done!"
echo ""
echo "📋 Summary:"
echo "   Your fork: $YOUR_FORK"
echo "   Original: $ORIGINAL_REPO"
echo ""
echo "To create a Pull Request:"
echo "1. Go to: $YOUR_FORK"
echo "2. Click 'Contribute' → 'Open Pull Request'"
echo "3. Select your fork's main branch → original's main branch"

