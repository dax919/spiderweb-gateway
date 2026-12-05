#!/usr/bin/env bash
# Run the attack demo against a running gateway.
set -eo pipefail

cd "$(dirname "$0")/.."
source .venv/bin/activate

EMPLOYEE_ID="demo-$RANDOM"
export EMPLOYEE_TOKEN=$(python scripts/make_token.py "$EMPLOYEE_ID" backoffice)

echo "Mitarbeiter: $EMPLOYEE_ID"
python scripts/try_fake_llm.py
echo "--- letzte Events ---"
tail -n 3 logs/events.jsonl