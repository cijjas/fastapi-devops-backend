#!/bin/bash

PID_FILE="server.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "No PID file found. Server might not be running."
    exit 0
fi

PID=$(cat "$PID_FILE")

if [ -z "$PID" ]; then
    echo "PID file is empty. Server might not be running."
    rm "$PID_FILE"
    exit 0
fi

echo "Stopping server process (PID: ${PID})..."
kill -TERM ${PID}

# Wait for the process to terminate
for i in {1..5}; do
    if ! kill -0 ${PID} 2>/dev/null; then
        echo "Server stopped successfully"
        rm "$PID_FILE"
        exit 0
    fi
    sleep 1
done

# If process is still running, force kill it
if kill -0 ${PID} 2>/dev/null; then
    echo "Server did not stop gracefully, forcing termination..."
    kill -9 ${PID}
    echo "Server stopped"
fi

rm "$PID_FILE" 