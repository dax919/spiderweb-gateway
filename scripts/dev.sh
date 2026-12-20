#!/usr/bin/env bash
# Start fake LLM and gateway together. Ctrl+C stops both.
set -eo pipefail

cd "$(dirname "$0")/.."

if [ ! -d .venv ]; then
  python -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

export PYTHONUNBUFFERED=1
trap 'kill 0' EXIT

uvicorn fake_services.fake_llm:app --port 9000 --reload 2>&1 | sed 's/^/[fake-llm] /' &
uvicorn gateway.main:app --port 8000 --reload 2>&1 | sed 's/^/[gateway]  /' &
uvicorn fake_services.fake_kb:app --port 9100 --reload 2>&1 | sed 's/^/[fake-kb]  /' &

wait