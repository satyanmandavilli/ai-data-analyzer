#!/bin/bash

# AI Data Analyzer - GitHub Setup Script
echo "🤖 Setting up AI Data Analyzer for GitHub..."

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first."
    exit 1
fi

# Initialize git repository
echo "📦 Initializing Git repository..."
git init

# Add all files
echo "📁 Adding files to Git..."
git add .

# Create initial commit
echo "💾 Creating initial commit..."
git commit -m "Initial commit: AI Data Analyzer

- FastAPI backend with data analysis capabilities
- React frontend with Material-UI
- PostgreSQL database integration
- Docker containerization
- AWS Bedrock AI integration ready"

echo "✅ Git repository initialized successfully!"
echo ""
echo "🔗 Next steps:"
echo "1. Create a new repository on GitHub"
echo "2. Run: git remote add origin https://github.com/YOUR_USERNAME/ai-data-analyzer.git"
echo "3. Run: git branch -M main"
echo "4. Run: git push -u origin main"
echo ""
echo "🚀 Your AI Data Analyzer is ready for GitHub!"
