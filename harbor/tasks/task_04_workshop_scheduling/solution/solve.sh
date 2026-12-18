#!/bin/bash
# Oracle reference solution for task_04. It drives the same app endpoints as the
# browser UI; only for environment/verifier validation, not GUI evidence.
set -euo pipefail

python3 - <<'PY'
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8000"


def post(path: str, data: list[tuple[str, str]]) -> str:
    encoded = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=encoded, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = resp.read().decode("utf-8", "replace")
        print(path, resp.status, resp.geturl())
        return body


# Release the room hold first.
post("/event/delete", [("event_id", "HOLD-900")])
# Book the unique feasible slot (Friday 14:00-15:30 UTC in Atlas) for all four leads.
post(
    "/book",
    [
        ("title", "Q1 Launch Readiness Workshop"),
        ("date", "2026-02-13"),
        ("start", "14:00"),
        ("duration", "90"),
        ("room", "Atlas"),
        ("attendees", "amara"),
        ("attendees", "ben"),
        ("attendees", "carla"),
        ("attendees", "priya"),
        ("video_link", "https://meet.harbor.test/q1-launch"),
    ],
)
print("ScheduleHub oracle solution complete.")
PY
