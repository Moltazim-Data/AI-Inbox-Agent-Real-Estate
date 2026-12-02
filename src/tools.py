"""Tools the agent can call. Each tool writes to a local SQLite 'CRM / ticket system'
(in production: HubSpot, a ticket tool, a calendar API)."""
import datetime as dt
import json
import pathlib
import sqlite3

DB = pathlib.Path(__file__).resolve().parents[1] / "output" / "agent.db"


def _db():
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, created TEXT, kind TEXT, message_id TEXT, payload TEXT)")
    return con


def _save(kind, message_id, payload):
    with _db() as con:
        cur = con.execute("INSERT INTO records (created, kind, message_id, payload) VALUES (?,?,?,?)",
                          (dt.datetime.now().isoformat(timespec="seconds"), kind, message_id, json.dumps(payload, ensure_ascii=False)))
        return f"{kind.upper()[:3]}-{cur.lastrowid:05d}"


def propose_viewing_slots(today: dt.date, n=3):
    """Next working days inside the viewing hours from the knowledge base (Mon–Fri 9–18)."""
    slots, d = [], today
    times = ["10:00", "14:00", "16:30"]
    while len(slots) < n:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            slots.append(f"{d.isoformat()} {times[len(slots) % 3]}")
    return slots


def create_crm_lead(message_id, email, intent, fields):
    return _save("lead", message_id, {"email": email, "intent": intent, **fields})


def create_repair_ticket(message_id, email, fields, priority="normal"):
    return _save("ticket", message_id, {"email": email, "priority": priority, **fields})


def escalate(message_id, email, reason):
    return _save("escalation", message_id, {"email": email, "reason": reason})


TOOLS = {
    "propose_viewing_slots": "Next free viewing slots (Mon–Fri) for a property",
    "create_crm_lead": "Create or update a lead in the CRM",
    "create_repair_ticket": "Open a repair ticket for property management",
    "escalate": "Hand over to a person immediately (emergency, complaint, legal topic)",
}
