# Task 03 — HarborOps Order Exception Resolution (v3.0.0)

Harbor-native OSWorld task; Chromium + local HarborOps ERP app.

- Image: `osw-v3-task_03:latest`
- Process guard: Chromium runs as `oai` under Landlock + ptrace/seccomp exec guard (connect only to port 8000; no shell/python/loader); remote-debugging port removed; no terminal/LibreOffice.
- Verifier: 48 checks, `tests/verify.py`; exact state + collateral invariants + semantic email negation/amount association + credit reason.
- OSWorld-native JSON: `osworld/evaluation_examples/examples/chrome/task_03.json`.
- Oracle: `harbor run -p harbor/tasks/task_03_order_exceptions -a oracle`; NOP: `-a nop`.
