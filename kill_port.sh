#!/bin/bash

# Script to kill processes using one or more ports.
# Default ports: 5000 and 8000.
# Usage: ./kill_port.sh [port ...]

PORTS=(5000 8000)
if [ "$#" -gt 0 ]; then
    PORTS=("$@")
fi

for PORT in "${PORTS[@]}"; do
    PIDS=$(lsof -ti:"$PORT" 2>/dev/null)

    if [ -n "$PIDS" ]; then
        echo "Killing process(es) $PIDS using port $PORT"
        kill -9 $PIDS
        echo "Process(es) killed."
    else
        echo "No process found using port $PORT"
    fi
    echo
 done