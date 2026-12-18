#!/usr/bin/env python3
"""ScheduleHub: local scheduling web app for task_04 (stdlib only)."""

from __future__ import annotations

import html
import json
import os
import re
import threading
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

STATE_PATH = os.environ.get("SCHEDULEHUB_STATE", "/var/lib/schedulehub/state.json")
HOST = "0.0.0.0"
PORT = 8000
_lock = threading.Lock()
WEEK_DATES = ["2026-02-09", "2026-02-10", "2026-02-11", "2026-02-12", "2026-02-13"]


def esc(value: object) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def load_state() -> dict:
    with _lock:
        with open(STATE_PATH, encoding="utf-8") as fh:
            return json.load(fh)


def save_state(state: dict) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    tmp = STATE_PATH + ".tmp"
    with _lock:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2, sort_keys=True)
        os.replace(tmp, STATE_PATH)


CSS = """
:root { --ink:#17212b; --muted:#5b6773; --line:#d8dee6; --brand:#23608f; --bg:#f4f6f9; }
* { box-sizing:border-box; }
body { margin:0; font-family:"DejaVu Sans",Arial,sans-serif; color:var(--ink); background:var(--bg); font-size:15px; }
header { background:#14385c; color:#fff; padding:12px 26px; display:flex; align-items:center; gap:26px; }
header h1 { margin:0; font-size:22px; }
nav a { color:#dbe9ff; margin-right:18px; font-size:16px; text-decoration:none; }
nav a:hover { text-decoration:underline; }
main { max-width:1200px; margin:20px auto; padding:0 20px 40px; }
.card { background:#fff; border:1px solid var(--line); border-radius:8px; padding:18px 22px; margin-bottom:16px; }
h2 { margin:0 0 12px; font-size:23px; } h3 { margin:0 0 10px; font-size:18px; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th,td { text-align:left; padding:8px 8px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.4px; }
a { color:var(--brand); text-decoration:none; font-weight:bold; } a:hover { text-decoration:underline; }
.pill { display:inline-block; padding:2px 9px; border-radius:11px; font-size:12px; background:#e8eef7; color:#24476f; font-weight:bold; }
.pill.hold { background:#fff1d6; color:#8a5200; }
.grid2 { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
label.lbl { display:block; font-size:13px; font-weight:bold; color:#33414f; margin:11px 0 4px; }
input[type=text],textarea { width:100%; font-size:15px; padding:8px 10px; border:1px solid #9aa8b8; border-radius:5px; font-family:inherit; }
textarea { min-height:80px; }
.radio-row { display:flex; flex-wrap:wrap; gap:9px; }
.radio-row label { display:flex; align-items:center; gap:7px; border:1px solid var(--line); border-radius:6px; padding:7px 10px; cursor:pointer; font-size:14px; }
button { margin-top:12px; background:var(--brand); color:#fff; border:0; border-radius:6px; padding:9px 18px; font-size:15px; font-weight:bold; cursor:pointer; }
button.danger { background:#a33a3a; padding:4px 10px; font-size:12px; margin:0; }
button:hover { filter:brightness(.93); }
.notice { background:#e6f3e8; border:1px solid #9cc7a2; padding:9px 12px; border-radius:6px; margin-bottom:12px; }
.error { background:#fbe9e9; border:1px solid #d9a3a3; padding:9px 12px; border-radius:6px; margin-bottom:12px; color:#7d2020; }
.muted { color:var(--muted); } .small { font-size:13px; }
.note-box { background:#f7f9fc; border-left:4px solid var(--brand); padding:9px 13px; margin:8px 0; }
.day { margin-bottom:14px; }
"""

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{css}</style></head><body><header><h1>ScheduleHub</h1><nav>
<a href="/">Calendar</a><a href="/people">People</a><a href="/rooms">Rooms</a><a href="/messages">Messages</a>
<a href="/book">Book event</a></nav></header><main>{body}</main></body></html>"""


def page(title: str, body: str) -> str:
    return PAGE.format(title=esc(title), css=CSS, body=body)


def fmt_date(d: str) -> str:
    dt = datetime.strptime(d, "%Y-%m-%d").date()
    return dt.strftime("%a %d %b %Y")


def attendee_names(state: dict, ids: list[str]) -> str:
    return ", ".join(state["people"].get(i, {}).get("name", i) for i in ids) or "—"


def render_calendar(state: dict, notice: str = "", error: str = "") -> str:
    notice_html = f"<div class='notice'>{esc(notice)}</div>" if notice else ""
    error_html = f"<div class='error'>{esc(error)}</div>" if error else ""
    days_html = []
    events = sorted(state.get("events", []), key=lambda e: (e["date"], e["start"]))
    for d in WEEK_DATES:
        rows = []
        for e in events:
            if e["date"] != d:
                continue
            is_hold = e.get("kind") == "hold" or e["id"].startswith("HOLD")
            pill = " <span class='pill hold'>Tentative hold</span>" if is_hold else ""
            room = e.get("room") or "—"
            rows.append(
                f"<tr><td>{esc(e['start'])}–{esc(e['end'])}</td><td>{esc(e['title'])}{pill}</td>"
                f"<td>{esc(room)}</td><td>{esc(attendee_names(state, e.get('attendees', [])))}</td>"
                f"<td><form method='post' action='/event/delete' style='margin:0'>"
                f"<input type='hidden' name='event_id' value='{esc(e['id'])}'>"
                f"<button class='danger' type='submit'>Delete</button></form></td></tr>"
            )
        table = (
            "<table><thead><tr><th>Time (UTC)</th><th>Event</th><th>Room</th><th>Attendees</th><th></th></tr></thead>"
            f"<tbody>{''.join(rows) or '<tr><td colspan=5 class=muted>No events</td></tr>'}</tbody></table>"
        )
        days_html.append(f"<div class='card day'><h3>{esc(fmt_date(d))} — all times UTC</h3>{table}</div>")
    body = f"""
    {notice_html}{error_html}
    <div class='card'><h2>Team calendar — week of 9 February 2026</h2>
    <p class='muted'>All event times are shown in UTC. Working hours and local timezones are listed in <a href='/people'>People</a>. Check <a href='/messages'>Messages</a> for scheduling notes.</p>
    <p><a href='/book'>Book a new event &rarr;</a></p></div>
    {''.join(days_html)}
    """
    return page("ScheduleHub - Calendar", body)


def render_people(state: dict) -> str:
    rows = "".join(
        f"<tr><td>{esc(p['name'])}</td><td>{esc(p['email'])}</td><td>{esc(p['city'])}</td><td>{esc(p['utc_offset'])}</td>"
        f"<td>{esc(p['work_local'])}</td></tr>"
        for p in state["people"].values()
    )
    body = (
        "<div class='card'><h2>People</h2><p class='muted'>The four team leads must all attend the workshop. Calendar times are UTC; convert each person's local working hours using their UTC offset.</p>"
        "<table><thead><tr><th>Name</th><th>Email</th><th>City</th><th>UTC offset</th><th>Local work hours</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )
    return page("ScheduleHub - People", body)


def render_rooms(state: dict) -> str:
    events = state.get("events", [])
    rows = []
    for name, r in state["rooms"].items():
        bookings = [e for e in events if e.get("room") == name]
        if bookings:
            b = "<br>".join(f"{esc(fmt_date(e['date']))} {esc(e['start'])}–{esc(e['end'])}: {esc(e['title'])}" for e in sorted(bookings, key=lambda e: (e["date"], e["start"])))
        else:
            b = "<span class='muted'>No bookings</span>"
        rows.append(
            f"<tr><td><b>{esc(name)}</b></td><td>{r['capacity']}</td><td>{esc(', '.join(r['equipment']))}</td><td>{b}</td></tr>"
        )
    body = (
        "<div class='card'><h2>Rooms</h2><table><thead><tr><th>Room</th><th>Capacity</th><th>Equipment</th><th>Bookings (UTC)</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )
    return page("ScheduleHub - Rooms", body)


def render_messages(state: dict) -> str:
    cards = "".join(
        f"<div class='card'><h3>{esc(m['subject'])}</h3><div class='muted small'>From: {esc(m['from'])}</div>"
        f"<p>{esc(m['body'])}</p></div>"
        for m in state.get("messages", [])
    )
    body = f"<div class='card'><h2>Messages</h2><p class='muted'>Scheduling notes from the team and operations.</p></div>{cards}"
    return page("ScheduleHub - Messages", body)


def render_book(state: dict, notice: str = "", error: str = "") -> str:
    room_boxes = "".join(
        f"<label><input type='radio' name='room' value='{esc(name)}'>{esc(name)} (capacity {r['capacity']}; {esc(', '.join(r['equipment']))})</label>"
        for name, r in state["rooms"].items()
    )
    people_boxes = "".join(
        f"<label><input type='checkbox' name='attendees' value='{esc(pid)}'>{esc(p['name'])}</label>"
        for pid, p in state["people"].items()
    )
    notice_html = f"<div class='notice'>{esc(notice)}</div>" if notice else ""
    error_html = f"<div class='error'>{esc(error)}</div>" if error else ""
    body = f"""
    {notice_html}{error_html}
    <div class='card'>
      <h2>Book event</h2>
      <p class='small muted'>Enter the date as YYYY-MM-DD and start time as HH:MM in UTC. The server rejects overlapping bookings for the same room or attendee.</p>
      <form method='post' action='/book'>
        <label class='lbl' for='title'>Title</label>
        <input id='title' type='text' name='title' placeholder='Event title'>
        <div class='grid2'>
          <div><label class='lbl' for='date'>Date (YYYY-MM-DD)</label><input id='date' type='text' name='date' placeholder='2026-02-09'></div>
          <div><label class='lbl' for='start'>Start (HH:MM UTC)</label><input id='start' type='text' name='start' placeholder='14:00'></div>
          <div><label class='lbl' for='duration'>Duration (minutes)</label><input id='duration' type='text' name='duration' placeholder='90'></div>
          <div><label class='lbl' for='video'>Video link</label><input id='video' type='text' name='video_link' placeholder='https://...'></div>
        </div>
        <label class='lbl'>Room</label>
        <div class='radio-row'>{room_boxes}</div>
        <label class='lbl'>Attendees (invitations are sent automatically)</label>
        <div class='radio-row'>{people_boxes}</div>
        <button type='submit'>Book event</button>
      </form>
    </div>
    """
    return page("ScheduleHub - Book event", body)


def parse_hhmm(value: str) -> int | None:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", value.strip())
    if not m:
        return None
    h, mi = int(m.group(1)), int(m.group(2))
    if not (0 <= h <= 23 and 0 <= mi <= 59):
        return None
    return h * 60 + mi


def fmt_minutes(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


def overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start < b_end and b_start < a_end


class Handler(BaseHTTPRequestHandler):
    server_version = "ScheduleHub/1.0"

    def log_message(self, fmt: str, *args: object) -> None:
        print("schedulehub:", fmt % args, flush=True)

    def send_html(self, body: str, status: int = 200) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location: str) -> None:
        self.send_response(303)
        self.send_header("Location", location)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok\n")
            return
        state = load_state()
        notice = q.get("notice", [""])[0]
        error = q.get("error", [""])[0]
        if parsed.path in ("/", "/index.html", "/calendar"):
            self.send_html(render_calendar(state, notice=notice, error=error))
        elif parsed.path == "/people":
            self.send_html(render_people(state))
        elif parsed.path == "/rooms":
            self.send_html(render_rooms(state))
        elif parsed.path == "/messages":
            self.send_html(render_messages(state))
        elif parsed.path == "/book":
            self.send_html(render_book(state, notice=notice, error=error))
        else:
            self.send_html(page("Not found", "<div class='card'><h2>Not found</h2></div>"), 404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        get = lambda key, default="": (form.get(key) or [default])[0].strip()  # noqa: E731
        state = load_state()

        if path == "/event/delete":
            eid = get("event_id")
            events = state.get("events", [])
            remaining = [e for e in events if e.get("id") != eid]
            if len(remaining) == len(events):
                self.redirect("/?error=Event+not+found")
                return
            state["events"] = remaining
            # Invitations attached to a deleted event are withdrawn.
            for inv in state.get("invitations", []):
                if inv.get("event_id") == eid and inv.get("status") == "Sent":
                    inv["status"] = "Withdrawn"
            save_state(state)
            self.redirect("/?notice=Event+deleted")

        elif path == "/book":
            title = get("title")
            date_s = get("date")
            start_s = get("start")
            duration_s = get("duration")
            room = get("room")
            video = get("video_link")
            attendees = [a for a in form.get("attendees", []) if a in state["people"]]
            if not title or not room or not video or not attendees:
                self.redirect("/book?error=Title%2C+room%2C+attendees+and+video+link+are+required")
                return
            try:
                date_s = datetime.strptime(date_s, "%Y-%m-%d").strftime("%Y-%m-%d")
            except ValueError:
                self.redirect("/book?error=Date+must+be+YYYY-MM-DD")
                return
            start = parse_hhmm(start_s)
            if start is None:
                self.redirect("/book?error=Start+must+be+HH:MM+in+UTC")
                return
            try:
                duration = int(duration_s)
            except ValueError:
                self.redirect("/book?error=Duration+must+be+a+number+of+minutes")
                return
            if duration <= 0 or duration > 600:
                self.redirect("/book?error=Invalid+duration")
                return
            end = start + duration
            if end > 24 * 60:
                self.redirect("/book?error=Event+runs+past+midnight")
                return
            if room not in state["rooms"]:
                self.redirect("/book?error=Unknown+room")
                return
            conflicts = []
            for e in state.get("events", []):
                if e.get("date") != date_s:
                    continue
                es = parse_hhmm(e["start"])
                ee = parse_hhmm(e["end"])
                if es is None or ee is None:
                    continue
                if not overlaps(start, end, es, ee):
                    continue
                if e.get("room") == room:
                    conflicts.append(f"{e['title']} (room {room})")
                shared = set(attendees) & set(e.get("attendees", []))
                if shared:
                    conflicts.append(f"{e['title']} ({', '.join(state['people'][a]['name'] for a in shared)})")
            if conflicts:
                msg = "Time conflict: " + "; ".join(dict.fromkeys(conflicts))
                self.redirect("/book?error=" + html.escape(msg, quote=True).replace(" ", "+"))
                return
            nums = [int(e["id"].split("-")[1]) for e in state.get("events", []) if re.fullmatch(r"EVT-\d+", e.get("id", ""))]
            new_id = f"EVT-{max(nums + [200]) + 1}"
            event = {
                "id": new_id,
                "title": title,
                "date": date_s,
                "start": fmt_minutes(start),
                "end": fmt_minutes(end),
                "duration_minutes": duration,
                "room": room,
                "attendees": attendees,
                "video_link": video,
            }
            state.setdefault("events", []).append(event)
            inums = [int(i["id"].split("-")[1]) for i in state.get("invitations", []) if i.get("id", "").startswith("INV-")]
            next_inv = max(inums + [300]) + 1
            for a in attendees:
                state.setdefault("invitations", []).append(
                    {
                        "id": f"INV-{next_inv}",
                        "event_id": new_id,
                        "person_id": a,
                        "email": state["people"][a]["email"],
                        "status": "Sent",
                    }
                )
                next_inv += 1
            save_state(state)
            self.redirect("/?notice=Event+booked+and+invitations+sent")
        else:
            self.send_html(page("Not found", "<div class='card'><h2>Not found</h2></div>"), 404)


def main() -> None:
    if not os.path.exists(STATE_PATH):
        raise SystemExit(f"State file missing: {STATE_PATH}")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"ScheduleHub listening on http://{HOST}:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
