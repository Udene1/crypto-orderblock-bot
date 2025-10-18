#!/bin/bash

# Quick Git Setup and Push to GitHub
# Usage: bash git_init.sh YOUR_GITHUB_USERNAME

if [ -z "$1" ]; then
    echo "Usage: bash git_init.sh YOUR_GITHUB_USERNAME"
    echo "Example: bash git_init.sh johndoe"
    exit 1
fi

USERNAME=$1
REPO_NAME="crypto-orderblock-bot"

echo "================================================"
echo "GitHub Upload Script"
echo "================================================"
echo "Username: $USERNAME"
echo "Repository: $REPO_NAME"
echo ""
echo "Make sure you've created the repository on GitHub first!"
echo "https://github.com/new"
echo ""
read -p "Press Enter to continue or Ctrl+C to cancel..."

# Initialize git if not already
if [ ! -d ".git" ]; then
    echo ""
    echo "Initializing git repository..."
    git init
fi

# Add all files
echo ""
echo "Adding files..."
git add .

# Create commit
echo ""
echo "Creating commit..."
git commit -m "Initial commit: Crypto Order Block Trading Bot v1.0.0

- ICT-style order block detection
- Multi-indicator confluence system
- Intelligent parameter optimization
- Machine learning trade predictor
- Telegram alerts integration
- Live trading connector
- Comprehensive backtesting engine
- Advanced risk management

Educational purposes only. Not financial advice."

# Add remote
echo ""
echo "Adding GitHub remote..."
git remote remove origin 2>/dev/null  # Remove if exists
git remote add origin "https://github.com/$USERNAME/$REPO_NAME.git"

# Rename branch to main
echo ""
echo "Setting branch to main..."
git branch -M main

# Push to GitHub
echo ""
echo "Pushing to GitHub..."
git push -u origin main

echo ""
echo "================================================"
echo "✅ Successfully uploaded to GitHub!"
echo "================================================"
echo ""
echo "Repository URL:"
echo "https://github.com/$USERNAME/$REPO_NAME"
echo ""
echo "View your repo:"
echo "https://github.com/$USERNAME/$REPO_NAME"
echo ""
echo "Next steps:"
echo "1. Go to your repository on GitHub"
echo "2. Edit README.md and replace YOUR_USERNAME with $USERNAME"
echo "3. Add topics: trading-bot, cryptocurrency, python"
echo "4. Create first release: v1.0.0"
echo "5. Share your bot!"
echo ""
echo "================================================"
