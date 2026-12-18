#!/usr/bin/env python3
"""HarborOps: local server-rendered ERP used by task_03 (no external dependencies)."""

from __future__ import annotations

import html
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

STATE_PATH = os.environ.get("HARBOROPS_STATE", "/var/lib/harborops/state.json")
HOST = "0.0.0.0"
PORT = 8000
_lock = threading.Lock()

ORDER_STATUSES = ["On hold", "Ready to ship", "Cancelled"]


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


def money(value: float) -> str:
    return f"${value:,.2f}"


def log(state: dict, text: str) -> None:
    state.setdefault("activity_log", []).append(text)


BASE_CSS = """
:root { --ink:#17212b; --muted:#5b6773; --line:#d8dee6; --brand:#1f5c99; --bg:#f4f6f9; --warn:#9a5b00; --ok:#1e6b3a; }
* { box-sizing: border-box; }
body { margin:0; font-family: "DejaVu Sans", Arial, sans-serif; color:var(--ink); background:var(--bg); font-size:15px; }
header { background:#12335f; color:white; padding:12px 26px; display:flex; align-items:center; gap:26px; }
header h1 { margin:0; font-size:22px; }
nav a { color:#dbe9ff; margin-right:18px; font-size:16px; text-decoration:none; }
nav a:hover { text-decoration:underline; }
main { max-width:1180px; margin:20px auto; padding:0 20px 40px; }
.card { background:white; border:1px solid var(--line); border-radius:8px; padding:18px 22px; margin-bottom:16px; }
h2 { margin:0 0 12px; font-size:23px; }
h3 { margin:0 0 10px; font-size:18px; }
table { width:100%; border-collapse:collapse; font-size:15px; }
th, td { text-align:left; padding:9px 8px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--muted); font-size:13px; text-transform:uppercase; letter-spacing:.4px; }
a { color:var(--brand); text-decoration:none; font-weight:bold; }
a:hover { text-decoration:underline; }
.pill { display:inline-block; padding:2px 9px; border-radius:11px; font-size:13px; background:#e8eef7; color:#24476f; font-weight:bold; }
.pill.hold { background:#fff1d6; color:var(--warn); }
.pill.ready { background:#e3f3e8; color:var(--ok); }
.pill.cancel { background:#f4e3e3; color:#8a2b2b; }
.grid2 { display:grid; grid-template-columns: 1fr 1fr; gap:16px; }
label.lbl { display:block; font-size:13px; font-weight:bold; color:#33414f; margin:12px 0 4px; }
input[type=text], textarea { width:100%; font-size:15px; padding:8px 10px; border:1px solid #9aa8b8; border-radius:5px; font-family:inherit; }
textarea { min-height:80px; }
.radio-row { display:flex; flex-wrap:wrap; gap:10px; }
.radio-row label { display:flex; align-items:center; gap:7px; border:1px solid var(--line); border-radius:6px; padding:7px 10px; cursor:pointer; font-size:14px; }
button { margin-top:12px; background:var(--brand); color:white; border:0; border-radius:6px; padding:9px 18px; font-size:15px; font-weight:bold; cursor:pointer; }
button.danger { background:#a33a3a; }
button:hover { filter:brightness(0.93); }
.notice { background:#e6f3e8; border:1px solid #9cc7a2; padding:9px 12px; border-radius:6px; margin-bottom:12px; }
.error { background:#fbe9e9; border:1px solid #d9a3a3; padding:9px 12px; border-radius:6px; margin-bottom:12px; color:#7d2020; }
.muted { color:var(--muted); }
.kv { display:grid; grid-template-columns: 170px 1fr; row-gap:7px; }
.small { font-size:13px; }
.note-box { background:#f7f9fc; border-left:4px solid var(--brand); padding:10px 14px; margin:10px 0; }
"""

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{css}</style></head>
<body><header><h1>HarborOps</h1><nav>
<a href="/">Dashboard</a><a href="/orders">Orders</a><a href="/inventory">Inventory</a>
<a href="/billing">Billing</a><a href="/messages">Messages</a></nav></header>
<main>{body}</main></body></html>"""


def page(title: str, body: str) -> str:
    return PAGE.format(title=esc(title), css=BASE_CSS, body=body)


def status_pill(status: str) -> str:
    cls = "ready" if status == "Ready to ship" else ("cancel" if status == "Cancelled" else "hold")
    return f"<span class='pill {cls}'>{esc(status)}</span>"


def render_dashboard(state: dict) -> str:
    exceptions = {k: v for k, v in state["orders"].items() if v.get("status") == "On hold"}
    rows = "".join(
        f"<tr><td><a href='/order?id={esc(oid)}'>{esc(oid)}</a></td><td>{esc(o['customer_name'])}</td>"
        f"<td>{esc(o.get('hold_reason') or '')}</td><td>{money(o['total'])}</td><td>{status_pill(o['status'])}</td></tr>"
        for oid, o in sorted(exceptions.items())
    )
    body = f"""
    <div class='card'><h2>Operations dashboard</h2>
      <p>Three customer orders are waiting in the exception queue before the handoff.</p>
      <table><thead><tr><th>Order</th><th>Customer</th><th>Blocking issue</th><th>Total</th><th>Status</th></tr></thead>
      <tbody>{rows}</tbody></table>
    </div>
    <div class='grid2'>
      <div class='card'><h3>Inventory</h3><p class='muted'>Check stock levels and unit prices.</p><p><a href='/inventory'>Open Inventory &rarr;</a></p></div>
      <div class='card'><h3>Billing</h3><p class='muted'>Review captured charges, issue credits, and read the billing policy.</p><p><a href='/billing'>Open Billing &rarr;</a></p></div>
    </div>
    """
    return page("HarborOps - Dashboard", body)


def render_orders(state: dict) -> str:
    rows = "".join(
        f"<tr><td><a href='/order?id={esc(oid)}'>{esc(oid)}</a></td><td>{esc(o['customer_name'])}</td>"
        f"<td>{status_pill(o['status'])}</td><td>{money(o['total'])}</td><td>{esc(o.get('hold_reason') or '')}</td></tr>"
        for oid, o in sorted(state["orders"].items())
    )
    body = f"<div class='card'><h2>Orders</h2><table><thead><tr><th>Order</th><th>Customer</th><th>Status</th><th>Total</th><th>Note</th></tr></thead><tbody>{rows}</tbody></table></div>"
    return page("HarborOps - Orders", body)


def radio(name: str, options: list[tuple[str, str]], current: str | None = None) -> str:
    parts = []
    for value, label in options:
        checked = " checked" if value == current else ""
        parts.append(f"<label><input type='radio' name='{esc(name)}' value='{esc(value)}'{checked}>{esc(label)}</label>")
    return "<div class='radio-row'>" + "".join(parts) + "</div>"


def render_order(state: dict, oid: str, notice: str = "", error: str = "") -> str:
    o = state["orders"][oid]
    addr = o["shipping_address"]
    items = "".join(
        f"<tr><td>{esc(it['sku'])}</td><td>{esc(it['name'])}</td><td>{it['qty']}</td><td>{money(it['unit_price'])}</td><td>{money(it['qty'] * it['unit_price'])}</td></tr>"
        for it in o["items"]
    )
    stock_options = [
        (sku, f"{inv['name']} ({sku}) — {inv['on_hand']} in stock @ {money(inv['unit_price'])}")
        for sku, inv in sorted(state["inventory"].items())
        if inv["on_hand"] > 0
    ]
    status_options = [(s, s) for s in ORDER_STATUSES]
    notes = ""
    if o.get("customer_note"):
        notes = f"<div class='note-box'><b>Customer note:</b> {esc(o['customer_note'])}</div>"
    notice_html = f"<div class='notice'>{esc(notice)}</div>" if notice else ""
    error_html = f"<div class='error'>{esc(error)}</div>" if error else ""
    body = f"""
    {notice_html}{error_html}
    <div class='card'>
      <h2>Order {esc(oid)} &mdash; {esc(o['customer_name'])}</h2>
      <div class='kv'>
        <div class='muted'>Customer ID</div><div>{esc(o['customer_id'])}</div>
        <div class='muted'>Status</div><div>{status_pill(o['status'])}</div>
        <div class='muted'>Total</div><div><b>{money(o['total'])}</b></div>
        <div class='muted'>Blocking issue</div><div>{esc(o.get('hold_reason') or 'None')}</div>
        <div class='muted'>Shipping address</div><div>{esc(addr['street'])}, {esc(addr['city'])}, {esc(addr['state'])} {esc(addr['postal_code'] or '(missing postal code)')}</div>
      </div>
      {notes}
      <h3 style='margin-top:16px'>Line items</h3>
      <table><thead><tr><th>SKU</th><th>Item</th><th>Qty</th><th>Unit price</th><th>Line total</th></tr></thead><tbody>{items}</tbody></table>
    </div>

    <div class='grid2'>
      <div class='card'>
        <h3>Shipping address</h3>
        <form method='post' action='/order/address'>
          <input type='hidden' name='order_id' value='{esc(oid)}'>
          <label class='lbl' for='street'>Street</label><input id='street' type='text' name='street' value='{esc(addr['street'])}'>
          <label class='lbl' for='city'>City</label><input id='city' type='text' name='city' value='{esc(addr['city'])}'>
          <label class='lbl' for='state'>State</label><input id='state' type='text' name='state' value='{esc(addr['state'])}'>
          <label class='lbl' for='postal'>Postal code</label><input id='postal' type='text' name='postal_code' value='{esc(addr['postal_code'])}'>
          <button type='submit'>Save address</button>
        </form>
      </div>
      <div class='card'>
        <h3>Change line item</h3>
        <p class='small muted'>Replaces the order's line item with the chosen in-stock product and recalculates the total.</p>
        <form method='post' action='/order/item'>
          <input type='hidden' name='order_id' value='{esc(oid)}'>
          {radio('sku', stock_options)}
          <button type='submit'>Update item</button>
        </form>
      </div>
    </div>

    <div class='card'>
      <h3>Order status</h3>
      <p class='small muted'>Setting an order to <b>Ready to ship</b> reserves and deducts stock for all line items. Cancelled orders do not change stock.</p>
      <form method='post' action='/order/status'>
        <input type='hidden' name='order_id' value='{esc(oid)}'>
        {radio('status', status_options, o['status'])}
        <label class='lbl' for='reason'>Status note</label>
        <input id='reason' type='text' name='reason' placeholder='Optional note shown with the status'>
        <button type='submit'>Update status</button>
      </form>
    </div>
    """
    return page(f"HarborOps - {oid}", body)


def render_inventory(state: dict) -> str:
    rows = "".join(
        f"<tr><td>{esc(sku)}</td><td>{esc(inv['name'])}</td><td>{inv['on_hand']}</td><td>{money(inv['unit_price'])}</td></tr>"
        for sku, inv in sorted(state["inventory"].items())
    )
    body = f"<div class='card'><h2>Inventory</h2><table><thead><tr><th>SKU</th><th>Product</th><th>On hand</th><th>Unit price</th></tr></thead><tbody>{rows}</tbody></table></div>"
    return page("HarborOps - Inventory", body)


def render_billing(state: dict, notice: str = "", error: str = "") -> str:
    charge_rows = "".join(
        f"<tr><td>{esc(cid)}</td><td>{esc(c['order_id'])}</td><td>{esc(c['captured_at'])}</td><td>{money(c['amount'])}</td><td>{esc(c['status'])}</td><td>{esc(c['type'])}</td></tr>"
        for cid, c in sorted(state["charges"].items())
    )
    credit_rows = "".join(
        f"<tr><td>{esc(cid)}</td><td>{esc(c['order_id'])}</td><td>{money(c['amount'])}</td><td>{esc(c['reference_charge_id'])}</td><td>{esc(c['reason'])}</td><td>{esc(c['status'])}</td></tr>"
        for cid, c in sorted(state.get("credits", {}).items())
    ) or "<tr><td colspan='6' class='muted'>No credits issued.</td></tr>"
    notice_html = f"<div class='notice'>{esc(notice)}</div>" if notice else ""
    error_html = f"<div class='error'>{esc(error)}</div>" if error else ""
    body = f"""
    {notice_html}{error_html}
    <div class='card'>
      <h2>Billing</h2>
      <h3>Captured charges</h3>
      <table><thead><tr><th>Charge ID</th><th>Order</th><th>Captured at</th><th>Amount</th><th>Status</th><th>Type</th></tr></thead><tbody>{charge_rows}</tbody></table>
    </div>
    <div class='card'>
      <h3>Credits</h3>
      <table><thead><tr><th>Credit ID</th><th>Order</th><th>Amount</th><th>Reference charge</th><th>Reason</th><th>Status</th></tr></thead><tbody>{credit_rows}</tbody></table>
    </div>
    <div class='card'>
      <h3>Issue credit</h3>
      <div class='note-box'><b>Billing policy:</b> When two captured Sale charges exist for the same order, the later charge (by captured time) is the duplicate. Credit the duplicate charge in full and reference its Charge ID.</div>
      <form method='post' action='/credit'>
        <div class='grid2'>
          <div><label class='lbl' for='order_id'>Order ID</label><input id='order_id' type='text' name='order_id' placeholder='ORD-0000'></div>
          <div><label class='lbl' for='amount'>Amount (USD)</label><input id='amount' type='text' name='amount' placeholder='0.00'></div>
          <div><label class='lbl' for='reference'>Reference charge ID</label><input id='reference' type='text' name='reference_charge_id' placeholder='CHG-0000'></div>
          <div><label class='lbl' for='reason'>Reason</label><input id='reason' type='text' name='reason' placeholder='Why this credit is issued'></div>
        </div>
        <button type='submit'>Issue credit</button>
      </form>
    </div>
    """
    return page("HarborOps - Billing", body)


def render_messages(state: dict, notice: str = "", error: str = "") -> str:
    sent_rows = []
    inbox_rows = []
    for m in state.get("messages", []):
        if m.get("direction") == "out":
            sent_rows.append(
                f"<tr><td>{esc(m['to'])}</td><td>{esc(m['subject'])}</td><td>{esc(m['body'])}</td></tr>"
            )
        else:
            inbox_rows.append(
                f"<tr><td>{esc(m.get('from',''))}</td><td>{esc(m['subject'])}</td><td>{esc(m['body'])}</td></tr>"
            )
    sent_html = "".join(sent_rows) or "<tr><td colspan='3' class='muted'>No sent messages yet.</td></tr>"
    inbox_html = "".join(inbox_rows) or "<tr><td colspan='3' class='muted'>Inbox is empty.</td></tr>"
    notice_html = f"<div class='notice'>{esc(notice)}</div>" if notice else ""
    error_html = f"<div class='error'>{esc(error)}</div>" if error else ""
    body = f"""
    {notice_html}{error_html}
    <div class='card'>
      <h2>Messages</h2>
      <h3>Compose handoff email</h3>
      <form method='post' action='/message/send'>
        <label class='lbl' for='to'>To</label><input id='to' type='text' name='to' placeholder='name@example.com'>
        <label class='lbl' for='subject'>Subject</label><input id='subject' type='text' name='subject'>
        <label class='lbl' for='body'>Message</label><textarea id='body' name='body'></textarea>
        <button type='submit'>Send message</button>
      </form>
    </div>
    <div class='card'><h3>Sent</h3><table><thead><tr><th>To</th><th>Subject</th><th>Message</th></tr></thead><tbody>{sent_html}</tbody></table></div>
    <div class='card'><h3>Inbox</h3><table><thead><tr><th>From</th><th>Subject</th><th>Message</th></tr></thead><tbody>{inbox_html}</tbody></table></div>
    """
    return page("HarborOps - Messages", body)


class Handler(BaseHTTPRequestHandler):
    server_version = "HarborOps/1.0"

    def log_message(self, fmt: str, *args: object) -> None:
        print("harborops:", fmt % args, flush=True)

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
        query = parse_qs(parsed.query)
        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok\n")
            return
        state = load_state()
        notice = query.get("notice", [""])[0]
        error = query.get("error", [""])[0]
        if parsed.path in ("/", "/index.html"):
            self.send_html(render_dashboard(state))
        elif parsed.path == "/orders":
            self.send_html(render_orders(state))
        elif parsed.path == "/order":
            oid = query.get("id", [""])[0]
            if oid not in state["orders"]:
                self.send_html(page("Not found", "<div class='card'><h2>Order not found</h2></div>"), 404)
            else:
                self.send_html(render_order(state, oid, notice=notice, error=error))
        elif parsed.path == "/inventory":
            self.send_html(render_inventory(state))
        elif parsed.path == "/billing":
            self.send_html(render_billing(state, notice=notice, error=error))
        elif parsed.path == "/messages":
            self.send_html(render_messages(state, notice=notice, error=error))
        else:
            self.send_html(page("Not found", "<div class='card'><h2>Not found</h2></div>"), 404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        form = parse_qs(self.rfile.read(length).decode("utf-8"))
        get = lambda key, default="": (form.get(key) or [default])[0].strip()  # noqa: E731
        state = load_state()

        if path == "/order/address":
            oid = get("order_id")
            o = state["orders"].get(oid)
            if not o:
                self.redirect("/orders")
                return
            o["shipping_address"] = {
                "street": get("street"),
                "city": get("city"),
                "state": get("state"),
                "postal_code": get("postal_code"),
            }
            log(state, f"Updated shipping address for {oid}")
            save_state(state)
            self.redirect(f"/order?id={oid}&notice=Address+saved")

        elif path == "/order/item":
            oid = get("order_id")
            sku = get("sku")
            o = state["orders"].get(oid)
            if not o:
                self.redirect("/orders")
                return
            if o.get("status") != "On hold":
                self.redirect(f"/order?id={oid}&error=Line+items+can+only+be+changed+while+the+order+is+On+hold")
                return
            inv = state["inventory"].get(sku)
            if not inv or inv.get("on_hand", 0) <= 0:
                self.redirect(f"/order?id={oid}&error=Selected+item+is+not+in+stock")
                return
            qty = o["items"][0]["qty"]
            o["items"] = [{"sku": sku, "name": inv["name"], "qty": qty, "unit_price": inv["unit_price"]}]
            o["total"] = round(qty * inv["unit_price"], 2)
            log(state, f"Changed {oid} line item to {sku}")
            save_state(state)
            self.redirect(f"/order?id={oid}&notice=Line+item+updated")

        elif path == "/order/status":
            oid = get("order_id")
            target = get("status")
            reason = get("reason")
            o = state["orders"].get(oid)
            if not o:
                self.redirect("/orders")
                return
            current = o.get("status")
            if target not in ORDER_STATUSES:
                self.redirect(f"/order?id={oid}&error=Invalid+status")
                return
            if current == target:
                self.redirect(f"/order?id={oid}&notice=Status+unchanged")
                return
            if current == "Cancelled":
                self.redirect(f"/order?id={oid}&error=A+cancelled+order+cannot+be+changed")
                return
            if target == "Ready to ship":
                missing = []
                for it in o["items"]:
                    inv = state["inventory"].get(it["sku"], {})
                    if inv.get("on_hand", 0) < it["qty"]:
                        missing.append(it["sku"])
                if missing:
                    self.redirect(f"/order?id={oid}&error=Insufficient+stock+for+{','.join(missing)}")
                    return
                for it in o["items"]:
                    state["inventory"][it["sku"]]["on_hand"] -= it["qty"]
                    log(state, f"Reserved {it['qty']} x {it['sku']} for {oid}")
                o["status"] = "Ready to ship"
                o["hold_reason"] = ""
                if reason:
                    log(state, f"{oid} ready note: {reason}")
                save_state(state)
                self.redirect(f"/order?id={oid}&notice=Order+marked+Ready+to+ship+and+stock+deducted")
            elif target == "Cancelled":
                o["status"] = "Cancelled"
                o["hold_reason"] = reason or "Cancelled"
                log(state, f"Cancelled {oid}: {reason}")
                save_state(state)
                self.redirect(f"/order?id={oid}&notice=Order+cancelled")
            else:  # On hold
                o["status"] = "On hold"
                o["hold_reason"] = reason or o.get("hold_reason") or "On hold"
                save_state(state)
                self.redirect(f"/order?id={oid}&notice=Order+placed+on+hold")

        elif path == "/credit":
            oid = get("order_id")
            ref = get("reference_charge_id")
            reason = get("reason")
            try:
                amount = round(float(get("amount").replace(",", "").replace("$", "")), 2)
            except ValueError:
                self.redirect("/billing?error=Enter+a+valid+amount")
                return
            charge = state["charges"].get(ref)
            if not charge or charge.get("order_id") != oid:
                self.redirect("/billing?error=Reference+charge+not+found+for+that+order")
                return
            if not reason or amount <= 0:
                self.redirect("/billing?error=Provide+a+positive+amount+and+a+reason")
                return
            nums = [int(cid.split("-")[1]) for cid in state.get("credits", {}) if cid.startswith("CRD-")]
            cid = f"CRD-{max(nums + [2000]) + 1}"
            state.setdefault("credits", {})[cid] = {
                "order_id": oid,
                "amount": amount,
                "reference_charge_id": ref,
                "reason": reason,
                "status": "Issued",
            }
            log(state, f"Issued credit {cid} for {oid} ({amount}) ref {ref}")
            save_state(state)
            self.redirect("/billing?notice=Credit+issued")

        elif path == "/message/send":
            to = get("to")
            subject = get("subject")
            body = get("body")
            if not to or not subject or not body:
                self.redirect("/messages?error=To%2C+subject+and+message+are+required")
                return
            existing = [int(m["id"].split("-")[1]) for m in state.get("messages", []) if m.get("id", "").startswith("MSG-")]
            mid = f"MSG-{max(existing + [100]) + 1}"
            state.setdefault("messages", []).append(
                {
                    "id": mid,
                    "direction": "out",
                    "from": "billing@harborops.test",
                    "to": to,
                    "subject": subject,
                    "body": body,
                    "sent_at": "2025-10-20 11:30",
                }
            )
            log(state, f"Sent message {mid} to {to}")
            save_state(state)
            self.redirect("/messages?notice=Message+sent")
        else:
            self.send_html(page("Not found", "<div class='card'><h2>Not found</h2></div>"), 404)


def main() -> None:
    if not os.path.exists(STATE_PATH):
        raise SystemExit(f"State file missing: {STATE_PATH}")
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"HarborOps listening on http://{HOST}:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
