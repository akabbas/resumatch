#!/bin/bash

# Kill any existing processes on port 8000
echo "🔍 Checking for existing processes on port 8000..."
lsof -ti :8000 | xargs kill -9 2>/dev/null || true
sleep 1

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Start the app
echo "🚀 Starting ResuMatch..."
echo "📱 Access the app at: http://localhost:8000"
echo "⌨️  Press CTRL+C to stop the server"
echo ""
python app.py

