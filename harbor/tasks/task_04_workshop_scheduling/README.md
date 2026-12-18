# Task 04 — Workshop Scheduling (v3.0.0)

Harbor-native OSWorld task; Chromium + local ScheduleHub multi-constraint scheduling app.

- Image: `osw-v3-task_04:latest`
- Process guard: same restricted Chromium profile as task_03.
- Verifier: 26 checks, `tests/verify.py`; exact event/invitation/collateral checks; dates normalized in app and verifier.
- OSWorld-native JSON: `osworld/evaluation_examples/examples/chrome/task_04.json`.
- Oracle: `harbor run -p harbor/tasks/task_04_workshop_scheduling -a oracle`; NOP: `-a nop`.
