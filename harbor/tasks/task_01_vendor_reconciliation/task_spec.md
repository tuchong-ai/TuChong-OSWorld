# Task 01 — Vendor Ledger Reconciliation

## Goal

Reconcile a 12-row, four-currency vendor ledger in LibreOffice Calc and deliver a reviewed workbook plus PDF export.

## Required deliverables

- `~/Documents/Vendor_Ledger_Reviewed.xlsx`
  - `Transactions`: add `Amount (USD)` in J and `Duplicate?` in K for all 12 rows.
  - Convert with the `FX Rates` sheet, rounded to two decimals.
  - Mark `YES` when the same `Vendor` + `Invoice #` appeared on an earlier date; otherwise `NO`.
  - Keep columns A:I, `FX Rates`, and the original workbook unchanged.
  - Add `Reconciliation` with `Department` / `Approved USD`, alphabetically ordered rows, and `TOTAL`.
  - Add a column (`barDir=col`) chart on `Reconciliation` using the four department values.
- `~/Documents/Vendor_Ledger_Reviewed.pdf`
  - Export the entire reviewed workbook: Transactions table (including J/K), FX table, and Reconciliation table/chart.
- `~/Documents/Vendor_Ledger.xlsx` must remain untouched.

## Expected values

- USD: T-1001 1200; T-1002 935; T-1003 1200; T-1004 800; T-1005 935; T-1006 1500; T-1007 1200; T-1008 525; T-1009 300; T-1010 1500; T-1011 525; T-1012 450.
- Duplicate YES: T-1003, T-1005, T-1007, T-1010, T-1011.
- Reconciliation: Engineering 1235; Facilities 1650; Finance 1500; Sales 1325; TOTAL 5710.

## Environment and process guard

- Shared v3 Debian bookworm desktop base + LibreOffice Calc.
- The initial workbook is byte-deterministic (fixed zip timestamps and document metadata) and has landscape fit-to-width print settings.
- LibreOffice is launched through `desktop_guard.py` (Landlock ABI >= 4 + ptrace/seccomp exec guard): child execution is restricted to LibreOffice/runtime libraries, direct dynamic-loader (`ld-linux`/`ld.so`) execution is denied, all TCP connect/bind is denied, and macro execution is disabled in the LibreOffice profile. No terminal or browser is installed; `/usr/bin/chromium` is a harmless stub for Harbor compatibility.

## Verifier

`tests/verify.py` returns 87 fixed checks: workbook structure, per-row USD/duplicate values, source/FX preservation, summary order/values/total, column-chart relationship/data, full-PDF table/row/value/duplicate/FX/summary checks with bounded parsing (no raw substring matching), and original-workbook invariants. Reward is 1.0 iff all checks pass. `partial_score` counts goal checks only.
