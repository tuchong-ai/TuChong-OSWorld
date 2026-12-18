#!/usr/bin/env python3
"""Deterministic initial state for task_04 (ScheduleHub)."""

from __future__ import annotations

import json
import os
from pathlib import Path

STATE_PATH = Path(os.environ.get("SCHEDULEHUB_STATE", "/var/lib/schedulehub/state.json"))


def build_state() -> dict:
    return {
        "people": {
            "amara": {
                "name": "Amara Okafor",
                "email": "amara.okafor@example.com",
                "city": "Berlin",
                "utc_offset": "UTC+1",
                "work_local": "09:00-17:00",
            },
            "ben": {
                "name": "Ben Sato",
                "email": "ben.sato@example.com",
                "city": "New York",
                "utc_offset": "UTC-5",
                "work_local": "09:00-17:00",
            },
            "carla": {
                "name": "Carla Mendes",
                "email": "carla.mendes@example.com",
                "city": "Sao Paulo",
                "utc_offset": "UTC-3",
                "work_local": "09:00-17:00",
            },
            "priya": {
                "name": "Priya Nair",
                "email": "priya.nair@example.com",
                "city": "London",
                "utc_offset": "UTC+0",
                "work_local": "09:00-17:00",
            },
        },
        "rooms": {
            "Atlas": {"capacity": 10, "equipment": ["Video conferencing", "Whiteboard"]},
            "Mariner": {"capacity": 6, "equipment": ["Video conferencing", "Whiteboard"]},
            "Beacon": {"capacity": 12, "equipment": ["Projector", "Whiteboard"]},
            "Cove": {"capacity": 4, "equipment": ["Video conferencing", "Whiteboard"]},
        },
        "events": [
            {"id": "EVT-101", "title": "Quarterly planning", "date": "2026-02-09", "start": "14:00", "end": "15:30", "duration_minutes": 90, "room": "", "attendees": ["amara"], "video_link": ""},
            {"id": "EVT-102", "title": "Budget review", "date": "2026-02-09", "start": "14:30", "end": "16:00", "duration_minutes": 90, "room": "", "attendees": ["priya"], "video_link": ""},
            {"id": "EVT-103", "title": "Sales standup", "date": "2026-02-10", "start": "14:00", "end": "15:00", "duration_minutes": 60, "room": "", "attendees": ["ben"], "video_link": ""},
            {"id": "EVT-104", "title": "Customer offsite", "date": "2026-02-11", "start": "12:00", "end": "20:00", "duration_minutes": 480, "room": "", "attendees": ["carla"], "video_link": ""},
            {"id": "EVT-105", "title": "Audit committee", "date": "2026-02-12", "start": "14:00", "end": "15:30", "duration_minutes": 90, "room": "", "attendees": ["priya"], "video_link": ""},
            {"id": "EVT-106", "title": "Vendor review", "date": "2026-02-13", "start": "13:30", "end": "15:00", "duration_minutes": 90, "room": "Mariner", "attendees": [], "video_link": ""},
            {"id": "HOLD-900", "title": "HOLD - Q1 Launch Readiness Workshop", "date": "2026-02-13", "start": "14:00", "end": "15:30", "duration_minutes": 90, "room": "Atlas", "attendees": [], "video_link": "", "kind": "hold"},
        ],
        "messages": [
            {
                "id": "MSG-201",
                "from": "Amara Okafor",
                "subject": "Friday hard stop",
                "body": "On Fridays I have a hard stop at 15:30 UTC, so any meeting I attend must end by then.",
            },
            {
                "id": "MSG-202",
                "from": "Ops Team",
                "subject": "Workshop room and link",
                "body": "For the Q1 Launch Readiness Workshop, book a room that holds 5 people and has both a whiteboard and video conferencing. Include the video link https://meet.harbor.test/q1-launch in the calendar entry.",
            },
            {
                "id": "MSG-203",
                "from": "Ben Sato",
                "subject": "My working hours",
                "body": "I am in New York (UTC-5) and work 09:00-17:00 local time. I cannot start before 14:00 UTC.",
            },
            {
                "id": "MSG-204",
                "from": "Carla Mendes",
                "subject": "Wednesday offsite",
                "body": "I will be at the customer offsite all day Wednesday, so please do not schedule the workshop then.",
            },
        ],
        "invitations": [],
    }


def main() -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(build_state(), indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {STATE_PATH}")


if __name__ == "__main__":
    main()
