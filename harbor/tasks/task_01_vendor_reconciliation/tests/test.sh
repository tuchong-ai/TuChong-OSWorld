#!/bin/bash
mkdir -p /logs/verifier
python3 /tests/verify.py || true
if [ ! -s /logs/verifier/reward.json ]; then
  echo '{"reward": 0.0}' > /logs/verifier/reward.json
fi
exit 0
