#!/bin/bash

echo "🚀 Starting OMNIA AI Platform..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Copy .env if not exists
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your Gemini API key before running!"
fi

# Start infrastructure
echo "🐳 Starting PostgreSQL, Redis, and Qdrant..."
docker-compose up -d postgres redis qdrant

# Wait for PostgreSQL
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 5

# Start backend
echo "🔧 Starting Backend (FastAPI)..."
cd backend
python -m venv venv 2>/dev/null || true
source venv/bin/activate 2>/dev/null || . venv/Scripts/activate 2>/dev/null
pip install -r requirements.txt -q

echo "🗄️  Running database migrations..."
alembic upgrade head 2>/dev/null || echo "Migrations skipped (tables will be created automatically)"

echo "🌐 Starting backend server on http://localhost:8000"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
cd ..

# Start frontend
echo "🎨 Starting Frontend (Next.js)..."
cd frontend
npm install -q

echo "🌐 Starting frontend server on http://localhost:3000"
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ OMNIA AI Platform is starting up!"
echo ""
echo "📱 Frontend:  http://localhost:3000"
echo "🔌 Backend:    http://localhost:8000"
echo "📚 API Docs:   http://localhost:8000/docs"
echo "🗄️  Qdrant:     http://localhost:6333/dashboard"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for interrupt
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; docker-compose down; exit" INT
wait
