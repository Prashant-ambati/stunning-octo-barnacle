#!/bin/bash

echo "🚀 Semantic Document Summarizer - Deployment Script"
echo "=================================================="

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command_exists python; then
    echo "❌ Python is not installed"
    exit 1
fi

if ! command_exists git; then
    echo "❌ Git is not installed"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Setup virtual environment
echo "📦 Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements_api.txt
pip install -r requirements_streamlit.txt

# Test the model
echo "🧪 Testing the model..."
python test_simple.py

if [ $? -ne 0 ]; then
    echo "❌ Model test failed"
    exit 1
fi

# Start API server in background
echo "🚀 Starting API server..."
python app_simple.py &
API_PID=$!

# Wait for API to start
sleep 15

# Test API
echo "🧪 Testing API..."
python test_api.py

if [ $? -ne 0 ]; then
    echo "❌ API test failed"
    kill $API_PID
    exit 1
fi

# Start Streamlit app
echo "🎨 Starting Streamlit frontend..."
streamlit run streamlit_app.py --server.port 8501 &
STREAMLIT_PID=$!

echo "✅ Deployment successful!"
echo ""
echo "🌐 Access your application:"
echo "   API: http://localhost:8002"
echo "   API Docs: http://localhost:8002/docs"
echo "   Frontend: http://localhost:8501"
echo ""
echo "📊 Health Check:"
echo "   curl http://localhost:8002/health"
echo ""
echo "🛑 To stop services:"
echo "   kill $API_PID $STREAMLIT_PID"
echo ""
echo "🚀 Ready for GitHub deployment!"
echo "   1. Push to GitHub"
echo "   2. Deploy API to Render/Railway/Heroku"
echo "   3. Deploy Frontend to Streamlit Cloud"

# Save PIDs for cleanup
echo $API_PID > api.pid
echo $STREAMLIT_PID > streamlit.pid