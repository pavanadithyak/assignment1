#!/bin/bash
set -e

# Create virtual environment
echo "[setup] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "[setup] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo "[setup] Initializing database..."
if [ -f sql/001_init.sql ]; then
  sqlite3 orders.db < sql/001_init.sql
  if [ -f sql/002_seed.sql ]; then
    sqlite3 orders.db < sql/002_seed.sql
  fi
fi

echo "[setup] Done."
