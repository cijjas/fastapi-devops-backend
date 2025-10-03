#!/bin/bash

# if exist, stop the server
if [ -f "server.pid" ]; then
    ./stop.sh
fi

# if dotenv file exist, load it exporting the values
if [ -f ".env" ]; then
    set -a; source .env; set +a
fi

PORT=${PORT:-8000}
HOST=${HOST:-0.0.0.0}
PID_FILE="server.pid"

# Clean up any existing PID file
if [ -f "$PID_FILE" ]; then
    rm "$PID_FILE"
fi

export PYTHONPATH=${PYTHONPATH}:src
uv run uvicorn src.main:app --reload --host ${HOST} --port ${PORT} --reload-dir src --log-level debug &
echo $! > "$PID_FILE"