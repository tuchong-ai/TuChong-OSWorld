# Task 02 — Incident Postmortem Finalization (v3.0.0)

Harbor-native OSWorld task; Mousepad + LibreOffice Writer policy-based document authoring.

- Image: `osw-v3-task_02:latest`
- Process guard: Landlock + ptrace/seccomp exec guard (loader exec denied), TCP deny + LibreOffice macro execution disabled; no terminal/browser.
- Verifier: 70 checks, `tests/verify.py`, semantic action-content/owner/due/type checks, distractor exclusion, short-title requirement, closing-line tolerance.
- OSWorld-native JSON: `osworld/evaluation_examples/examples/libreoffice_writer/task_02.json`.
- Oracle: `harbor run -p harbor/tasks/task_02_incident_postmortem -a oracle`; NOP: `-a nop`.
