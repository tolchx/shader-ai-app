#!/bin/bash

echo "🚀 Shader AI App - Installation Script"
echo "========================================"

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "📦 Python version: $python_version"

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv not found. Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
fi

echo "✅ uv is installed"

# Create virtual environment
echo "🐍 Creating virtual environment..."
uv venv .venv

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
uv pip install -r backend/requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p uploads
mkdir -p data/db

# Check if MongoDB is installed
if ! command -v mongod &> /dev/null; then
    echo "⚠️  MongoDB not found. Please install MongoDB:"
    echo "   Ubuntu/Debian: sudo apt-get install mongodb"
    echo "   macOS: brew install mongodb-community"
    echo "   Windows: https://www.mongodb.com/try/download/community"
else
    echo "✅ MongoDB is installed"
fi

echo ""
echo "✅ Installation complete!"
echo ""
echo "To start the application:"
echo "  ./start.sh"
echo ""
echo "Or manually:"
echo "  Terminal 1: mongod --dbpath data/db"
echo "  Terminal 2: cd backend && uvicorn main:app --reload"
echo "  Terminal 3: cd frontend && python -m http.server 3000"
echo ""
echo "Open http://localhost:3000 in your browser"
