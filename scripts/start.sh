#!/bin/bash
set -e
cd "$(dirname "$0")/.."
python3 -m pip install -r requirements.txt
mkdir -p logs data/uploads
python3 -m risk_analysis.http_api