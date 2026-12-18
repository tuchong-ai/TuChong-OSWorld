# Task 05 — Desktop Inbox Triage and Archive (v3.0.0)

Harbor-native OSWorld task; Thunar + Mousepad + Xpdf + Ristretto + File Roller with a strict GUI-only constraint.

- Image: `osw-v3-task_05:latest`
- Process guard: no LibreOffice, no real Chromium, no terminal; all GUI apps run under Landlock + ptrace/seccomp exec guard (no shell/interpreter or direct dynamic-loader execution, no TCP); native compiled File Roller `.tap` helper + archive dispatcher with split `desktop-t05`/`archive-t05` profiles; XFCE starts xfwm4 only.
- Verifier: 21 checks, `tests/verify.py` + golden fixtures, exact file tree, byte/content equality, zip and CSV checks.
- OSWorld-native JSON: `osworld/evaluation_examples/examples/os/task_05.json`.
- Oracle: `harbor run -p harbor/tasks/task_05_inbox_triage -a oracle`; NOP: `-a nop`.
