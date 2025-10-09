#!/bin/bash

echo "🧹 Cleaning up running services..."

# Kill API server
if [ -f "api.pid" ]; then
    API_PID=$(cat api.pid)
    kill $API_PID 2>/dev/null
    rm api.pid
    echo "✅ API server stopped"
fi

# Kill Streamlit server
if [ -f "streamlit.pid" ]; then
    STREAMLIT_PID=$(cat streamlit.pid)
    kill $STREAMLIT_PID 2>/dev/null
    rm streamlit.pid
    echo "✅ Streamlit server stopped"
fi

# Kill any remaining processes
pkill -f "app_simple.py" 2>/dev/null
pkill -f "streamlit" 2>/dev/null

echo "🧹 Cleanup complete!"