#!/bin/bash

echo "🚀 Starting Shader AI App..."

# Check if MongoDB is running
if ! pgrep -x "mongod" > /dev/null; then
    echo "⚠️  MongoDB not running. Starting MongoDB..."
    mkdir -p data/db
    mongod --dbpath data/db --fork --logpath data/mongod.log
    sleep 2
fi

# Start backend
echo "📡 Starting Backend API..."
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

# Start frontend (using Python simple server)
echo "🎨 Starting Frontend..."
cd frontend
python -m http.server 3000 &
FRONTEND_PID=$!
cd ..

echo ""
echo "✅ Shader AI App is running!"
echo "   Frontend: http://localhost:3000"
echo "   API:      http://localhost:8000"
echo "   Docs:     http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
