"""AI inbox agent: classify -> extract -> retrieve -> act (tools) -> draft reply -> human-review decision."""
import datetime as dt
import json
import re
from dataclasses import asdict, dataclass, field

import rules
import tools
from llm import LLM
from rag import KnowledgeBase

SYSTEM = """You are the inbox assistant of Wohnwerk Immobilien GmbH (Vienna), a real-estate agency and property manager.
Classify the e-mail into exactly one intent: emergency, viewing, rental_application, repair, valuation, termination, complaint, spam, other.
Extract: object_id (format W-1234), phone, address, top, language (de/en).
Then write a short, polite reply in the customer's language using ONLY the facts in CONTEXT. Never invent prices,
dates or promises. If information is missing, ask for it. Return JSON with keys:
intent, confidence (0-1), object_id, phone, address, top, language, reply, missing_info (list)."""

REVIEW_ALWAYS = {"emergency", "complaint", "termination", "other"}   # human decides, AI only prepares
QUERY_HINT = {"viewing": "Besichtigung Termin", "rental_application": "Unterlagen Kaution Provision Haustiere Betriebskosten",
              "repair": "Wir melden uns innerhalb von zwei Werktagen Handwerksbetrieb", "emergency": "Notfall Notdienst Wasserrohrbruch Gasgeruch",
              "valuation": "Bewertung Verkauf Provision Kauf Finanzierung", "termination": "Kündigung Kündigungsfrist Kaution Übergabe",
              "complaint": "Kontakt Büro", "spam": "", "other": "Kontakt"}
KB_FILTER = {"viewing": ["01_besichtigungen.md"], "rental_application": ["02_mietanfragen.md"],
             "repair": ["03_schaeden_reparaturen.md"], "emergency": ["03_schaeden_reparaturen.md"],
             "valuation": ["04_kauf_bewertung.md"], "termination": ["06_kuendigung.md"],
             "complaint": ["05_kontakt_datenschutz.md"], "other": None}
DISCLOSURE = {"de": "Diese Antwort wurde mit Unterstützung eines KI-Systems vorbereitet und von unserem Team geprüft.",
              "en": "This reply was prepared with the help of an AI system and checked by our team."}


@dataclass
class Result:
    message_id: str
    intent: str
    confidence: float
    fields: dict
    actions: list = field(default_factory=list)
    sources: list = field(default_factory=list)
    reply_draft: str = ""
    needs_review: bool = True
    review_reason: str = ""
    mode: str = "offline"


DAYS = {"de": ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"], "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]}


def fmt_slots(actions, lang):
    slots = next((a["slots"] for a in actions if "slots" in a), [])
    out = []
    for s in slots:
        d, t = s.split()
        d = dt.date.fromisoformat(d)
        out.append(f"{DAYS[lang][d.weekday()]} {d.strftime('%d.%m.')} {t}")
    return ", ".join(out)


class InboxAgent:
    def __init__(self, provider=None, today=None):
        self.llm = LLM(provider)
        self.kb = KnowledgeBase()
        self.today = today or dt.date.today()

    # ---------- 1. understand ----------
    def _understand(self, text):
        intent, conf, _ = rules.classify(text)
        fields = rules.extract(text)
        return intent, conf, fields

    # ---------- 2. act ----------
    def _act(self, msg, intent, fields):
        mid, email, actions = msg["id"], msg.get("sender", ""), []
        if intent == "emergency":
            actions.append({"tool": "escalate", "ref": tools.escalate(mid, email, "emergency"), "priority": "high"})
        elif intent == "complaint":
            actions.append({"tool": "escalate", "ref": tools.escalate(mid, email, "complaint")})
        elif intent == "repair":
            actions.append({"tool": "create_repair_ticket", "ref": tools.create_repair_ticket(mid, email, fields)})
        elif intent in ("viewing", "rental_application", "valuation"):
            actions.append({"tool": "create_crm_lead", "ref": tools.create_crm_lead(mid, email, intent, fields)})
            if intent == "viewing":
                actions.append({"tool": "propose_viewing_slots", "slots": tools.propose_viewing_slots(self.today)})
        elif intent == "termination":
            actions.append({"tool": "escalate", "ref": tools.escalate(mid, email, "termination – legal check")})
        return actions

    # ---------- 3. reply ----------
    def _missing(self, intent, f):
        need = {"viewing": ["object_id", "phone"], "repair": ["address", "top"], "rental_application": ["object_id"]}
        return [k for k in need.get(intent, []) if not f.get(k)]

    def _template_reply(self, intent, f, ctx, actions, missing):
        de = f["language"] == "de"
        facts = " ".join(c.text for c in ctx[:3])
        hello, bye = ("Guten Tag,", "Freundliche Grüße\nIhr Team von Wohnwerk Immobilien") if de else \
                     ("Hello,", "Kind regards\nYour Wohnwerk Immobilien team")
        body = {
            "viewing": ("vielen Dank für Ihr Interesse" + (f" an der Wohnung {f['object_id']}" if f.get("object_id") else "") +
                        ". Folgende Termine sind möglich: " + fmt_slots(actions, "de") + "."),
            "rental_application": "vielen Dank für Ihre Anfrage. " + facts,
            "repair": "vielen Dank für Ihre Meldung. Wir haben ein Ticket angelegt und melden uns innerhalb von zwei Werktagen mit einem Termin für den Handwerksbetrieb.",
            "emergency": "bei akuter Gefahr verständigen Sie bitte sofort den örtlichen Notruf. Bei Gasgeruch verlassen Sie das Gebäude und verständigen Sie den Notruf von einem sicheren Ort aus. Wir haben Ihre Meldung als dringend weitergeleitet.",
            "valuation": "vielen Dank für Ihre Anfrage. " + facts,
            "termination": "vielen Dank für Ihre Nachricht. " + facts + " Eine Kollegin meldet sich zur Bestätigung.",
            "complaint": "vielen Dank für Ihre Nachricht und entschuldigen Sie die Unannehmlichkeiten. Eine verantwortliche Person meldet sich persönlich bei Ihnen.",
        }.get(intent, "vielen Dank für Ihre Nachricht. Wir melden uns in Kürze.")
        if not de:
            body = "thank you for your message. " + (
                "Our team will get back to you personally." if intent in ("complaint", "termination") else
                "Please call our 24/7 emergency service at 01 234 5678 now." if intent == "emergency" else
                "Possible viewing times: " + fmt_slots(actions, "en") + "." if intent == "viewing" else
                "A colleague will answer your question in English shortly.")
        if missing:
            labels = {"object_id": "Objektnummer (z. B. W-1042)", "phone": "Telefonnummer", "address": "Adresse",
                      "top": "Top-Nummer"} if de else {"object_id": "property number", "phone": "phone number",
                                                         "address": "address", "top": "flat number"}
            body += (" Bitte senden Sie uns noch: " if de else " Please send us: ") + ", ".join(labels[m] for m in missing) + "."
        return f"{hello}\n\n{body}\n\n{bye}\n\n{DISCLOSURE[f['language']]}"

    # ---------- main ----------
    def handle(self, msg: dict) -> Result:
        text = f"{msg.get('subject', '')}\n{msg.get('body', '')}"
        intent, conf, fields = self._understand(text)
        mode, reply = "offline", None
        ctx = []
        if intent != "spam":   # one search per question, so every question gets its own fact
            sents = re.split(r"(?<=[?.!])\s+", msg.get("body", ""))
            kws = rules.KEYWORDS.get(intent, [])
            questions = [q for q in sents if "?" in q or any(k in q.lower() for k in kws)]
            for q in questions:
                for c in self.kb.search(q, k=2, min_score=0.12, sources=KB_FILTER.get(intent)):
                    if c.text not in [x.text for x in ctx]:
                        ctx.append(c)
            if not ctx:
                ctx = self.kb.search(QUERY_HINT.get(intent, "") + " " + text, k=2, sources=KB_FILTER.get(intent))
            order = {c.text: i for i, c in enumerate(self.kb.chunks)}
            ctx = sorted(ctx[:3], key=lambda c: order[c.text])   # keep the document's own order
        if self.llm.online and intent != "spam":
            try:
                context = "\n".join(f"[{c.source}] {c.text}" for c in ctx)
                out = self.llm.json(SYSTEM, f"CONTEXT:\n{context}\n\nE-MAIL:\n{text}")
                intent, conf = out.get("intent", intent), float(out.get("confidence", conf))
                fields.update({k: out.get(k) or fields.get(k) for k in ("object_id", "phone", "address", "top", "language")})
                reply, mode = out.get("reply"), self.llm.provider
            except Exception as e:          # fallback: never lose an e-mail because of an API error
                mode = f"offline (fallback: {type(e).__name__})"
        if intent == "spam":
            return Result(msg["id"], "spam", conf, fields, [{"tool": "none", "note": "marked as spam"}], [], "",
                          False, "", mode)
        actions = self._act(msg, intent, fields)
        missing = self._missing(intent, fields)
        reply = (reply or self._template_reply(intent, fields, ctx, actions, missing))
        if DISCLOSURE[fields["language"]] not in reply:
            reply += "\n\n" + DISCLOSURE[fields["language"]]
        reasons = [r for r, ok in [(f"intent '{intent}' always needs a person", intent in REVIEW_ALWAYS),
                                   (f"low confidence {conf}", conf < 0.7), ("missing info: " + ", ".join(missing), bool(missing))] if ok]
        return Result(msg["id"], intent, conf, fields, actions, [f"{c.source} ({c.score})" for c in ctx], reply,
                      bool(reasons), "; ".join(reasons), mode)


if __name__ == "__main__":
    import sys
    agent = InboxAgent(today=dt.date(2026, 12, 2))
    demo = {"id": "DEMO", "sender": "anna@mail.example", "subject": "Besichtigung W-1042",
            "body": "Guten Tag, ich möchte die Wohnung W-1042 besichtigen. Tel. 0660 1234567. Anna Berger"}
    if len(sys.argv) > 1:
        demo["body"] = " ".join(sys.argv[1:])
    print(json.dumps(asdict(agent.handle(demo)), ensure_ascii=False, indent=2))
