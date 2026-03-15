#!/bin/bash
# Quick start script for DDoS Demo Server

echo "=========================================="
echo "DDoS Demo Server - Starting..."
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Set default environment variables if not set
export HOST=${HOST:-0.0.0.0}
export PORT=${PORT:-8000}
export DB_QUERY_DELAY_MS=${DB_QUERY_DELAY_MS:-150}
export STATS_REFRESH_MS=${STATS_REFRESH_MS:-500}
export TERMINAL_REFRESH_SEC=${TERMINAL_REFRESH_SEC:-1}

echo ""
echo "Configuration:"
echo "  Host: $HOST"
echo "  Port: $PORT"
echo "  DB Query Delay: ${DB_QUERY_DELAY_MS}ms"
echo ""
echo "Access the server at:"
echo "  Website:     http://localhost:$PORT/"
echo "  Dashboard:   http://localhost:$PORT/stats"
echo "  Live Map:    http://localhost:$PORT/map"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

# Start the server
python server.py
