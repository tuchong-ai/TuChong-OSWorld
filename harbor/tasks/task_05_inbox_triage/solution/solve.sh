#!/bin/bash
# Oracle reference solution for task_05. Performs the final filesystem state
# directly to validate environment, artifacts and verifier. Not GUI evidence.
set -euo pipefail

python3 - <<'PY'
import csv
import shutil
import zipfile
from pathlib import Path

home = Path("/home/oai")
inbox = home / "Inbox"
triage = home / "Documents/Triage"
desktop = home / "Desktop"

for sub in ("Invoices", "Contracts", "Reports", "Media", "Duplicates"):
    (triage / sub).mkdir(parents=True, exist_ok=True)

moves = [
    ("a_invoice_scan.pdf", "Invoices/INVOICE_NORTHWINDPAPER_2025-10-04.pdf"),
    ("invoice_draft.pdf", "Duplicates/invoice_draft.pdf"),
    ("scan_contract.pdf", "Contracts/CONTRACT_BLUEHARBORLLC_2025-11-01.pdf"),
    ("notes_client_call.txt", "Reports/notes_client_call.txt"),
    ("q4_metrics.md", "Reports/q4_metrics.md"),
    ("vendor_quote.txt", "Reports/vendor_quote.txt"),
    ("whiteboard_photo.png", "Media/whiteboard_photo.png"),
    ("warehouse_door.jpg", "Media/warehouse_door.jpg"),
]
for src_name, rel_dest in moves:
    shutil.move(str(inbox / src_name), str(triage / rel_dest))

reports = ["notes_client_call.txt", "q4_metrics.md", "vendor_quote.txt"]
with zipfile.ZipFile(triage / "Reports/2025-Q4-reports.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    for name in reports:
        zf.write(triage / "Reports" / name, arcname=name)

rows = [
    ["a_invoice_scan.pdf", "Triage/Invoices/INVOICE_NORTHWINDPAPER_2025-10-04.pdf", "Invoices", "moved"],
    ["invoice_draft.pdf", "Triage/Duplicates/invoice_draft.pdf", "Duplicates", "duplicate_moved"],
    ["notes_client_call.txt", "Triage/Reports/notes_client_call.txt", "Reports", "moved"],
    ["q4_metrics.md", "Triage/Reports/q4_metrics.md", "Reports", "moved"],
    ["scan_contract.pdf", "Triage/Contracts/CONTRACT_BLUEHARBORLLC_2025-11-01.pdf", "Contracts", "moved"],
    ["vendor_quote.txt", "Triage/Reports/vendor_quote.txt", "Reports", "moved"],
    ["warehouse_door.jpg", "Triage/Media/warehouse_door.jpg", "Media", "moved"],
    ["whiteboard_photo.png", "Triage/Media/whiteboard_photo.png", "Media", "moved"],
]
with open(desktop / "triage_report.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["source_filename", "destination_relative_path", "category", "action"])
    w.writerows(rows)
print("Inbox triage oracle solution complete.")
PY
