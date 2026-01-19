#!/bin/bash

# Start the Book Organizer Dashboard
echo "Starting Book Organizer Dashboard..."

# Check Python dependencies
echo "Checking Python dependencies..."
python3 -c "import PyPDF2, fuzzywuzzy, slugify, tqdm, wikipedia, rarfile" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing Python dependencies..."
    pip install -r requirements.txt
fi

# Start backend server
echo "Starting backend server on port 3001..."
cd backend && npm start &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Start frontend dev server
echo "Starting frontend dev server on port 5173..."
cd frontend && npm run dev &
FRONTEND_PID=$!

echo "================================================"
echo "Dashboard is running!"
echo "- Frontend: http://localhost:5173"
echo "- Backend API: http://localhost:3001/api/status"
echo "- WebSocket: ws://localhost:3002"
echo "================================================"
echo "Press Ctrl+C to stop all servers"

# Trap Ctrl+C to clean up
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

# Wait forever
wait