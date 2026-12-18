#!/usr/bin/env python3
"""Deterministic initial workbook for task_01 (Vendor ledger reconciliation)."""

from __future__ import annotations

import os
import shutil
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.utils import get_column_letter

WORKBOOK_PATH = Path(os.environ.get("VENDOR_LEDGER_PATH", "/home/oai/Documents/Vendor_Ledger.xlsx"))

TRANSACTIONS = [
    ("T-1001", "2025-10-02", "Northwind Paper", "Facilities", "NW-2201", 1200.00, "USD", "Paid", "office supplies"),
    ("T-1002", "2025-10-03", "Helios Cloud", "Engineering", "HC-8841", 850.00, "EUR", "Paid", "compute"),
    ("T-1003", "2025-10-05", "Northwind Paper", "Facilities", "NW-2201", 1200.00, "USD", "Paid", "duplicate submission"),
    ("T-1004", "2025-10-06", "Brightline Travel", "Sales", "BT-5510", 640.00, "GBP", "Approved", "conference"),
    ("T-1005", "2025-10-07", "Helios Cloud", "Engineering", "HC-8841", 850.00, "EUR", "Cancelled", "later duplicate"),
    ("T-1006", "2025-10-09", "Acme Legal", "Finance", "AL-3302", 2000.00, "CAD", "Approved", "retainer"),
    ("T-1007", "2025-10-10", "Northwind Paper", "Facilities", "NW-2201", 1200.00, "USD", "Approved", "third copy"),
    ("T-1008", "2025-10-11", "Brightline Travel", "Sales", "BT-5512", 420.00, "GBP", "Paid", "client visit"),
    ("T-1009", "2025-10-12", "Helios Cloud", "Engineering", "HC-8850", 300.00, "USD", "Approved", "storage"),
    ("T-1010", "2025-10-14", "Acme Legal", "Finance", "AL-3302", 2000.00, "CAD", "Paid", "duplicate invoice"),
    ("T-1011", "2025-10-15", "Brightline Travel", "Sales", "BT-5512", 420.00, "GBP", "Cancelled", "duplicate submission"),
    ("T-1012", "2025-10-17", "Northwind Paper", "Facilities", "NW-2205", 450.00, "USD", "Paid", "toner"),
]

HEADERS = ["Txn ID", "Date", "Vendor", "Department", "Invoice #", "Amount", "Currency", "Payment Status", "Notes"]
FX_HEADERS = ["Currency", "USD per unit"]
FX_RATES = [("CAD", 0.75), ("EUR", 1.10), ("GBP", 1.25), ("USD", 1.00)]
FIXED_ZIP_TIME = (2025, 1, 1, 0, 0, 0)


def normalize_zip(path: Path) -> None:
    """Rewrite the xlsx zip with fixed member timestamps for byte determinism."""
    fd, tmp_name = tempfile.mkstemp(suffix=".xlsx", dir=str(path.parent))
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with zipfile.ZipFile(path, "r") as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for info in sorted(zin.infolist(), key=lambda i: i.filename):
                data = zin.read(info.filename)
                zi = zipfile.ZipInfo(info.filename, date_time=FIXED_ZIP_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = info.external_attr
                zout.writestr(zi, data)
        shutil.move(str(tmp), str(path))
    finally:
        if tmp.exists():
            tmp.unlink()


def setup_print(ws) -> None:
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_margins.left = 0.25
    ws.page_margins.right = 0.25
    ws.page_margins.top = 0.4
    ws.page_margins.bottom = 0.4
    ws.print_options.horizontalCentered = True


def style_header(ws, ncols: int) -> None:
    fill = PatternFill("solid", fgColor="DCE6F1")
    for col in range(1, ncols + 1):
        c = ws.cell(row=1, column=col)
        c.font = Font(bold=True)
        c.fill = fill
        c.alignment = Alignment(horizontal="left")


def main() -> None:
    WORKBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.properties.creator = "Tuchong AI Lab"
    wb.properties.lastModifiedBy = "Tuchong AI Lab"
    wb.properties.title = "Vendor Ledger"
    wb.properties.created = datetime(2025, 1, 1, 0, 0, 0)
    wb.properties.modified = datetime(2025, 1, 1, 0, 0, 0)

    ws = wb.active
    ws.title = "Transactions"
    ws.append(HEADERS)
    for row in TRANSACTIONS:
        ws.append(list(row))
    style_header(ws, len(HEADERS))
    widths = [10, 12, 20, 15, 12, 12, 10, 16, 24]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for r in range(2, len(TRANSACTIONS) + 2):
        ws.cell(row=r, column=6).number_format = "0.00"
    ws.print_area = "A1:K13"
    ws.print_title_rows = "1:1"
    setup_print(ws)

    fx = wb.create_sheet("FX Rates")
    fx.append(FX_HEADERS)
    for row in FX_RATES:
        fx.append(list(row))
    style_header(fx, len(FX_HEADERS))
    fx.column_dimensions["A"].width = 12
    fx.column_dimensions["B"].width = 14
    for r in range(2, len(FX_RATES) + 2):
        fx.cell(row=r, column=2).number_format = "0.00"
    fx.print_area = "A1:B5"
    setup_print(fx)

    wb.save(WORKBOOK_PATH)
    normalize_zip(WORKBOOK_PATH)
    print(f"Wrote {WORKBOOK_PATH}")


if __name__ == "__main__":
    main()
