#!/usr/bin/env python3
"""Independent verifier for task_04 (ScheduleHub workshop scheduling)."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any

ARTIFACT_ROOT = Path(os.environ.get("ARTIFACT_ROOT", "/"))
VERIFIER_DIR = Path(os.environ.get("VERIFIER_DIR", "/logs/verifier"))
STATE_PATH = ARTIFACT_ROOT / "var/lib/schedulehub/state.json"

EXPECTED_FILE = Path(__file__).resolve().parent / "expected.json"
EXPECTED = json.loads(EXPECTED_FILE.read_text(encoding="utf-8"))
PEOPLE = EXPECTED["people"]
ROOMS = EXPECTED["rooms"]
EXISTING_EVENTS = EXPECTED["existing_events"]
MESSAGES = EXPECTED["messages"]
EXPECTED_TITLE = EXPECTED["expected_title"]
EXPECTED_DATE = EXPECTED["expected_date"]
EXPECTED_START = EXPECTED["expected_start"]
EXPECTED_END = EXPECTED["expected_end"]
EXPECTED_ROOM = EXPECTED["expected_room"]
EXPECTED_ATTENDEES = set(EXPECTED["expected_attendees"])
EXPECTED_VIDEO = EXPECTED["expected_video"]
EXPECTED_DURATION = EXPECTED["expected_duration_minutes"]
EXPECTED_ATTENDEE_COUNT = EXPECTED["expected_attendee_count"]
EXPECTED_INVITATION_STATUS = EXPECTED["expected_invitation_status"]

EXPECTED_CHECK_NAMES = [
    "state_file_valid_json",
    "people_unchanged",
    "rooms_unchanged",
    "messages_unchanged",
    "hold_removed",
    *[f"existing_{exp['id']}_unchanged" for exp in EXISTING_EVENTS],
    "event_count_7",
    "exactly_one_new_event",
    "event_title",
    "event_date",
    "event_start",
    "event_end",
    "event_duration_90",
    "event_room",
    "event_all_four_attendees",
    "event_video_link",
    "invitations_exactly_4",
    "invitations_event_match",
    "invitations_all_people",
    "invitations_emails",
    "invitations_sent_status",
]

INVARIANT_CHECKS = {
    "state_file_valid_json",
    "people_unchanged",
    "rooms_unchanged",
    "messages_unchanged",
    *[f"existing_{exp['id']}_unchanged" for exp in EXISTING_EVENTS],
    "event_count_7",
}


def finalize_checks(checks: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], float, int, int]:
    by_name = {c["name"]: c for c in checks}
    final: list[dict[str, Any]] = []
    for name in EXPECTED_CHECK_NAMES:
        raw = by_name.get(name)
        if raw is None:
            c = {"name": name, "passed": False, "detail": "not evaluated (missing artifact or section)"}
        else:
            c = {"name": name, "passed": bool(raw.get("passed")), "detail": raw.get("detail", "")}
        if name in INVARIANT_CHECKS:
            c["weight"] = 0
            c["invariant"] = True
        else:
            c["weight"] = 1
        final.append(c)
    goal = [c for c in final if c["weight"] == 1]
    goal_passed = sum(1 for c in goal if c["passed"])
    goal_total = len(goal)
    partial = round(goal_passed / goal_total, 4) if goal_total else 0.0
    return final, partial, goal_passed, goal_total


def norm_date(value: Any) -> str | None:
    text = str(value or "").strip()
    try:
        return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def main() -> None:
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    state = None
    state_valid = False
    if not STATE_PATH.is_file():
        add("state_file_valid_json", False, f"missing artifact: {STATE_PATH}")
    else:
        try:
            state = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            state_valid = isinstance(state, dict)
            add("state_file_valid_json", state_valid, f"loaded {STATE_PATH}")
        except Exception as exc:  # noqa: BLE001
            add("state_file_valid_json", False, f"invalid JSON: {exc}")
    if not isinstance(state, dict):
        state = {}

    add("people_unchanged", state.get("people") == PEOPLE, "people directory must be unchanged")
    add("rooms_unchanged", state.get("rooms") == ROOMS, "rooms and equipment must be unchanged")
    add("messages_unchanged", state.get("messages") == MESSAGES, "messages must be unchanged")

    events = state.get("events") if isinstance(state.get("events"), list) else []
    by_id = {e.get("id"): e for e in events if isinstance(e, dict)}
    add("hold_removed", state_valid and "HOLD-900" not in by_id and not any(str(e.get("title", "")).upper().startswith("HOLD") for e in events if isinstance(e, dict)), "temporary hold must be deleted")
    for exp in EXISTING_EVENTS:
        add(f"existing_{exp['id']}_unchanged", by_id.get(exp["id"]) == exp, f"actual={by_id.get(exp['id'])!r}")
    add("event_count_7", len(events) == 7, f"count={len(events)} ids={sorted(str(e.get('id')) for e in events if isinstance(e, dict))}")

    new_events = [e for e in events if isinstance(e, dict) and str(e.get("id", "")).startswith("EVT-") and e.get("id") not in {x["id"] for x in EXISTING_EVENTS}]
    add("exactly_one_new_event", len(new_events) == 1, f"count={len(new_events)}")
    ev = new_events[0] if len(new_events) == 1 else {}
    add("event_title", str(ev.get("title", "")).strip() == EXPECTED_TITLE, f"title={ev.get('title')!r}")
    add("event_date", norm_date(ev.get("date")) == EXPECTED_DATE, f"date={ev.get('date')!r}")
    add("event_start", ev.get("start") == EXPECTED_START, f"start={ev.get('start')!r}")
    add("event_end", ev.get("end") == EXPECTED_END, f"end={ev.get('end')!r}")
    add("event_duration_90", ev.get("duration_minutes") == EXPECTED_DURATION, f"duration={ev.get('duration_minutes')!r}")
    add("event_room", ev.get("room") == EXPECTED_ROOM, f"room={ev.get('room')!r}")
    attendees = ev.get("attendees") if isinstance(ev.get("attendees"), list) else []
    add("event_all_four_attendees", set(attendees) == EXPECTED_ATTENDEES and len(attendees) == EXPECTED_ATTENDEE_COUNT, f"attendees={attendees!r}")
    add("event_video_link", ev.get("video_link") == EXPECTED_VIDEO, f"video_link={ev.get('video_link')!r}")

    invitations = state.get("invitations") if isinstance(state.get("invitations"), list) else []
    add("invitations_exactly_4", len(invitations) == EXPECTED_ATTENDEE_COUNT, f"count={len(invitations)}")
    new_id = ev.get("id")
    invs = [i for i in invitations if isinstance(i, dict) and i.get("event_id") == new_id]
    add("invitations_event_match", len(invs) == EXPECTED_ATTENDEE_COUNT, f"matching={len(invs)}")
    add("invitations_all_people", {i.get("person_id") for i in invs} == EXPECTED_ATTENDEES and len(invs) == EXPECTED_ATTENDEE_COUNT, f"people={[i.get('person_id') for i in invs]}")
    expected_emails = {pid: PEOPLE[pid]["email"] for pid in EXPECTED_ATTENDEES}
    add("invitations_emails", len(invs) == EXPECTED_ATTENDEE_COUNT and all(i.get("email") == expected_emails.get(i.get("person_id")) for i in invs), f"emails={[i.get('email') for i in invs]}")
    add("invitations_sent_status", len(invs) == EXPECTED_ATTENDEE_COUNT and all(i.get("status") == EXPECTED_INVITATION_STATUS for i in invs), f"statuses={[i.get('status') for i in invs]}")

    checks, partial_score, goal_passed, goal_total = finalize_checks(checks)
    passed = sum(1 for c in checks if c["passed"])
    total = len(checks)
    reward = 1.0 if passed == total else 0.0

    VERIFIER_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "reward": reward,
        "checks_passed": passed,
        "checks_total": total,
        "partial_score": partial_score,
        "goal_checks_passed": goal_passed,
        "goal_checks_total": goal_total,
    }
    result = {**summary, "checks": checks}
    (VERIFIER_DIR / "reward.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (VERIFIER_DIR / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        VERIFIER_DIR.mkdir(parents=True, exist_ok=True)
        (VERIFIER_DIR / "reward.json").write_text(json.dumps({"reward": 0.0}), encoding="utf-8")
        (VERIFIER_DIR / "checks.json").write_text(json.dumps({"reward": 0.0, "error": f"{type(exc).__name__}: {exc}"}, indent=2), encoding="utf-8")
        print(f"verifier error: {type(exc).__name__}: {exc}")
