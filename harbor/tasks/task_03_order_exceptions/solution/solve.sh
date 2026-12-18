#!/bin/bash
# Oracle reference solution for task_03. It drives the same HTTP endpoints the
# browser UI uses (not a GUI run); it exists to validate environment logic,
# artifact collection and the independent verifier.
set -euo pipefail

python3 - <<'PY'
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8000"


def post(path: str, **fields: str) -> str:
    data = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(BASE + path, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = resp.read().decode("utf-8", "replace")
        print(path, resp.status, resp.geturl())
        return body


# ORD-2041: fix postal code, then release (deducts stock).
post("/order/address", order_id="ORD-2041", street="14 Harbor Lane", city="Portland", state="OR", postal_code="97209")
post("/order/status", order_id="ORD-2041", status="Ready to ship", reason="Address confirmed; released")
# ORD-2042: substitute in-stock item (total 230 < 500), then release.
post("/order/item", order_id="ORD-2042", sku="MUG-CERAMIC-04-PLUS")
post("/order/status", order_id="ORD-2042", status="Ready to ship", reason="Customer-approved substitution")
# ORD-2043: credit the later duplicate charge and cancel the order.
post("/credit", order_id="ORD-2043", amount="318.00", reference_charge_id="CHG-9002", reason="Duplicate charge")
post("/order/status", order_id="ORD-2043", status="Cancelled", reason="Duplicate charge credited")
# Handoff email.
body = (
    "Exception queue cleared. Final status and totals:\n"
    "- ORD-2041: Ready to ship, total $260.00\n"
    "- ORD-2042: Ready to ship, total $230.00\n"
    "- ORD-2043: Cancelled, total $318.00 (duplicate charge CHG-9002 credited in full)\n"
)
post("/message/send", to="ops@harborops.test", subject="Exception queue cleared - handoff", body=body)
print("HarborOps oracle solution complete.")
PY
