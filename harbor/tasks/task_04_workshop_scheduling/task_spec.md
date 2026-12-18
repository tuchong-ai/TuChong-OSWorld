# Task 04 — Workshop Scheduling (Cross-Timezone Constraints)

## Goal

Schedule the 90-minute **Q1 Launch Readiness Workshop** for the four leads during 9–13 February 2026 in the local ScheduleHub app.

## Unique solution

- Working-hour UTC intersection: 14:00–16:00 UTC.
- Mon blocked (Amara/Priya), Tue blocked (Ben), Wed blocked (Carla offsite), Thu blocked (Priya).
- Friday: Amara hard stop 15:30 UTC makes 14:00–15:30 UTC the only valid 90-minute slot.
- Room: capacity >= 5, whiteboard + video conferencing, free after removing `HOLD-900` → **Atlas**.
- Final event: `Q1 Launch Readiness Workshop`, `2026-02-13`, `14:00`–`15:30`, `Atlas`, attendees Amara/Ben/Carla/Priya, video `https://meet.harbor.test/q1-launch`.
- Delete `HOLD-900`; generate four `Sent` invitations; keep all other events/people/rooms/messages unchanged.

## Environment and process guard

- Shared v3 Debian bookworm desktop base + Chromium; local stdlib ScheduleHub app; root-only state.
- Chromium runs under the same Landlock + seccomp exec / origin-restricted profile as task_03; input date is normalized to `YYYY-MM-DD` in the app; verifier tolerates equivalent non-padded dates (`2026-2-13`).

## Verifier

`tests/verify.py` returns 26 fixed checks: unchanged people/rooms/messages/existing events, hold removed, event count and exact new-event fields, four invitations (event/person/email/status), and no collateral changes. Reward 1.0 iff all checks pass.
