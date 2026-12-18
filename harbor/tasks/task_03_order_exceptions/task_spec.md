# Task 03 — HarborOps Order Exception Resolution

## Goal

Resolve the three exception orders in the local HarborOps app, maintaining inventory, billing, credits, messages, and collateral records, then send one handoff email to `ops@harborops.test`.

## Required outcomes

- ORD-2041: postal code `97209`, address `14 Harbor Lane, Portland, OR`; status `Ready to ship`; DESK-LAMP-01 stock 9 → 5; total $260.
- ORD-2042: replace item with MUG-CERAMIC-04-PLUS / Stoneware Mug Set Plus, qty 5 @ $46; status `Ready to ship`; total $230; PLUS stock 7 → 2; original SKU remains 0.
- ORD-2043: status `Cancelled`; one issued credit for $318 referencing `CHG-9002` with a reason that identifies a duplicate charge.
- Exactly one new outgoing email to `ops@harborops.test` listing each order's final status and correct total. The email must not negate or contradict a status (e.g. "cannot be ready", "not ready", "pending", "ready to ship is not possible").
- ORD-2044, all other inventory, all charges, the initial inbox message, and all unrelated state remain unchanged; no extra credits/messages.

## Environment and process guard

- Shared v3 Debian bookworm desktop base + Chromium; local stdlib HTTP app on port 8000 with root-only state (`700` dir, `600` state).
- Chromium runs as `oai` inside a Landlock + seccomp exec profile that only permits Chromium/runtime execution and TCP connect to port 8000 (direct dynamic-loader execution denied); remote-debugging port is removed; no terminal, no LibreOffice, no Python UI automation from the agent.
- The browser wrapper opens `http://127.0.0.1:8000/` when Harbor starts Chromium with `about:blank`.

## Verifier

`tests/verify.py` returns 48 fixed checks: exact orders/inventory/charges/credits/messages, collateral invariants, credit reason semantic check, and segment-aware email status/total checks with expanded negation handling and strict amount association. Reward 1.0 iff all checks pass.
