import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from fastapi.testclient import TestClient  # noqa: E402

import rules  # noqa: E402
from agent import InboxAgent  # noqa: E402
from rag import KnowledgeBase  # noqa: E402

agent = InboxAgent(provider="offline", today=dt.date(2026, 12, 2))


def mail(body, subject=""):
    return {"id": "T1", "sender": "t@mail.example", "subject": subject, "body": body}


def test_extraction():
    f = rules.extract("Wohnung W-1042, Tel. +43 676 5554433, Neubaugasse 8, Top 14")
    assert f["object_id"] == "W-1042" and f["phone"] == "+43 676 5554433"
    assert f["address"] == "Neubaugasse 8" and f["top"] == "14"


def test_emergency_always_escalated_and_reviewed():
    r = agent.handle(mail("Rohr gebrochen, Wasser überall! Neubaugasse 8 Top 3"))
    assert r.intent == "emergency" and r.needs_review
    assert r.actions[0]["tool"] == "escalate" and "01 234 5678" not in r.reply_draft and "örtlichen Notruf" in r.reply_draft


def test_viewing_gets_slots_on_weekdays_only():
    r = agent.handle(mail("Ich möchte W-1042 besichtigen. Tel 0660 1234567"))
    slots = next(a["slots"] for a in r.actions if "slots" in a)
    assert all(dt.date.fromisoformat(s.split()[0]).weekday() < 5 for s in slots)


def test_missing_info_triggers_review():
    r = agent.handle(mail("Ich möchte gerne eine Wohnung besichtigen."))
    assert r.needs_review and "object_id" in r.review_reason


def test_spam_no_reply():
    r = agent.handle(mail("Congratulations! You have won a free iPhone. Click here!"))
    assert r.intent == "spam" and r.reply_draft == ""


def test_every_reply_has_ai_disclosure():
    for body in ["Wie hoch ist die Kaution für W-2210?", "Hello, which documents do I need for W-1042?"]:
        assert "KI-System" in agent.handle(mail(body)).reply_draft or "AI system" in agent.handle(mail(body)).reply_draft


def test_rag_finds_the_right_document():
    top = KnowledgeBase().search("Wie hoch ist die Kaution?", k=1)[0]
    assert top.source == "02_mietanfragen.md"


def test_api_secret():
    import api
    api.SECRET = "s3cret"
    c = TestClient(api.app)
    assert c.post("/inbound", json=mail("Test")).status_code == 401
    assert c.post("/inbound", json=mail("Heizung kalt, Lindengasse 20 Top 7"),
                  headers={"X-Webhook-Secret": "s3cret"}).json()["intent"] == "repair"
