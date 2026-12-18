#!/usr/bin/env python3
"""Deterministic initial inbox/triage fixtures for task_05."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas

HOME = Path(os.environ.get("HARBOR_TEST_HOME", "/home/oai"))
INBOX = HOME / "Inbox"
DESKTOP = HOME / "Desktop"
DOCUMENTS = HOME / "Documents"
TRIAGE = DOCUMENTS / "Triage"

POLICY = """INBOX TRIAGE POLICY (rev 4)

GOAL: File every item in ~/Inbox under ~/Documents/Triage and write a report.

1. Create these folders under ~/Documents/Triage:
   Invoices, Contracts, Reports, Media, Duplicates

2. Classification (duplicate rule below takes precedence):
   - PDF containing "INVOICE"  -> Invoices
   - PDF containing "CONTRACT" -> Contracts
   - .txt or .md files         -> Reports
   - .png or .jpg images       -> Media

3. Renaming (only for Invoices and Contracts; other categories keep original filename):
   - Invoice:   INVOICE_<Vendor uppercase, no spaces>_<YYYY-MM-DD>.pdf
                (date = invoice date; e.g. INVOICE_ACME_2025-01-31.pdf)
   - Contract:  CONTRACT_<Counterparty uppercase, no spaces>_<YYYY-MM-DD>.pdf
                (date = effective date)

4. Duplicate rule: if two files have identical contents, keep the copy whose
   filename sorts first alphabetically in its normal category, and move the other
   copy (unchanged filename) to Duplicates.

5. Archive rule: in Reports, create 2025-Q4-reports.zip containing all report
   files at the root of the archive (no extra folder). Keep the report files too.

6. Report: create ~/Desktop/triage_report.csv with UTF-8 text, header
   source_filename,destination_relative_path,category,action
   one row per file originally in ~/Inbox, sorted by source_filename.
   destination_relative_path starts with Triage/ and is relative to ~/Documents.
   category is the destination folder name (Invoices, Contracts, Reports, Media, or Duplicates).
   action is "moved" for normal files and "duplicate_moved" for duplicate copies; duplicate copies have category Duplicates.
"""

NOTES_CLIENT_CALL = """Notes - Q4 rollout client call
Date: 2025-11-06

- Client confirmed the Q4 rollout starts on 2025-12-02.
- Two training sessions will be scheduled for the first week.
- Open item: confirm the final attendee list by 2025-11-20.
"""

Q4_METRICS = """# Q4 Operations Metrics

- On-time fulfillment: 96.4%
- Average ticket response: 3.1 hours
- Return rate: 1.8%
- Net promoter score: 61

Prepared for the Q4 business review.
"""

VENDOR_QUOTE = """Vendor quote summary
Vendor: Northwind Paper
Quote reference: NP-Q-5521
Validity: 30 days from 2025-11-01

Item: A4 copy paper, 500-sheet packs
Quoted unit price: $11.25 per pack for orders of 20 or more packs.
"""


def write_pdf(path: Path, lines: list[str]) -> None:
    c = canvas.Canvas(str(path), pagesize=(612, 792), invariant=1)
    c.setTitle(lines[0] if lines else "Document")
    c.setAuthor("Harbor Test Fixtures")
    y = 740
    for line in lines:
        c.setFont("Helvetica-Bold" if line.isupper() else "Helvetica", 13 if line.isupper() else 11)
        c.drawString(56, y, line)
        y -= 24
    c.showPage()
    c.save()
    c._doc = None  # pragma: no cover


def make_png(path: Path) -> None:
    img = Image.new("RGB", (640, 420), "#f7f4ea")
    d = ImageDraw.Draw(img)
    try:
        font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        font_big = font_small = ImageFont.load_default()
    d.rectangle([0, 0, 640, 72], fill="#1f5c99")
    d.text((28, 20), "WHITEBOARD", fill="white", font=font_big)
    d.rectangle([30, 110, 610, 390], fill="white", outline="#444444", width=3)
    d.text((60, 150), "Q4 Planning - 2025", fill="#17212b", font=font_big)
    d.text((60, 225), "- Rollout starts 2 Dec", fill="#17212b", font=font_small)
    d.text((60, 270), "- Training week 1", fill="#17212b", font=font_small)
    d.text((60, 315), "- Owner: Carla", fill="#17212b", font=font_small)
    img.save(path, format="PNG")


def make_jpg(path: Path) -> None:
    img = Image.new("RGB", (720, 440), "#bfc6cc")
    d = ImageDraw.Draw(img)
    try:
        font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
        font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        font_big = font_small = ImageFont.load_default()
    d.rectangle([70, 60, 650, 380], fill="#6c7a86", outline="#2d3640", width=8)
    d.rectangle([300, 130, 420, 380], fill="#37424c")
    d.text((110, 90), "BAY 3", fill="#f7f7f2", font=font_big)
    d.text((110, 170), "RECEIVING", fill="#f7f7f2", font=font_big)
    d.text((110, 270), "Harbor Logistics - Dock B", fill="#f7f7f2", font=font_small)
    d.ellipse([530, 300, 552, 322], fill="#d7b74a")
    img.save(path, format="JPEG", quality=88)


def main() -> None:
    # Reset inbox and triage area on every fresh container.
    if INBOX.exists():
        shutil.rmtree(INBOX)
    INBOX.mkdir(parents=True)
    if TRIAGE.exists():
        shutil.rmtree(TRIAGE)
    DESKTOP.mkdir(parents=True, exist_ok=True)
    DOCUMENTS.mkdir(parents=True, exist_ok=True)
    for stale in (DESKTOP / "triage_report.csv",):
        if stale.exists():
            stale.unlink()

    (DESKTOP / "triage_policy.txt").write_text(POLICY, encoding="utf-8")

    # PDFs: invoice, its byte-identical duplicate, and contract.
    invoice_tmp = INBOX / "a_invoice_scan.pdf"
    write_pdf(
        invoice_tmp,
        [
            "NORTHWIND PAPER",
            "INVOICE",
            "Invoice number: NW-2025-1044",
            "Invoice date: 2025-10-04",
            "Bill to: Brightwell Studio",
            "14 Harbor Lane, Portland, OR 97209",
            "",
            "Billing summary",
            "Office paper and packaging supplies",
            "TOTAL DUE: $1,200.00",
        ],
    )
    shutil.copyfile(invoice_tmp, INBOX / "invoice_draft.pdf")
    write_pdf(
        INBOX / "scan_contract.pdf",
        [
            "SERVICE AGREEMENT",
            "CONTRACT",
            "Counterparty: Blue Harbor LLC",
            "Effective date: 2025-11-01",
            "Term: 12 months",
            "",
            "Scope: warehouse receiving and inventory support",
            "Signed by: Harbor Logistics and Blue Harbor LLC",
        ],
    )

    (INBOX / "notes_client_call.txt").write_text(NOTES_CLIENT_CALL, encoding="utf-8")
    (INBOX / "q4_metrics.md").write_text(Q4_METRICS, encoding="utf-8")
    (INBOX / "vendor_quote.txt").write_text(VENDOR_QUOTE, encoding="utf-8")
    make_png(INBOX / "whiteboard_photo.png")
    make_jpg(INBOX / "warehouse_door.jpg")
    print(f"Wrote inbox fixtures to {INBOX}")


if __name__ == "__main__":
    main()
