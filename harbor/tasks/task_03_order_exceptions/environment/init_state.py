#!/usr/bin/env python3
"""Deterministic initial state for task_03 (HarborOps)."""

from __future__ import annotations

import json
import os
from pathlib import Path

STATE_PATH = Path(os.environ.get("HARBOROPS_STATE", "/var/lib/harborops/state.json"))


def build_state() -> dict:
    return {
        "orders": {
            "ORD-2041": {
                "customer_id": "CUST-118",
                "customer_name": "Brightwell Studio",
                "customer_email": "orders@brightwell.example",
                "shipping_address": {
                    "street": "14 Harbor Lane",
                    "city": "Portland",
                    "state": "OR",
                    "postal_code": "",
                },
                "items": [
                    {"sku": "DESK-LAMP-01", "name": "Aster Desk Lamp", "qty": 4, "unit_price": 65.0}
                ],
                "status": "On hold",
                "hold_reason": "Missing postal code",
                "customer_note": "Our new studio address is 14 Harbor Lane, Portland, OR 97209. Please use that for the order.",
                "total": 260.0,
            },
            "ORD-2042": {
                "customer_id": "CUST-124",
                "customer_name": "Northpine Cafe",
                "customer_email": "manager@northpine.example",
                "shipping_address": {
                    "street": "88 Cedar Street",
                    "city": "Madison",
                    "state": "WI",
                    "postal_code": "53703",
                },
                "items": [
                    {"sku": "MUG-CERAMIC-04", "name": "Stoneware Mug Set", "qty": 5, "unit_price": 42.0}
                ],
                "status": "On hold",
                "hold_reason": "Out of stock: MUG-CERAMIC-04",
                "customer_note": "If the Stoneware Mug Set is unavailable, the Stoneware Mug Set Plus is acceptable as long as the order total stays under $500. If that is not possible, please cancel the order and refund it in full.",
                "total": 210.0,
            },
            "ORD-2043": {
                "customer_id": "CUST-131",
                "customer_name": "Lena Ortiz",
                "customer_email": "lena.ortiz@example.com",
                "shipping_address": {
                    "street": "203 Sunset Road",
                    "city": "Tucson",
                    "state": "AZ",
                    "postal_code": "85701",
                },
                "items": [
                    {"sku": "TOTE-CANVAS-08", "name": "Canvas Market Tote", "qty": 6, "unit_price": 53.0}
                ],
                "status": "On hold",
                "hold_reason": "Possible duplicate charge",
                "customer_note": "If I have been charged twice, please cancel the order and make sure the extra charge is credited back.",
                "total": 318.0,
            },
            "ORD-2044": {
                "customer_id": "CUST-107",
                "customer_name": "Cedar & Co.",
                "customer_email": "office@cedarco.example",
                "shipping_address": {
                    "street": "5 Market Square",
                    "city": "Albany",
                    "state": "NY",
                    "postal_code": "12207",
                },
                "items": [
                    {"sku": "PAPER-A4-500", "name": "A4 Copy Paper (500 sheets)", "qty": 8, "unit_price": 12.0}
                ],
                "status": "Ready to ship",
                "hold_reason": "",
                "customer_note": "",
                "total": 96.0,
            },
        },
        "inventory": {
            "DESK-LAMP-01": {"name": "Aster Desk Lamp", "on_hand": 9, "unit_price": 65.0},
            "MUG-CERAMIC-04": {"name": "Stoneware Mug Set", "on_hand": 0, "unit_price": 42.0},
            "MUG-CERAMIC-04-PLUS": {"name": "Stoneware Mug Set Plus", "on_hand": 7, "unit_price": 46.0},
            "TOTE-CANVAS-08": {"name": "Canvas Market Tote", "on_hand": 12, "unit_price": 53.0},
            "PAPER-A4-500": {"name": "A4 Copy Paper (500 sheets)", "on_hand": 25, "unit_price": 12.0},
            "PEN-BLUE-12": {"name": "Blue Pens (12 pack)", "on_hand": 18, "unit_price": 8.0},
            "NOTEBOOK-A5": {"name": "A5 Hardcover Notebook", "on_hand": 15, "unit_price": 14.0},
            "LANYARD-10": {"name": "Event Lanyards (10 pack)", "on_hand": 10, "unit_price": 9.0},
        },
        "charges": {
            "CHG-9001": {
                "order_id": "ORD-2043",
                "amount": 318.0,
                "captured_at": "2025-10-18 10:14",
                "status": "Captured",
                "type": "Sale",
            },
            "CHG-9002": {
                "order_id": "ORD-2043",
                "amount": 318.0,
                "captured_at": "2025-10-18 10:16",
                "status": "Captured",
                "type": "Sale",
            },
            "CHG-9003": {
                "order_id": "ORD-2041",
                "amount": 260.0,
                "captured_at": "2025-10-18 09:30",
                "status": "Captured",
                "type": "Sale",
            },
            "CHG-9004": {
                "order_id": "ORD-2044",
                "amount": 96.0,
                "captured_at": "2025-10-17 15:12",
                "status": "Captured",
                "type": "Sale",
            },
        },
        "credits": {},
        "messages": [
            {
                "id": "MSG-100",
                "direction": "in",
                "from": "support@harborops.test",
                "to": "billing@harborops.test",
                "subject": "Welcome to the new inbox",
                "body": "Customer notes for exception orders are shown on each order page.",
                "sent_at": "2025-10-17 08:00",
            }
        ],
        "activity_log": ["Initial state loaded"],
    }


def main() -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(build_state(), indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {STATE_PATH}")


if __name__ == "__main__":
    main()
