#!/usr/bin/env python3
"""Independent verifier for task_01 (LibreOffice Calc vendor reconciliation)."""

from __future__ import annotations

import json
import os
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from openpyxl import load_workbook
from pypdf import PdfReader

EXPECTED_FILE = Path(__file__).resolve().parent / "expected.json"
EXPECTED = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
TRANSACTION_HEADERS = EXPECTED["transaction_headers"]
INITIAL_TX = [tuple(row) for row in EXPECTED["initial_tx"]]
INITIAL_FX_HEADERS = EXPECTED["initial_fx_headers"]
INITIAL_FX = [tuple(row) for row in EXPECTED["initial_fx"]]
EXPECTED_USD = EXPECTED["expected_usd"]
EXPECTED_DUP = EXPECTED["expected_dup"]
EXPECTED_SUMMARY = [tuple(row) for row in EXPECTED["expected_summary"]]
EXPECTED_TOTAL = EXPECTED["expected_total"]

EXPECTED_CHECK_NAMES = [
    "reviewed_xlsx_exists",
    "reviewed_xlsx_valid",
    "sheet_Transactions",
    "sheet_Reconciliation",
    "sheet_FX_Rates",
    "fx_rates_unchanged",
    "header_J_Amount_USD",
    "header_K_Duplicate",
    "transactions_12_rows",
    "transactions_exact_row_count",
    "transactions_unique_transactions",
    "transactions_headers_original",
    "transactions_no_extra_cells",
    "transactions_source_data_preserved",
    *[f"usd_{txn}" for txn in sorted(EXPECTED_USD)],
    *[f"dup_{txn}" for txn in sorted(EXPECTED_DUP)],
    "summary_header_found",
    "summary_departments_order",
    *[f"summary_value_{dept.lower()}" for dept, _ in EXPECTED_SUMMARY],
    "summary_total_found",
    "summary_total_value",
    "summary_no_extra_rows",
    "chart_on_reconciliation_sheet",
    "chart_present_column",
    "chart_has_series",
    "chart_references_reconciliation",
    "chart_data_matches_summary",
    "reviewed_pdf_valid",
    "pdf_has_transactions_header",
    "pdf_transaction_rows_complete",
    *[f"pdf_usd_{txn}" for txn in sorted(EXPECTED_USD)],
    *[f"pdf_dup_{txn}" for txn in sorted(EXPECTED_DUP)],
    "pdf_transaction_rows_not_duplicated",
    "pdf_has_fx_table",
    "pdf_has_summary_headers",
    "pdf_summary_rows_exact",
    "pdf_has_total_exact",
    "original_sheets_unchanged",
    "original_transactions_fully_unchanged",
    "original_fx_fully_unchanged",
]

INVARIANT_CHECKS = {
    "original_sheets_unchanged",
    "original_transactions_fully_unchanged",
    "original_fx_fully_unchanged",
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


def norm(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value if value is not None else "")).strip()


def close(a: Any, b: float, tol: float = 0.005) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def cell_matches(actual: Any, expected: Any) -> bool:
    if isinstance(expected, (int, float)):
        return close(actual, float(expected), 1e-6)
    return norm(actual) == norm(expected)


def row_matches(actual: list[Any] | tuple[Any, ...], expected: list[Any] | tuple[Any, ...]) -> bool:
    return len(actual) == len(expected) and all(cell_matches(a, e) for a, e in zip(actual, expected))


def find_summary(ws) -> tuple[list[tuple[str, Any]], Any, str]:
    header_row = None
    dept_col = value_col = None
    for r in range(1, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            if norm(ws.cell(r, c).value).lower() == "department":
                for c2 in range(1, ws.max_column + 1):
                    if norm(ws.cell(r, c2).value).lower() == "approved usd":
                        header_row, dept_col, value_col = r, c, c2
                        break
                if header_row:
                    break
        if header_row:
            break
    if not header_row:
        return [], None, "header row Department / Approved USD not found"
    rows: list[tuple[str, Any]] = []
    total = None
    for r in range(header_row + 1, ws.max_row + 1):
        dept = norm(ws.cell(r, dept_col).value)
        val = ws.cell(r, value_col).value
        if dept.upper() == "TOTAL":
            total = val
            break
        if dept == "" and val is None:
            continue
        rows.append((dept, val))
    return rows, total, ""


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _rel_id(elem: ET.Element) -> str | None:
    for key, value in elem.attrib.items():
        if _local(key) == "id" and "relationships" in key:
            return value
    return None


def _resolve(base_part: str, target: str) -> str:
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join(posixpath.dirname(base_part), target))


def _rels(zf: zipfile.ZipFile, part: str) -> dict[str, str]:
    rels_path = posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part) + ".rels")
    names = set(zf.namelist())
    if rels_path not in names:
        return {}
    root = ET.fromstring(zf.read(rels_path))
    out: dict[str, str] = {}
    for elem in root:
        if _local(elem.tag) == "Relationship" and elem.attrib.get("Id") and elem.attrib.get("Target"):
            out[elem.attrib["Id"]] = _resolve(part, elem.attrib["Target"])
    return out


def charts_on_sheet(xlsx_path: Path, sheet_name: str) -> list[tuple[str, str]]:
    with zipfile.ZipFile(xlsx_path) as zf:
        names = set(zf.namelist())
        if "xl/workbook.xml" not in names:
            return []
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        wb_rels = _rels(zf, "xl/workbook.xml")
        sheet_part = None
        for elem in wb.iter():
            if _local(elem.tag) == "sheet" and elem.attrib.get("name") == sheet_name:
                rid = _rel_id(elem)
                if rid:
                    sheet_part = wb_rels.get(rid)
                break
        if not sheet_part or sheet_part not in names:
            return []
        sheet_xml = ET.fromstring(zf.read(sheet_part))
        sheet_rels = _rels(zf, sheet_part)
        out: list[tuple[str, str]] = []
        for elem in sheet_xml.iter():
            if _local(elem.tag) != "drawing":
                continue
            rid = _rel_id(elem)
            drawing_part = sheet_rels.get(rid or "")
            if not drawing_part or drawing_part not in names:
                continue
            drawing_xml = ET.fromstring(zf.read(drawing_part))
            drawing_rels = _rels(zf, drawing_part)
            for chart_ref in drawing_xml.iter():
                if _local(chart_ref.tag) != "chart":
                    continue
                crid = _rel_id(chart_ref)
                chart_part = drawing_rels.get(crid or "")
                if chart_part and chart_part in names:
                    out.append((chart_part, zf.read(chart_part).decode("utf-8", "replace")))
        return out


def _descendants_local(elem: ET.Element, local: str) -> list[ET.Element]:
    return [c for c in elem.iter() if _local(c.tag) == local]


def _formula_texts(elem: ET.Element | None) -> list[str]:
    if elem is None:
        return []
    out: list[str] = []
    for f in _descendants_local(elem, "f"):
        if f.text and f.text.strip():
            out.append(f.text.strip())
    return out


def _cached_values(elem: ET.Element | None) -> list[str]:
    if elem is None:
        return []
    out: list[str] = []
    for cache in _descendants_local(elem, "numCache") + _descendants_local(elem, "strCache") + _descendants_local(elem, "strLit"):
        for pt in _descendants_local(cache, "pt"):
            v = next((c for c in pt if _local(c.tag) == "v"), None)
            if v is not None and v.text is not None:
                out.append(v.text.strip())
    return out


def _read_ref_values(rec_ws, formula: str) -> list[Any] | None:
    if "reconciliation" not in formula.lower():
        return None
    m = re.search(r"(\$?[A-Za-z]{1,3}\$?\d+(?::\$?[A-Za-z]{1,3}\$?\d+)?)\s*$", formula)
    if not m:
        return None
    ref = m.group(1).replace("$", "")
    if ":" in ref:
        start, end = ref.split(":", 1)
    else:
        start = end = ref
    ms = re.fullmatch(r"([A-Za-z]{1,3})(\d+)", start)
    me = re.fullmatch(r"([A-Za-z]{1,3})(\d+)", end)
    if not ms or not me:
        return None
    c1, r1 = ms.group(1).upper(), int(ms.group(2))
    c2, r2 = me.group(1).upper(), int(me.group(2))
    if r1 > r2:
        r1, r2 = r2, r1
    if c1 != c2:
        return None
    vals: list[Any] = []
    for r in range(r1, r2 + 1):
        vals.append(rec_ws[f"{c1}{r}"].value)
    return vals


def _chart_series(xml_text: str) -> list[dict[str, Any]]:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []
    out: list[dict[str, Any]] = []
    for ser in _descendants_local(root, "ser"):
        val_el = next((c for c in ser if _local(c.tag) == "val"), None)
        cat_el = next((c for c in ser if _local(c.tag) == "cat"), None)
        out.append({
            "val_formulas": _formula_texts(val_el),
            "val_cache": _cached_values(val_el),
            "cat_formulas": _formula_texts(cat_el),
            "cat_cache": _cached_values(cat_el),
        })
    return out


def _series_pairs(series: dict[str, Any], rec_ws) -> list[tuple[str, float]] | None:
    cats: list[Any] | None = None
    vals: list[Any] | None = None
    if series["cat_formulas"]:
        for f in series["cat_formulas"]:
            resolved = _read_ref_values(rec_ws, f)
            if resolved is not None:
                cats = resolved
                break
    if cats is None and series["cat_cache"]:
        cats = series["cat_cache"]
    if series["val_formulas"]:
        for f in series["val_formulas"]:
            resolved = _read_ref_values(rec_ws, f)
            if resolved is not None:
                vals = resolved
                break
    if vals is None and series["val_cache"]:
        vals = series["val_cache"]
    if cats is None or vals is None or len(cats) != len(vals) or not cats:
        return None
    pairs: list[tuple[str, float]] = []
    for c, v in zip(cats, vals):
        try:
            pairs.append((norm(c), float(v)))
        except (TypeError, ValueError):
            return None
    return pairs


def pdf_number_token(value: float) -> str:
    return f"{float(value):.2f}".rstrip("0").rstrip(".")


def parse_pdf_transaction_rows(lines: list[str]) -> list[dict[str, Any]]:
    rows = []
    for line in lines:
        s = re.sub(r"\s+", " ", line).strip()
        m = re.match(r"^(T-\d{4})\s+(.*)$", s)
        if not m:
            continue
        txn = m.group(1)
        body = m.group(2)
        tail = re.search(r"(\d[\d,]*(?:\.\d{1,2})?)\s*(YES|NO)\s*$", body)
        if tail:
            value_raw, dup = tail.group(1), tail.group(2)
            source_part = body[:tail.start()].strip()
        else:
            value_raw, dup, source_part = None, None, body
        rows.append({"txn": txn, "line": s, "source": source_part, "amount_raw": value_raw, "dup": dup})
    return rows


def source_fields_present(row: dict[str, Any]) -> tuple[bool, str]:
    txn = row["txn"]
    source = next(r for r in INITIAL_TX if r[0] == txn)
    _, date, vendor, dept, invoice, amount, currency, status, notes = source
    line = row["source"].strip()
    # Parse the source columns in order with exact values.  A substring check
    # would accept e.g. source Amount 11200.00 for expected 1200.00, or a
    # vendor/invoice fragment embedded in another field.  pypdf extraction
    # glues the right-aligned Amount and Currency cells ("1200.00USD"), so the
    # separator between those two specific cells is optional; every other
    # field boundary remains required whitespace.
    head = [date, vendor, dept, invoice, f"{float(amount):.2f}"]
    tail = [currency, status, notes]
    pattern = (
        r"\s+".join(re.escape(str(x)) for x in head)
        + r"\s*"
        + r"\s+".join(re.escape(str(x)) for x in tail)
    )
    matched = re.fullmatch(pattern, line) is not None
    return matched, f"expected_fields={head + tail} line={row['line']!r}"


def verify(artifact_root: Path | None = None, verifier_dir: Path | None = None) -> dict[str, Any]:
    artifact_root = Path(artifact_root or os.environ.get("ARTIFACT_ROOT", "/"))
    verifier_dir = Path(verifier_dir or os.environ.get("VERIFIER_DIR", "/logs/verifier"))
    docs = artifact_root / "home/oai/Documents"
    reviewed_xlsx = docs / "Vendor_Ledger_Reviewed.xlsx"
    reviewed_pdf = docs / "Vendor_Ledger_Reviewed.pdf"
    original_xlsx = docs / "Vendor_Ledger.xlsx"

    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    wb = None
    if not reviewed_xlsx.is_file():
        add("reviewed_xlsx_exists", False, f"missing {reviewed_xlsx}")
    else:
        add("reviewed_xlsx_exists", True, str(reviewed_xlsx))
        try:
            wb = load_workbook(reviewed_xlsx, data_only=True)
            add("reviewed_xlsx_valid", True, f"sheets={wb.sheetnames}")
        except Exception as exc:  # noqa: BLE001
            add("reviewed_xlsx_valid", False, f"cannot open workbook: {exc}")

    if wb is not None:
        add("sheet_Transactions", "Transactions" in wb.sheetnames, f"sheets={wb.sheetnames}")
        add("sheet_Reconciliation", "Reconciliation" in wb.sheetnames, f"sheets={wb.sheetnames}")
        add("sheet_FX_Rates", "FX Rates" in wb.sheetnames, f"sheets={wb.sheetnames}")

        if "FX Rates" in wb.sheetnames:
            fxws = wb["FX Rates"]
            fx_rows = [tuple(fxws.cell(r, c).value for c in (1, 2)) for r in range(1, fxws.max_row + 1) if any(fxws.cell(r, c).value is not None for c in (1, 2))]
            fx_ok = len(fx_rows) == len(INITIAL_FX) + 1 and row_matches(fx_rows[0], INITIAL_FX_HEADERS) and all(row_matches(a, e) for a, e in zip(fx_rows[1:], INITIAL_FX))
            add("fx_rates_unchanged", fx_ok, f"fx={fx_rows!r}")

        if "Transactions" in wb.sheetnames:
            ws = wb["Transactions"]
            h_j = norm(ws["J1"].value).lower()
            h_k = norm(ws["K1"].value).lower()
            add("header_J_Amount_USD", h_j in {"amount (usd)", "amount(usd)"}, f"J1={ws['J1'].value!r}")
            add("header_K_Duplicate", h_k == "duplicate?", f"K1={ws['K1'].value!r}")

            expected_order = [row[0] for row in INITIAL_TX]
            txn_rows: list[tuple[int, str]] = []
            for r in range(2, ws.max_row + 1):
                row_vals = [ws.cell(r, c).value for c in range(1, max(ws.max_column, 11) + 1)]
                if all(v is None or norm(v) == "" for v in row_vals):
                    continue
                txn = norm(ws.cell(r, 1).value)
                txn_rows.append((r, txn))
            txn_ids = [t for _, t in txn_rows]
            by_txn: dict[str, tuple[Any, Any]] = {}
            source_rows: dict[str, tuple[Any, ...]] = {}
            for r, txn in txn_rows:
                if txn:
                    by_txn[txn] = (ws.cell(r, 10).value, ws.cell(r, 11).value)
                    source_rows[txn] = tuple(ws.cell(r, c).value for c in range(1, 10))

            add("transactions_12_rows", txn_ids == expected_order, f"rows={txn_ids}")
            add("transactions_exact_row_count", len(txn_rows) == len(INITIAL_TX), f"count={len(txn_rows)} expected={len(INITIAL_TX)} rows={txn_ids}")
            add(
                "transactions_unique_transactions",
                len(txn_ids) == len(set(txn_ids)) and all(txn_ids.count(t) == 1 for t in expected_order) and all(t != "" for t in txn_ids),
                f"rows={txn_ids}",
            )
            header_ok = row_matches([ws.cell(1, c).value for c in range(1, 10)], TRANSACTION_HEADERS)
            add("transactions_headers_original", header_ok, f"headers={[ws.cell(1, c).value for c in range(1, 10)]!r}")
            extra_cells = []
            for r in range(1, ws.max_row + 1):
                for c in range(1, ws.max_column + 1):
                    val = ws.cell(r, c).value
                    if val is None or norm(val) == "":
                        continue
                    if r > 1 + len(INITIAL_TX) or c > 11:
                        extra_cells.append(f"{ws.cell(r, c).coordinate}={val!r}")
            add("transactions_no_extra_cells", not extra_cells, f"extra_cells={extra_cells[:12]}")

            initial_by_txn = {row[0]: row for row in INITIAL_TX}
            preserved = (
                len(txn_rows) == len(INITIAL_TX)
                and len(set(txn_ids)) == len(txn_ids)
                and set(source_rows.keys()) == set(initial_by_txn.keys())
                and all(row_matches(source_rows[txn], initial_by_txn[txn]) for txn in initial_by_txn)
            )
            add("transactions_source_data_preserved", preserved, "columns A:I must remain unchanged for all 12 transactions exactly once")

            for txn, exp in EXPECTED_USD.items():
                got = by_txn.get(txn, (None, None))
                add(f"usd_{txn}", txn_ids.count(txn) == 1 and close(got[0], exp), f"count={txn_ids.count(txn)} got={got[0]!r} expected={exp}")
            for txn, exp in EXPECTED_DUP.items():
                got = by_txn.get(txn, (None, None))
                val = norm(got[1]).upper()
                add(f"dup_{txn}", txn_ids.count(txn) == 1 and val == exp, f"count={txn_ids.count(txn)} got={got[1]!r} expected={exp}")

        if "Reconciliation" in wb.sheetnames:
            rows, total, err = find_summary(wb["Reconciliation"])
            add("summary_header_found", not err, err or "found")
            got_depts = [d for d, _ in rows]
            exp_depts = [d for d, _ in EXPECTED_SUMMARY]
            add("summary_departments_order", got_depts == exp_depts, f"got={got_depts} expected={exp_depts}")
            for (dept, exp), (_gd, val) in zip(EXPECTED_SUMMARY, rows):
                add(f"summary_value_{dept.lower()}", close(val, exp), f"got={val!r} expected={exp}")
            add("summary_total_found", total is not None, f"total={total!r}")
            add("summary_total_value", close(total, EXPECTED_TOTAL), f"got={total!r} expected={EXPECTED_TOTAL}")
            rec_ws = wb["Reconciliation"]
            rec_extra = []
            max_summary_row = 1 + len(EXPECTED_SUMMARY) + 1
            for r in range(1, rec_ws.max_row + 1):
                for c in range(1, rec_ws.max_column + 1):
                    val = rec_ws.cell(r, c).value
                    if val is None or norm(val) == "":
                        continue
                    if r > max_summary_row or c > 2:
                        rec_extra.append(f"{rec_ws.cell(r, c).coordinate}={val!r}")
            add("summary_no_extra_rows", not rec_extra, f"extra_cells={rec_extra[:12]} max_row={rec_ws.max_row} max_col={rec_ws.max_column}")

    if reviewed_xlsx.is_file():
        try:
            sheet_charts = charts_on_sheet(reviewed_xlsx, "Reconciliation")
            chart_names = [name for name, _ in sheet_charts]
            column_charts = [
                (n, xml) for n, xml in sheet_charts
                if re.search(r"<(?:\w+:)?barChart\b", xml)
                and re.search(r"<(?:\w+:)?barDir\b[^>]*\bval=[\"']col[\"']", xml)
            ]
            add("chart_on_reconciliation_sheet", bool(sheet_charts), f"charts_on_sheet={chart_names}")
            add("chart_present_column", bool(column_charts), f"column_charts={[n for n, _ in column_charts]}")
            series_by_chart = [(n, _chart_series(xml)) for n, xml in column_charts]
            has_series = any(series for _, series in series_by_chart)
            add("chart_has_series", has_series, f"series_counts={[(n, len(s)) for n, s in series_by_chart]}")
            ref_ok = False
            data_ok = False
            rec_ws = wb["Reconciliation"] if wb is not None and "Reconciliation" in wb.sheetnames else None
            expected_pairs = {(dept, round(float(val), 2)) for dept, val in EXPECTED_SUMMARY}
            if rec_ws is not None:
                for _, series_list in series_by_chart:
                    for ser in series_list:
                        if any("reconciliation" in f.lower() for f in ser["val_formulas"] + ser["cat_formulas"]):
                            ref_ok = True
                        pairs = _series_pairs(ser, rec_ws)
                        if pairs is not None:
                            got_pairs = {(name, round(val, 2)) for name, val in pairs}
                            if got_pairs == expected_pairs:
                                data_ok = True
            add("chart_references_reconciliation", ref_ok, f"chart_series_refs={series_by_chart}")
            add("chart_data_matches_summary", data_ok, f"expected_pairs={sorted(expected_pairs)}")
        except Exception as exc:  # noqa: BLE001
            add("chart_on_reconciliation_sheet", False, f"chart inspection failed: {exc}")
            add("chart_present_column", False, "chart inspection failed")
            add("chart_has_series", False, "chart inspection failed")
            add("chart_references_reconciliation", False, "chart inspection failed")
            add("chart_data_matches_summary", False, "chart inspection failed")

    if not reviewed_pdf.is_file():
        add("reviewed_pdf_valid", False, f"missing {reviewed_pdf}")
    else:
        try:
            reader = PdfReader(str(reviewed_pdf))
            n_pages = len(reader.pages)
            raw = "\n".join((p.extract_text() or "") for p in reader.pages)
            lines = [re.sub(r"\s+", " ", line).strip() for line in raw.splitlines() if line.strip()]
            flat = " ".join(lines)
            add("reviewed_pdf_valid", n_pages >= 2, f"pages={n_pages}")

            header_line = next((l for l in lines if "Txn ID" in l), "")
            header_ok = all(tok in header_line for tok in [
                "Txn ID", "Date", "Vendor", "Department", "Invoice #", "Amount", "Currency",
                "Payment Status", "Notes", "Amount (USD)", "Duplicate?"
            ])
            add("pdf_has_transactions_header", header_ok, f"header_line={header_line!r}")

            txn_rows = parse_pdf_transaction_rows(lines)
            txns_in_order = [r["txn"] for r in txn_rows]
            expected_order = [r[0] for r in INITIAL_TX]
            add(
                "pdf_transaction_rows_complete",
                txns_in_order == expected_order and all(source_fields_present(r)[0] for r in txn_rows),
                f"order={txns_in_order} source_errors={[source_fields_present(r)[1] for r in txn_rows if not source_fields_present(r)[0]][:4]}",
            )
            for r in txn_rows:
                txn = r["txn"]
                add(f"pdf_usd_{txn}", r["amount_raw"] is not None and close(r["amount_raw"].replace(",", ""), EXPECTED_USD.get(txn, -1)), f"got={r['amount_raw']!r} expected={EXPECTED_USD.get(txn)} line={r['line']!r}")
                add(f"pdf_dup_{txn}", (r["dup"] or "").upper() == EXPECTED_DUP.get(txn), f"got={r['dup']!r} expected={EXPECTED_DUP.get(txn)}")
            counts = {txn: txns_in_order.count(txn) for txn in expected_order}
            add("pdf_transaction_rows_not_duplicated", all(counts[t] == 1 for t in expected_order), f"counts={counts}")

            fx_header = next((l for l in lines if "Currency" in l and "USD per unit" in l), "")
            fx_pairs_ok = True
            fx_detail = []
            for currency, rate in INITIAL_FX:
                pat = re.compile(rf"^{re.escape(currency)}\s+{re.escape(f'{float(rate):.2f}')}$")
                hits = [l for l in lines if pat.match(l)]
                if len(hits) != 1:
                    fx_pairs_ok = False
                    fx_detail.append(f"{currency}:{hits}")
            add("pdf_has_fx_table", bool(fx_header) and fx_pairs_ok, f"header={fx_header!r} pairs_errors={fx_detail}")

            summary_header = next((l for l in lines if "Department" in l and "Approved USD" in l), "")
            add("pdf_has_summary_headers", bool(summary_header), f"summary_header={summary_header!r}")
            summary_rows = []
            for l in lines:
                m = re.match(r"^(Engineering|Facilities|Finance|Sales|TOTAL)\s+\$?([\d,]+(?:\.\d{1,2})?)(?:\s*USD)?$", l)
                if m:
                    summary_rows.append((m.group(1), float(m.group(2).replace(",", ""))))
            expected_summary_rows = [(d, float(v)) for d, v in EXPECTED_SUMMARY] + [("TOTAL", float(EXPECTED_TOTAL))]
            summary_ok = len(summary_rows) == len(expected_summary_rows) and all(
                got[0] == exp[0] and close(got[1], exp[1]) for got, exp in zip(summary_rows, expected_summary_rows)
            )
            add("pdf_summary_rows_exact", summary_ok, f"rows={summary_rows} expected={expected_summary_rows}")
            add("pdf_has_total_exact", any(r[0] == "TOTAL" and close(r[1], EXPECTED_TOTAL) for r in summary_rows), f"rows={summary_rows}")
        except Exception as exc:  # noqa: BLE001
            add("reviewed_pdf_valid", False, f"cannot parse PDF: {exc}")
            add("pdf_has_transactions_header", False, "PDF parse failed")
            add("pdf_transaction_rows_complete", False, "PDF parse failed")
            for txn in sorted(EXPECTED_USD):
                add(f"pdf_usd_{txn}", False, "PDF parse failed")
            for txn in sorted(EXPECTED_DUP):
                add(f"pdf_dup_{txn}", False, "PDF parse failed")
            add("pdf_transaction_rows_not_duplicated", False, "PDF parse failed")
            add("pdf_has_fx_table", False, "PDF parse failed")
            add("pdf_has_summary_headers", False, "PDF parse failed")
            add("pdf_summary_rows_exact", False, "PDF parse failed")
            add("pdf_has_total_exact", False, "PDF parse failed")

    if not original_xlsx.is_file():
        add("original_xlsx_exists", False, f"missing {original_xlsx}")
    else:
        try:
            owb = load_workbook(original_xlsx, data_only=True)
            add("original_sheets_unchanged", set(owb.sheetnames) == {"Transactions", "FX Rates"}, f"sheets={owb.sheetnames}")
            if "Transactions" in owb.sheetnames:
                ows = owb["Transactions"]
                header_ok = row_matches([ows.cell(1, c).value for c in range(1, 10)], TRANSACTION_HEADERS)
                rows_ok = all(row_matches([ows.cell(r, c).value for c in range(1, 10)], INITIAL_TX[r - 2]) for r in range(2, 14))
                extra = any(
                    ows.cell(r, c).value is not None
                    for r in range(1, ows.max_row + 1)
                    for c in range(1, ows.max_column + 1)
                    if r > 13 or c > 9
                )
                add("original_transactions_fully_unchanged", header_ok and rows_ok and not extra, f"header_ok={header_ok} rows_ok={rows_ok} extra_data={extra}")
            if "FX Rates" in owb.sheetnames:
                ofx = owb["FX Rates"]
                fx_rows = [tuple(ofx.cell(r, c).value for c in (1, 2)) for r in range(1, ofx.max_row + 1) if any(ofx.cell(r, c).value is not None for c in (1, 2))]
                fx_ok = len(fx_rows) == len(INITIAL_FX) + 1 and row_matches(fx_rows[0], INITIAL_FX_HEADERS) and all(row_matches(a, e) for a, e in zip(fx_rows[1:], INITIAL_FX))
                add("original_fx_fully_unchanged", fx_ok, f"fx={fx_rows!r}")
        except Exception as exc:  # noqa: BLE001
            add("original_sheets_unchanged", False, f"cannot open original workbook: {exc}")

    checks, partial_score, goal_passed, goal_total = finalize_checks(checks)
    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    reward = 1.0 if passed == total else 0.0

    verifier_dir.mkdir(parents=True, exist_ok=True)
    summary = {"reward": reward, "checks_passed": passed, "checks_total": total, "partial_score": partial_score, "goal_checks_passed": goal_passed, "goal_checks_total": goal_total}
    result = {**summary, "checks": checks}
    (verifier_dir / "reward.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (verifier_dir / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    result = verify()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        vdir = Path(os.environ.get("VERIFIER_DIR", "/logs/verifier"))
        vdir.mkdir(parents=True, exist_ok=True)
        (vdir / "reward.json").write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
        (vdir / "checks.json").write_text(json.dumps({"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}, indent=2), encoding="utf-8")
        print(f"verifier error: {type(exc).__name__}: {exc}")
