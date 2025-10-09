#!/bin/bash

echo "🚀 Starting Semantic Document Summarizer"
echo "========================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Create models directory
mkdir -p models

# Copy environment file
if [ ! -f ".env" ]; then
    echo "⚙️ Creating environment file..."
    cp .env.example .env
    echo "✏️ Please edit .env file with your configuration"
fi

# Start services with Docker Compose
echo "🐳 Starting database services..."
docker-compose up -d mongodb redis

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Start the API
echo "🚀 Starting API server..."
python -m app.main