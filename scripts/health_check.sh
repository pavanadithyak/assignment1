#!/bin/bash
set -e

# Check DB
python3 -c "import sqlite3; sqlite3.connect('orders.db')" && echo "[health] DB OK" || echo "[health] DB FAIL"

# Check Kafka
if nc -z localhost 9092; then
  echo "[health] Kafka OK"
else
  echo "[health] Kafka FAIL"
fi

# Check Flask API
if curl -s http://localhost:5000/health | grep 'ok'; then
  echo "[health] Flask API OK"
else
  echo "[health] Flask API FAIL"
fi

# Check consumer process
if pgrep -f consumer.py > /dev/null; then
  echo "[health] Consumer OK"
else
  echo "[health] Consumer FAIL"
fi
