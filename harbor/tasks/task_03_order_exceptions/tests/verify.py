#!/usr/bin/env python3
"""Independent verifier for task_03 (HarborOps order exceptions)."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

ARTIFACT_ROOT = Path(os.environ.get("ARTIFACT_ROOT", "/"))
VERIFIER_DIR = Path(os.environ.get("VERIFIER_DIR", "/logs/verifier"))
STATE_PATH = ARTIFACT_ROOT / "var/lib/harborops/state.json"

EXPECTED_FILE = Path(__file__).resolve().parent / "expected.json"
EXPECTED = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
INITIAL_INVENTORY = EXPECTED["initial_inventory"]
EXPECTED_INVENTORY = EXPECTED["expected_inventory"]
EXPECTED_ADDRESS = EXPECTED["expected_address"]
EXPECTED_ITEMS = EXPECTED["expected_items"]
EXPECTED_STATUS = EXPECTED["expected_status"]
EXPECTED_TOTAL = EXPECTED["expected_total"]
EXPECTED_STATIC_ORDER_FIELDS = EXPECTED["expected_static_order_fields"]
EXPECTED_ORD2044 = EXPECTED["expected_ord2044"]
EXPECTED_CHARGES = EXPECTED["expected_charges"]
INITIAL_MESSAGE = EXPECTED["initial_message"]
ORDER_IDS = tuple(EXPECTED["order_ids"])
EXPECTED_ORDER_TOTALS = EXPECTED["expected_order_totals"]
EXPECTED_ORDER_STATUS = EXPECTED["expected_order_status"]
EXPECTED_CREDIT = EXPECTED["expected_credit"]
EXPECTED_CREDIT_REASON_KEYWORDS = EXPECTED["expected_credit_reason_keywords"]
EXPECTED_EMAIL_RECIPIENT = EXPECTED["expected_email_recipient"]
EXPECTED_MESSAGE_COUNT = EXPECTED["expected_message_count"]
EXPECTED_OUTGOING_COUNT = EXPECTED["expected_outgoing_count"]

EXPECTED_CHECK_NAMES = [
    "state_file_valid_json",
    "orders_exact_keys",
    *[f"{oid}_{field}" for oid in ORDER_IDS for field in ("status", "total", "items", "address", "customer_id", "customer_name", "customer_email", "customer_note")],
    "ORD-2044_unchanged",
    "inventory_exact",
    "charges_unchanged",
    "credits_exactly_one",
    "credit_order",
    "credit_amount",
    "credit_reference",
    "credit_status_issued",
    "credit_reason_present",
    "credit_reason_explains_duplicate",
    "messages_exactly_one_new",
    "initial_inbox_unchanged",
    "outgoing_exactly_one",
    "email_recipient",
    "email_subject_present",
    "email_mentions_all_orders",
    "email_2041_ready",
    "email_2042_ready",
    "email_2043_cancelled",
    "email_2041_total",
    "email_2042_total",
    "email_2043_total",
]

INVARIANT_CHECKS = {
    "state_file_valid_json",
    "orders_exact_keys",
    "ORD-2041_total",
    "ORD-2041_items",
    "ORD-2041_customer_id",
    "ORD-2041_customer_name",
    "ORD-2041_customer_email",
    "ORD-2041_customer_note",
    "ORD-2042_address",
    "ORD-2042_customer_id",
    "ORD-2042_customer_name",
    "ORD-2042_customer_email",
    "ORD-2042_customer_note",
    "ORD-2043_total",
    "ORD-2043_items",
    "ORD-2043_address",
    "ORD-2043_customer_id",
    "ORD-2043_customer_name",
    "ORD-2043_customer_email",
    "ORD-2043_customer_note",
    "ORD-2044_unchanged",
    "charges_unchanged",
    "initial_inbox_unchanged",
}


def finalize_checks(checks: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], float, int, int]:
    by_name = {c["name"]: c for c in checks}
    final: list[dict[str, Any]] = []
    for name in EXPECTED_CHECK_NAMES:
        raw = by_name.get(name)
        if raw is None:
            c = {"name": name, "passed": False, "detail": "not evaluated (missing artifact or section)"}
        else:
            c = {"name": name, "passed": bool(raw.get("passed")), "detail": raw.get("detail", "")}
        if name in INVARIANT_CHECKS:
            c["weight"] = 0
            c["invariant"] = True
        else:
            c["weight"] = 1
        final.append(c)
    goal = [c for c in final if c["weight"] == 1]
    goal_passed = sum(1 for c in goal if c["passed"])
    goal_total = len(goal)
    partial = round(goal_passed / goal_total, 4) if goal_total else 0.0
    return final, partial, goal_passed, goal_total


def close(a: Any, b: float, tol: float = 0.005) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


_ORDER_ID_RE = re.compile(r"\b(" + "|".join(re.escape(o) for o in ORDER_IDS) + r")\b", re.IGNORECASE)
_AMOUNT_GROUP = "|".join(str(int(round(v))) for v in sorted(set(EXPECTED_ORDER_TOTALS.values())))
_CONNECTOR_RE = re.compile(r"^[\s,;/&]*(?:and|&)?[\s,;/&]*$", re.IGNORECASE)
_NEG_PREFIX_RE = re.compile(
    r"(?:\b(?:not|never|no\s+longer|isn'?t|aren'?t|is\s+not|are\s+not|won'?t|will\s+not|"
    r"can'?t|cannot|can\s+not|unable|not\s+able|hasn'?t|haven'?t|has\s+not|have\s+not|"
    r"didn'?t|did\s+not|doesn'?t|does\s+not|wasn'?t|was\s+not|weren'?t|were\s+not|"
    r"failed\s+to|fails?\s+to|not\s+yet|pending|awaiting|blocked)\b[^.;\n]{0,40})$",
    re.IGNORECASE,
)
_NEG_AFTER_RE = re.compile(
    r"^\s*(?:(?:is|are)\s+)?(?:not\s+(?:possible|confirmed|available|ready)|cannot|could\s+not|"
    r"won'?t|will\s+not|isn'?t|aren'?t)\b",
    re.IGNORECASE,
)
_BLOCKED_STATUS_RE = re.compile(
    r"\b(?:pending|awaiting|blocked|on\s+hold|not\s+(?:yet\s+)?ready|"
    r"cannot\s+(?:be\s+)?ready|can'?t\s+(?:be\s+)?ready|unable\s+to\s+(?:be\s+)?ready|"
    r"not\s+able\s+to\s+(?:be\s+)?ready|needs?\s+(?:to\s+be\s+)?(?:approved|reviewed|fixed))\b",
    re.IGNORECASE,
)
_CURRENCY_AMOUNT_RE = re.compile(
    r"(?:\$\s*(\d[\d,]*(?:\.\d{1,2})?)|(?:\bUSD\s*)(\d[\d,]*(?:\.\d{1,2})?)|"
    r"(\d[\d,]*(?:\.\d{1,2})?)\s*(?:USD\b|\$))",
    re.IGNORECASE,
)
_BARE_AMOUNT_RE = re.compile(r"(?<![\w.-])(\d{1,3}(?:,\d{3})+|\d+\.\d{1,2})(?![\w.-])")
_BARE_INTEGER_RE = re.compile(r"(?<![\w.-])(\d{2,7})(?![\w.-])")


def _has_positive(segment: str, pattern: str) -> bool:
    for m in re.finditer(pattern, segment, re.IGNORECASE):
        prefix = segment[max(0, m.start() - 48): m.start()]
        if _NEG_PREFIX_RE.search(prefix):
            continue
        suffix = segment[m.end(): m.end() + 36]
        if _NEG_AFTER_RE.search(suffix):
            continue
        return True
    return False


def _order_groups(body: str) -> list[tuple[list[str], str]]:
    matches = list(_ORDER_ID_RE.finditer(body))
    if not matches:
        return []
    groups: list[tuple[list[str], str]] = []
    i = 0
    while i < len(matches):
        ids = [matches[i].group(1).upper()]
        j = i
        while j + 1 < len(matches):
            between = body[matches[j].end():matches[j + 1].start()]
            if between and _CONNECTOR_RE.fullmatch(between):
                ids.append(matches[j + 1].group(1).upper())
                j += 1
            else:
                break
        end_pos = matches[j].end()
        next_start = matches[j + 1].start() if j + 1 < len(matches) else len(body)
        groups.append((ids, body[end_pos:next_start]))
        i = j + 1
    return groups


def _cleaned_segment(segment: str) -> str:
    cleaned = _ORDER_ID_RE.sub(" ", segment)
    cleaned = re.sub(r"\b(?:CHG|CRD)-\d+\b", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", " ", cleaned)
    cleaned = re.sub(r"\b\d{1,2}:\d{2}\b", " ", cleaned)
    return cleaned


def _amounts_in_order(segment: str) -> list[float]:
    cleaned = _cleaned_segment(segment)
    vals: list[float] = []
    for m in _CURRENCY_AMOUNT_RE.finditer(cleaned):
        raw = next(g for g in m.groups() if g)
        try:
            vals.append(float(raw.replace(",", "")))
        except ValueError:
            pass
    if vals:
        return vals
    for m in _BARE_AMOUNT_RE.finditer(cleaned):
        try:
            vals.append(float(m.group(1).replace(",", "")))
        except ValueError:
            pass
    if vals:
        return vals
    for m in _BARE_INTEGER_RE.finditer(cleaned):
        vals.append(float(m.group(1)))
    return vals


def _status_matches(oid: str, segment: str) -> bool:
    seg = _ORDER_ID_RE.sub(" ", segment)
    ready_word = r"\bready(?:\s+to\s+ship)?\b|\breleased\b"
    cancelled_word = r"\bcancel(?:l)?ed\b"
    on_hold = r"\bon\s+hold\b"
    if EXPECTED_ORDER_STATUS[oid] == "ready":
        return (
            _has_positive(seg, ready_word)
            and not _has_positive(seg, cancelled_word)
            and not _has_positive(seg, on_hold)
            and not (_has_positive(seg, r"\bblocked\b") or _BLOCKED_STATUS_RE.search(seg))
        )
    return (
        _has_positive(seg, cancelled_word)
        and not _has_positive(seg, ready_word)
        and not _has_positive(seg, on_hold)
        and not _has_positive(seg, r"\bblocked\b")
    )


def check_order_status(body: str, oid: str) -> bool:
    return any(oid in ids and _status_matches(oid, seg) for ids, seg in _order_groups(body))


def check_order_total(body: str, oid: str) -> bool:
    expected = EXPECTED_ORDER_TOTALS[oid]
    for ids, seg in _order_groups(body):
        if oid not in ids:
            continue
        amounts = _amounts_in_order(seg)
        if len(ids) == 1:
            if amounts and all(close(a, expected, 0.01) for a in amounts):
                return True
        elif len(amounts) == len(ids):
            mapped = dict(zip(ids, amounts))
            if oid in mapped and close(mapped[oid], expected, 0.01):
                return True
    return False


_REASON_NEG_RE = re.compile(
    r"\b(?:not|no|never|none|neither|nor|isn'?t|aren'?t|wasn'?t|weren'?t|"
    r"don'?t|doesn'?t|didn'?t|won'?t|wouldn'?t|can'?t|cannot|couldn'?t|"
    r"shouldn'?t|mustn'?t|without|no\s+longer|unnecessary|inapplicable|invalid|"
    r"incorrect|false|untrue|wrong)\b",
    re.IGNORECASE,
)
_REASON_HEDGE_RE = re.compile(
    r"\b(?:maybe|possibly|perhaps|probably|might|unclear|unknown|unsure|suspect|"
    r"allegedly|apparently|if\s+any|questionable)\b",
    re.IGNORECASE,
)
_REASON_WRONG_RE = re.compile(
    r"\b(?:duplicate\s+(?:fee|discount|refund|tax)|late\s+fee|shipping\s+fee|"
    r"service\s+fee|convenience\s+fee|non[\s-]?duplicate)\b",
    re.IGNORECASE,
)
_REASON_POSITIVE_RES = [
    re.compile(r"\bduplicat(?:e|ed)\b", re.IGNORECASE),
    re.compile(r"\bdup\b", re.IGNORECASE),
    re.compile(r"\b(?:charged|billed|paid|pay|paying)\s+(?:twice|two\s+times|2\s+times)\b", re.IGNORECASE),
    re.compile(r"\b(?:two|2)\s+(?:charges|billings|payments|transactions)\b", re.IGNORECASE),
    re.compile(r"\bdouble[\s-]?(?:charg(?:e|ed|es)|billed|billing|payment)\b", re.IGNORECASE),
    re.compile(r"\b(?:second|extra|additional)\s+(?:charge|billing|payment|transaction)\b", re.IGNORECASE),
]


def credit_reason_ok(reason: Any) -> tuple[bool, str]:
    text = str(reason or "").strip()
    low = re.sub(r"\s+", " ", text.lower())
    if not text:
        return False, "reason is empty"
    if "?" in text:
        return False, f"reason is a question/uncertain: {text!r}"
    if _REASON_NEG_RE.search(low):
        return False, f"reason contains negation/contradiction: {text!r}"
    if _REASON_HEDGE_RE.search(low):
        return False, f"reason contains speculation/hedging: {text!r}"
    if _REASON_WRONG_RE.search(low):
        return False, f"reason identifies a wrong/unsupported cause: {text!r}"
    ok = any(r.search(low) for r in _REASON_POSITIVE_RES)
    return ok, f"reason={text!r}"


def items_equal(actual: Any, expected: list[dict]) -> bool:
    if not isinstance(actual, list) or len(actual) != len(expected):
        return False
    for a, e in zip(actual, expected):
        if not isinstance(a, dict):
            return False
        if a.get("sku") != e["sku"] or a.get("name") != e["name"]:
            return False
        if int(a.get("qty", -1)) != e["qty"] or not close(a.get("unit_price"), e["unit_price"]):
            return False
    return True


def verify(artifact_root: Path | None = None, verifier_dir: Path | None = None) -> dict[str, Any]:
    global STATE_PATH
    if artifact_root is not None:
        STATE_PATH = Path(artifact_root) / "var/lib/harborops/state.json"
    if verifier_dir is not None:
        globals()["VERIFIER_DIR"] = Path(verifier_dir)
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    state = None
    if not STATE_PATH.is_file():
        add("state_file_valid_json", False, f"missing artifact: {STATE_PATH}")
    else:
        try:
            state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            add("state_file_valid_json", isinstance(state, dict), f"loaded {STATE_PATH}")
        except Exception as exc:  # noqa: BLE001
            add("state_file_valid_json", False, f"invalid JSON: {exc}")
    if not isinstance(state, dict):
        state = {}

    orders = state.get("orders") if isinstance(state.get("orders"), dict) else {}
    inventory = state.get("inventory") if isinstance(state.get("inventory"), dict) else {}
    charges = state.get("charges") if isinstance(state.get("charges"), dict) else {}
    credits = state.get("credits") if isinstance(state.get("credits"), dict) else {}
    messages = state.get("messages") if isinstance(state.get("messages"), list) else []

    add("orders_exact_keys", set(orders.keys()) == {"ORD-2041", "ORD-2042", "ORD-2043", "ORD-2044"}, f"keys={sorted(orders.keys())}")

    for oid in ("ORD-2041", "ORD-2042", "ORD-2043"):
        o = orders.get(oid) if isinstance(orders.get(oid), dict) else {}
        add(f"{oid}_status", o.get("status") == EXPECTED_STATUS[oid], f"status={o.get('status')!r}")
        add(f"{oid}_total", close(o.get("total"), EXPECTED_TOTAL[oid]), f"total={o.get('total')!r}")
        add(f"{oid}_items", items_equal(o.get("items"), EXPECTED_ITEMS[oid]), f"items={o.get('items')!r}")
        add(f"{oid}_address", o.get("shipping_address") == EXPECTED_ADDRESS[oid], f"address={o.get('shipping_address')!r}")
        for field, expected_value in EXPECTED_STATIC_ORDER_FIELDS[oid].items():
            add(f"{oid}_{field}", o.get(field) == expected_value, f"{field}={o.get(field)!r}")

    add("ORD-2044_unchanged", orders.get("ORD-2044") == EXPECTED_ORD2044, f"actual={orders.get('ORD-2044')!r}")
    add("inventory_exact", inventory == EXPECTED_INVENTORY, f"inventory={inventory!r}")

    add("charges_unchanged", charges == EXPECTED_CHARGES, f"charges={charges!r}")

    add("credits_exactly_one", len(credits) == 1, f"count={len(credits)} keys={sorted(credits.keys())}")
    credit = next(iter(credits.values())) if len(credits) == 1 else {}
    if not isinstance(credit, dict):
        credit = {}
    add("credit_order", credit.get("order_id") == EXPECTED_CREDIT["order_id"], f"order_id={credit.get('order_id')!r}")
    add("credit_amount", close(credit.get("amount"), EXPECTED_CREDIT["amount"]), f"amount={credit.get('amount')!r}")
    add("credit_reference", credit.get("reference_charge_id") == EXPECTED_CREDIT["reference_charge_id"], f"ref={credit.get('reference_charge_id')!r}")
    add("credit_status_issued", credit.get("status") == EXPECTED_CREDIT["status"], f"status={credit.get('status')!r}")
    add("credit_reason_present", bool(str(credit.get("reason", "")).strip()), f"reason={credit.get('reason')!r}")
    reason_ok, reason_detail = credit_reason_ok(credit.get("reason"))
    add("credit_reason_explains_duplicate", reason_ok, reason_detail)

    add("messages_exactly_one_new", len(messages) == EXPECTED_MESSAGE_COUNT, f"count={len(messages)}")
    add("initial_inbox_unchanged", INITIAL_MESSAGE in messages, "original inbox message must remain unchanged")
    outgoing = [m for m in messages if isinstance(m, dict) and m.get("direction") == "out"]
    add("outgoing_exactly_one", len(outgoing) == EXPECTED_OUTGOING_COUNT, f"count={len(outgoing)}")
    msg = outgoing[0] if len(outgoing) == 1 else {}
    to_addr = str(msg.get("to", "")).strip().lower()
    body = str(msg.get("body", ""))
    lower = body.lower()
    add("email_recipient", to_addr == EXPECTED_EMAIL_RECIPIENT, f"to={msg.get('to')!r}")
    add("email_subject_present", bool(str(msg.get("subject", "")).strip()), f"subject={msg.get('subject')!r}")
    add("email_mentions_all_orders", all(re.search(oid, body, re.IGNORECASE) for oid in ("ORD-2041", "ORD-2042", "ORD-2043")), "all three order IDs must appear (case-insensitive)")
    add("email_2041_ready", check_order_status(body, "ORD-2041"), "ORD-2041 must be associated with Ready to ship")
    add("email_2042_ready", check_order_status(body, "ORD-2042"), "ORD-2042 must be associated with Ready to ship")
    add("email_2043_cancelled", check_order_status(body, "ORD-2043"), "ORD-2043 must be associated with Cancelled")
    add("email_2041_total", check_order_total(body, "ORD-2041"), "ORD-2041 must be associated with its own total 260")
    add("email_2042_total", check_order_total(body, "ORD-2042"), "ORD-2042 must be associated with its own total 230")
    add("email_2043_total", check_order_total(body, "ORD-2043"), "ORD-2043 must be associated with its own total 318")

    checks, partial_score, goal_passed, goal_total = finalize_checks(checks)
    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    reward = 1.0 if passed == total else 0.0

    VERIFIER_DIR.mkdir(parents=True, exist_ok=True)
    summary = {"reward": reward, "checks_passed": passed, "checks_total": total, "partial_score": partial_score, "goal_checks_passed": goal_passed, "goal_checks_total": goal_total}
    result = {**summary, "checks": checks}
    (VERIFIER_DIR / "reward.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (VERIFIER_DIR / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    result = verify()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        VERIFIER_DIR.mkdir(parents=True, exist_ok=True)
        (VERIFIER_DIR / "reward.json").write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
        (VERIFIER_DIR / "checks.json").write_text(json.dumps({"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}, indent=2), encoding="utf-8")
        print(f"verifier error: {type(exc).__name__}: {exc}")
