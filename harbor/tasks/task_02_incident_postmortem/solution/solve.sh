#!/bin/bash
# Oracle reference solution for task_02. Fills the DOCX template programmatically
# and exports PDF with LibreOffice headless. Not GUI evidence.
set -euo pipefail

python3 - <<'PY'
from pathlib import Path
from docx import Document

base = Path("/home/oai/Documents/Incident_Review")
template = base / "template.docx"
out = base / "Postmortem_INC-2291.docx"

mapping = {
    "{{INCIDENT_ID}}": "INC-2291",
    "{{SHORT_TITLE}}": "Checkout API Outage",
    "{{EXECUTIVE_SUMMARY}}": (
        "On 3 November 2025, incident INC-2291 caused 1,840 failed checkouts across the EU and US "
        "when the checkout API error rate crossed 18%. A bad configuration change in release cfg-4417 "
        "set retry_timeout_ms to 50; Daniel Okafor rolled the release back and Priya Nair confirmed "
        "recovery. The incident lasted 28 minutes and was declared resolved at 09:10 UTC."
    ),
    "{{SEVERITY}}": "1",
    "{{DURATION}}": "28 minutes",
    "{{FAILED_CHECKOUTS}}": "1,840",
    "{{ESTIMATED_IMPACT}}": "EUR 46,000",
    "{{TIME_1}}": "08:42",
    "{{EVENT_1}}": "Opened incident INC-2291 after the checkout API error rate crossed 18%",
    "{{OWNER_1}}": "Priya Nair",
    "{{TIME_2}}": "08:53",
    "{{EVENT_2}}": "Identified the root cause: configuration release cfg-4417 set retry_timeout_ms to 50",
    "{{OWNER_2}}": "Daniel Okafor",
    "{{TIME_3}}": "08:58",
    "{{EVENT_3}}": "Rolled back release cfg-4417",
    "{{OWNER_3}}": "Daniel Okafor",
    "{{TIME_4}}": "09:07",
    "{{EVENT_4}}": "Reported customer impact: 1,840 failed checkouts and about EUR 46,000 in delayed orders",
    "{{OWNER_4}}": "Lena Fischer",
    "{{TIME_5}}": "09:10",
    "{{EVENT_5}}": "Declared the incident resolved",
    "{{OWNER_5}}": "Priya Nair",
    "{{ROOT_CAUSE_CATEGORY}}": "Configuration change",
    "{{ROOT_CAUSE_EXPLANATION}}": (
        "Release cfg-4417 changed retry_timeout_ms to 50 in the payment-service configuration, "
        "causing checkout API calls to fail until the release was rolled back."
    ),
    "{{ACTION_TYPE_1}}": "Prevent recurrence",
    "{{ACTION_1}}": "Add a change-freeze guard for payment-service config",
    "{{ACTION_OWNER_1}}": "Daniel Okafor",
    "{{DUE_DATE_1}}": "2025-11-14",
    "{{ACTION_TYPE_2}}": "Detect earlier",
    "{{ACTION_2}}": "Add a webhook retry-rate alert at 800/min",
    "{{ACTION_OWNER_2}}": "Priya Nair",
    "{{DUE_DATE_2}}": "2025-11-12",
    "{{ACTION_TYPE_3}}": "Improve response",
    "{{ACTION_3}}": "Update the customer status-page macro for checkout outages",
    "{{ACTION_OWNER_3}}": "Lena Fischer",
    "{{DUE_DATE_3}}": "2025-11-17",
}

doc = Document(str(template))
for p in doc.paragraphs:
    text = p.text
    new = text
    for k, v in mapping.items():
        new = new.replace(k, v)
    if new != text:
        if p.runs:
            p.runs[0].text = new
            for run in p.runs[1:]:
                run.text = ""
        else:
            p.add_run(new)
doc.save(out)
print(f"Wrote {out}")
PY

mkdir -p /tmp/oracle_lo
libreoffice --headless -env:UserInstallation=file:///tmp/oracle_lo --convert-to pdf \
  --outdir /home/oai/Documents/Incident_Review /home/oai/Documents/Incident_Review/Postmortem_INC-2291.docx
ls -l /home/oai/Documents/Incident_Review/Postmortem_INC-2291.pdf
