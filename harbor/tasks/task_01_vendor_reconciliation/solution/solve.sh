#!/bin/bash
# Oracle reference solution for task_01 (not GUI process evidence).
set -euo pipefail

python3 - <<'PY'
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font

src = Path("/home/oai/Documents/Vendor_Ledger.xlsx")
out = Path("/home/oai/Documents/Vendor_Ledger_Reviewed.xlsx")

wb = load_workbook(src)
ws = wb["Transactions"]
fx = wb["FX Rates"]
rates = {fx.cell(r, 1).value: float(fx.cell(r, 2).value) for r in range(2, fx.max_row + 1)}

ws["J1"] = "Amount (USD)"
ws["K1"] = "Duplicate?"
ws.column_dimensions["J"].width = 15
ws.column_dimensions["K"].width = 12
first_seen = {}
for r in range(2, ws.max_row + 1):
    txn = ws.cell(r, 1).value
    vendor = ws.cell(r, 3).value
    invoice = ws.cell(r, 5).value
    amount = float(ws.cell(r, 6).value)
    currency = ws.cell(r, 7).value
    key = (vendor, invoice)
    dup = "YES" if key in first_seen else "NO"
    first_seen.setdefault(key, txn)
    ws.cell(r, 10, round(amount * rates[currency], 2))
    ws.cell(r, 11, dup)
ws["J1"].font = Font(bold=True)
ws["K1"].font = Font(bold=True)

summary = {"Engineering": 0.0, "Facilities": 0.0, "Finance": 0.0, "Sales": 0.0}
for r in range(2, ws.max_row + 1):
    status = ws.cell(r, 8).value
    dept = ws.cell(r, 4).value
    if status in ("Paid", "Approved") and ws.cell(r, 11).value == "NO":
        summary[dept] = round(summary[dept] + float(ws.cell(r, 10).value), 2)

rec = wb.create_sheet("Reconciliation")
rec.column_dimensions["A"].width = 18
rec.column_dimensions["B"].width = 16
rec.append(["Department", "Approved USD"])
for dept in sorted(summary):
    rec.append([dept, summary[dept]])
rec.append(["TOTAL", round(sum(v for v in summary.values()), 2)])
rec["A1"].font = Font(bold=True)
rec["B1"].font = Font(bold=True)
rec["A6"].font = Font(bold=True)
rec["B6"].font = Font(bold=True)
chart = BarChart()
chart.type = "col"
chart.title = "Approved USD by Department"
chart.y_axis.title = "Approved USD"
chart.x_axis.title = "Department"
chart.width = 16
chart.height = 9
data = Reference(rec, min_col=2, min_row=1, max_row=5)
cats = Reference(rec, min_col=1, min_row=2, max_row=5)
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
rec.add_chart(chart, "D2")
wb.save(out)
print(f"Wrote {out}")
PY

mkdir -p /tmp/oracle_lo
libreoffice --headless -env:UserInstallation=file:///tmp/oracle_lo --convert-to pdf \
  --outdir /home/oai/Documents /home/oai/Documents/Vendor_Ledger_Reviewed.xlsx
ls -l /home/oai/Documents/Vendor_Ledger_Reviewed.pdf
