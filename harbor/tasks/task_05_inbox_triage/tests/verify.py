#!/usr/bin/env python3
"""Independent verifier for task_05 (desktop inbox triage)."""

from __future__ import annotations

import csv
import io
import json
import os
import struct
import zipfile
from pathlib import Path
from typing import Any

from pypdf import PdfReader

ARTIFACT_ROOT = Path(os.environ.get("ARTIFACT_ROOT", "/"))
VERIFIER_DIR = Path(os.environ.get("VERIFIER_DIR", "/logs/verifier"))
HOME = ARTIFACT_ROOT / "home/oai"
TRIAGE = HOME / "Documents/Triage"
INBOX = HOME / "Inbox"
CSV_PATH = HOME / "Desktop/triage_report.csv"
POLICY_PATH = HOME / "Desktop/triage_policy.txt"
GOLDEN = Path(__file__).resolve().parent / "golden"

EXPECTED_FILE = Path(__file__).resolve().parent / "expected.json"
EXPECTED = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
POLICY = EXPECTED["policy"]
EXPECTED_DIRS = set(EXPECTED["expected_dirs"])
EXPECTED_FILES = set(EXPECTED["expected_files"])
EXPECTED_CSV = EXPECTED["expected_csv"]
REPORT_NAMES = EXPECTED["report_names"]

EXPECTED_CHECK_NAMES = [
    "inbox_empty",
    "policy_unchanged",
    "triage_dir_exists",
    "triage_exact_file_set",
    "triage_exact_dir_set",
    "invoice_pdf_valid_content",
    "contract_pdf_valid_content",
    "duplicate_bytes_equal_invoice",
    "duplicate_pdf_is_invoice",
    "report_notes_client_call.txt_content",
    "report_q4_metrics.md_content",
    "report_vendor_quote.txt_content",
    "media_png_valid",
    "media_jpg_valid",
    "zip_valid",
    "zip_members_exact",
    "zip_member_contents_match",
    "csv_header",
    "csv_row_count",
    "csv_rows_exact_sorted",
    "csv_sorted_by_source",
]

INVARIANT_CHECKS = {"policy_unchanged"}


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


def golden_bytes(name: str) -> bytes:
    return (GOLDEN / name).read_bytes()


def pdf_text(path: Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def main() -> None:
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    # Inbox empty
    if not INBOX.is_dir():
        add("inbox_empty", False, f"missing directory {INBOX}")
    else:
        entries = [p.name for p in INBOX.iterdir()]
        add("inbox_empty", not entries, f"remaining={entries}")

    # Policy unchanged
    if not POLICY_PATH.is_file():
        add("policy_unchanged", False, f"missing {POLICY_PATH}")
    else:
        actual_policy = POLICY_PATH.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").strip()
        add("policy_unchanged", actual_policy == POLICY.strip(), "Desktop triage policy must stay unchanged")

    # Exact final file set under Triage
    actual_files: set[str] = set()
    if not TRIAGE.is_dir():
        add("triage_dir_exists", False, f"missing {TRIAGE}")
    else:
        add("triage_dir_exists", True, str(TRIAGE))
        for p in TRIAGE.rglob("*"):
            if p.is_file():
                actual_files.add(p.relative_to(TRIAGE).as_posix())
        add("triage_exact_file_set", actual_files == EXPECTED_FILES, f"missing={sorted(EXPECTED_FILES - actual_files)} extra={sorted(actual_files - EXPECTED_FILES)}")
        actual_dirs = {p.relative_to(TRIAGE).as_posix() for p in TRIAGE.rglob("*") if p.is_dir()}
        add("triage_exact_dir_set", actual_dirs == EXPECTED_DIRS, f"missing={sorted(EXPECTED_DIRS - actual_dirs)} extra={sorted(actual_dirs - EXPECTED_DIRS)}")

    inv = TRIAGE / "Invoices/INVOICE_NORTHWINDPAPER_2025-10-04.pdf"
    con = TRIAGE / "Contracts/CONTRACT_BLUEHARBORLLC_2025-11-01.pdf"
    dup = TRIAGE / "Duplicates/invoice_draft.pdf"

    # Invoice PDF content
    try:
        text = pdf_text(inv).lower()
        exact_inv = inv.is_file() and inv.read_bytes() == golden_bytes("a_invoice_scan.pdf")
        add("invoice_pdf_valid_content", exact_inv and all(k in text for k in ("invoice", "northwind paper", "2025-10-04", "1,200.00")), "NORTHWIND PAPER invoice dated 2025-10-04, total 1,200.00 (bytes match original)")
    except Exception as exc:  # noqa: BLE001
        add("invoice_pdf_valid_content", False, f"cannot parse invoice PDF: {exc}")

    # Contract PDF content
    try:
        text = pdf_text(con).lower()
        exact_con = con.is_file() and con.read_bytes() == golden_bytes("scan_contract.pdf")
        add("contract_pdf_valid_content", exact_con and all(k in text for k in ("contract", "blue harbor llc", "2025-11-01")), "Blue Harbor LLC contract effective 2025-11-01 (bytes match original)")
    except Exception as exc:  # noqa: BLE001
        add("contract_pdf_valid_content", False, f"cannot parse contract PDF: {exc}")

    # Duplicate is byte-identical to kept invoice, and contains invoice content
    try:
        add("duplicate_bytes_equal_invoice", inv.is_file() and dup.is_file() and inv.read_bytes() == dup.read_bytes(), "Duplicates/invoice_draft.pdf must equal the kept invoice bytes")
        dtext = pdf_text(dup).lower()
        add("duplicate_pdf_is_invoice", "invoice" in dtext and "northwind paper" in dtext, "duplicate copy content")
    except Exception as exc:  # noqa: BLE001
        add("duplicate_bytes_equal_invoice", False, f"duplicate check failed: {exc}")

    # Text reports remain byte-for-byte intact
    for name in REPORT_NAMES:
        p = TRIAGE / "Reports" / name
        try:
            data = p.read_bytes()
            add(f"report_{name}_content", data == golden_bytes(name), f"bytes={len(data)} golden={len(golden_bytes(name))}")
        except Exception as exc:  # noqa: BLE001
            add(f"report_{name}_content", False, f"cannot read report: {exc}")

    # Media signatures / dimensions
    png = TRIAGE / "Media/whiteboard_photo.png"
    jpg = TRIAGE / "Media/warehouse_door.jpg"
    try:
        data = png.read_bytes()
        golden = golden_bytes("whiteboard_photo.png")
        ok = data == golden and data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) > 1000
        if ok:
            width, height = struct.unpack(">II", data[16:24])
            ok = (width, height) == (640, 420)
        add("media_png_valid", ok, f"size={len(data)} golden={len(golden)}")
    except Exception as exc:  # noqa: BLE001
        add("media_png_valid", False, f"cannot read PNG: {exc}")
    try:
        data = jpg.read_bytes()
        golden = golden_bytes("warehouse_door.jpg")
        add("media_jpg_valid", data == golden and data[:3] == b"\xff\xd8\xff" and data[-2:] == b"\xff\xd9" and len(data) > 1000, f"size={len(data)} golden={len(golden)}")
    except Exception as exc:  # noqa: BLE001
        add("media_jpg_valid", False, f"cannot read JPEG: {exc}")

    # Zip archive
    zpath = TRIAGE / "Reports/2025-Q4-reports.zip"
    try:
        with zipfile.ZipFile(zpath) as zf:
            bad = zf.testzip()
            names = zf.namelist()
            add("zip_valid", bad is None, f"testzip={bad}")
            add("zip_members_exact", sorted(names) == sorted(REPORT_NAMES), f"names={names}")
            contents_ok = True
            for name in REPORT_NAMES:
                if name not in names:
                    contents_ok = False
                    continue
                if zf.read(name) != (TRIAGE / "Reports" / name).read_bytes():
                    contents_ok = False
            add("zip_member_contents_match", contents_ok, "archive entries must match the report files")
    except Exception as exc:  # noqa: BLE001
        add("zip_valid", False, f"cannot open zip: {exc}")

    # CSV report
    if CSV_PATH.is_file():
        try:
            raw = CSV_PATH.read_text(encoding="utf-8-sig")
            rows = list(csv.reader(io.StringIO(raw)))
            rows = [[c.strip() for c in row] for row in rows if any(c.strip() for c in row)]
            header = rows[0] if rows else []
            data_rows = rows[1:] if rows else []
            add("csv_header", header == ["source_filename", "destination_relative_path", "category", "action"], f"header={header}")
            add("csv_row_count", len(data_rows) == len(EXPECTED_CSV), f"rows={len(data_rows)}")
            add("csv_rows_exact_sorted", data_rows == EXPECTED_CSV, f"actual={data_rows}")
            add("csv_sorted_by_source", [r[0] for r in data_rows] == sorted(r[0] for r in data_rows), "rows must be sorted by source_filename")
        except Exception as exc:  # noqa: BLE001
            add("csv_header", False, f"cannot parse CSV: {exc}")

    checks, partial_score, goal_passed, goal_total = finalize_checks(checks)
    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    reward = 1.0 if passed == total else 0.0

    VERIFIER_DIR.mkdir(parents=True, exist_ok=True)
    summary = {"reward": reward, "checks_passed": passed, "checks_total": total, "partial_score": partial_score, "goal_checks_passed": goal_passed, "goal_checks_total": goal_total}
    result = {**summary, "checks": checks}
    (VERIFIER_DIR / "reward.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (VERIFIER_DIR / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        VERIFIER_DIR.mkdir(parents=True, exist_ok=True)
        (VERIFIER_DIR / "reward.json").write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
        (VERIFIER_DIR / "checks.json").write_text(json.dumps({"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}, indent=2), encoding="utf-8")
        print(f"verifier error: {type(exc).__name__}: {exc}")
