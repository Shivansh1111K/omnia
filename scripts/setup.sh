#!/bin/bash

echo "🔧 Setting up OMNIA AI Platform..."

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "⚠️  Node.js is not installed. Frontend will require Node.js 18+."
fi

if ! command -v python3 &> /dev/null; then
    echo "⚠️  Python 3 is not installed. Backend will require Python 3.11+."
fi

# Create .env
echo "📋 Setting up environment..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
fi

# Create uploads directory
mkdir -p backend/uploads
mkdir -p backend/venv

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your Gemini API key (get it free at https://aistudio.google.com/app/apikey)"
echo "2. Run: ./scripts/start.sh"
echo ""
