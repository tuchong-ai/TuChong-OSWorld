# Task 01 — Vendor Ledger Reconciliation (v3.0.0)

Harbor-native OSWorld task; LibreOffice Calc multi-currency reconciliation.

- Image: `osw-v3-task_01:latest` (built from `environment/Dockerfile` on `osworld-v3-base:1.0.0`)
- Apps: LibreOffice Calc only; no browser/terminal.
- Process guard: Landlock + ptrace/seccomp exec guard (loader exec denied), TCP deny + LibreOffice macro execution disabled.
- Verifier: 87 checks, `tests/verify.py`, separate verifier container (`openpyxl==3.1.5`, `pypdf==5.1.0`).
- OSWorld-native JSON: `osworld/evaluation_examples/examples/libreoffice_calc/task_01.json`.
- Oracle: `harbor run -p harbor/tasks/task_01_vendor_reconciliation -a oracle`; NOP: `-a nop`.
