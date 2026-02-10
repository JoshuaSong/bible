
#!/bin/bash
echo "Starting Bible App..."

# Start Backend
echo "Starting FastAPI Backend on port 8000..."
cd app/backend
# Check if venv needed, assuming global install for now based on previous steps
python3 -m uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

# Start Frontend
echo "Starting Next.js Frontend on port 3000..."
cd ../frontend
npm run dev -- -p 3000 &
FRONTEND_PID=$!

echo "App running. Press Ctrl+C to stop."

trap "kill $BACKEND_PID $FRONTEND_PID" EXIT

wait
