#!/usr/bin/env python3
"""Deterministic initial state for task_02 (incident postmortem)."""

from __future__ import annotations

import os
from pathlib import Path

from docx import Document

WORKDIR = Path(os.environ.get("INCIDENT_WORKDIR", "/home/oai/Documents/Incident_Review"))

RAW_NOTES = """INCIDENT LOG - pasted notes for INC-2291 (Mon 2025-11-03, all times UTC)

08:42 UTC - Priya Nair opened incident INC-2291 after the checkout API error rate crossed 18%.
08:47 UTC - Priya Nair acknowledged the webhook retry alert spiking to 2,400 retries per minute.
08:53 UTC - Daniel Okafor identified the root cause: a bad configuration change in release cfg-4417 set retry_timeout_ms to 50.
08:58 UTC - Daniel Okafor rolled back release cfg-4417.
09:04 UTC - Priya Nair confirmed the checkout error rate fell below 1%.
09:07 UTC - Lena Fischer reported customer impact: 1,840 failed checkouts across the EU and US, with approximately EUR 46,000 in delayed orders.
09:10 UTC - Priya Nair declared the incident resolved.

Agreed follow-ups (from the review meeting):
- Daniel Okafor - Add a change-freeze guard for payment-service config - due 2025-11-14
- Priya Nair - Add a webhook retry-rate alert at 800/min - due 2025-11-12
- Lena Fischer - Update the customer status-page macro for checkout outages - due 2025-11-17

Other suggestion mentioned in chat but NOT agreed in the review:
- Samir Patel - Replace the payment provider - target 2025-12-01
"""

POLICY = """POSTMORTEM POLICY EXCERPT

Severity:
- Severity 1 if ANY of: customer-facing outage longer than 30 minutes; more than 1,000 failed transactions; estimated revenue impact above EUR 25,000.
- Otherwise Severity 2 or Severity 3.

Root cause category (choose exactly one):
Configuration change, Third-party outage, Capacity, Code defect, Security.

Timeline:
- List exactly five key milestones in UTC: incident opened, root cause identified, rollback completed, customer impact reported, and incident resolved.

Action items for Severity 1:
- Use only the follow-ups agreed in the review meeting; do not include unagreed suggestions.
- Exactly three actions, each owned by an incident participant and due no later than 10 business days after the incident date.
- Classify each action as one of:
  * Prevent recurrence - deployment guards, validation, or change controls that stop the same failure recurring.
  * Detect earlier - new or improved monitoring or alerting.
  * Improve response - customer communication or incident-handling improvements.
"""


def build_template(path: Path) -> None:
    doc = Document()
    doc.add_heading("Incident Postmortem: {{INCIDENT_ID}} - {{SHORT_TITLE}}", level=0)
    doc.add_heading("1. Executive Summary", level=1)
    doc.add_paragraph("{{EXECUTIVE_SUMMARY}}")

    doc.add_heading("2. Severity and Impact", level=1)
    doc.add_paragraph("Severity: {{SEVERITY}}")
    doc.add_paragraph("Duration: {{DURATION}}")
    doc.add_paragraph("Failed checkouts: {{FAILED_CHECKOUTS}}")
    doc.add_paragraph("Estimated impact: {{ESTIMATED_IMPACT}}")

    doc.add_heading("3. Timeline (UTC)", level=1)
    for i in range(1, 6):
        doc.add_paragraph(f"{{{{TIME_{i}}}}} - {{{{EVENT_{i}}}}} - {{{{OWNER_{i}}}}}", style="List Bullet")

    doc.add_heading("4. Root Cause", level=1)
    doc.add_paragraph("Category: {{ROOT_CAUSE_CATEGORY}}")
    doc.add_paragraph("{{ROOT_CAUSE_EXPLANATION}}")

    doc.add_heading("5. Action Items", level=1)
    for i in range(1, 4):
        doc.add_paragraph(
            f"{{{{ACTION_TYPE_{i}}}}} - {{{{ACTION_{i}}}}} - Owner: {{{{ACTION_OWNER_{i}}}}} - Due: {{{{DUE_DATE_{i}}}}}",
            style="List Bullet",
        )
    doc.save(path)


def main() -> None:
    WORKDIR.mkdir(parents=True, exist_ok=True)
    for name in ("Postmortem_INC-2291.docx", "Postmortem_INC-2291.pdf"):
        p = WORKDIR / name
        if p.exists():
            p.unlink()
    (WORKDIR / "raw_notes.txt").write_text(RAW_NOTES, encoding="utf-8")
    (WORKDIR / "policy_excerpt.txt").write_text(POLICY, encoding="utf-8")
    build_template(WORKDIR / "template.docx")
    print(f"Wrote fixtures to {WORKDIR}")


if __name__ == "__main__":
    main()
