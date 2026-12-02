"""Rule-based classification and extraction (offline mode and fallback if the LLM fails)."""
import re

INTENTS = ["emergency", "viewing", "rental_application", "repair", "valuation", "termination", "complaint", "spam"]
KEYWORDS = {
    "emergency": ["rohrbruch", "rohr gebrochen", "gasgeruch", "nach gas", "stromausfall", "keinen strom", "überschwemm",
                  "brand", "feuer"],
    "spam": ["congratulations", "won a", "click here", "crypto", "platz 1 bei google", "seo", "angebot sichern",
             "limited offer", "earn 300"],
    "complaint": ["beschwer", "unzufrieden", "inakzeptabel", "unhappy", "keine antwort", "keine rückmeldung", "ignored",
                  "lärm", "nicht mehr gereinigt", "nichts passiert"],
    "termination": ["kündig", "terminate", "notice period", "ausziehen", "ziehe", "auszug", "moving out",
                    "wohnungsübergabe", "kaution zurück"],
    "valuation": ["bewert", "verkauf", "marktwert", "wert schätzen", "market value", "valuation", "käuferprovision",
                  "kauf der wohnung", "makler", "wert?", "finanzierung", "eigentumswohnung"],
    "repair": ["tropft", "kaputt", "defekt", "broken", "funktioniert nicht", "heizung", "schimmel", "fenster",
               "reparatur", "schaden", "lässt sich nicht"],
    "viewing": ["besichtig", "anschauen", "view apartment", "to view", "termin", "ansehen", "noch frei"],
    "rental_application": ["unterlagen", "kaution", "provision", "bewerb", "documents", "deposit", "haustier",
                           "betriebskosten", "einreichen", "apply", "katze", "hund"],
}
PRIORITY = INTENTS  # earlier intents win a tie (an emergency beats a repair, a complaint beats a repair)

OBJ_RE = re.compile(r"\bW-\d{4}\b")
PHONE_RE = re.compile(r"(\+43[\s/]?\d{3}[\s/]?\d{6,8}|\b0\d{3}[\s/]?\d{6,8})")
ADDR_RE = re.compile(r"\b([A-ZÄÖÜ][a-zäöüß]+(?:gasse|straße|strasse|platz|weg))\s+(\d+)(?:,?\s*Top\s*(\d+))?")
EN_WORDS = {"the", "would", "like", "hello", "hi", "please", "my", "is", "what", "which", "you", "i", "want"}


def classify(text: str):
    t = text.lower()
    scores = {i: sum(k in t for k in kws) for i, kws in KEYWORDS.items()}
    best = max(scores.values())
    if best == 0:
        return "other", 0.3, scores
    intent = next(i for i in PRIORITY if scores[i] == best)
    second = sorted(scores.values())[-2]
    confidence = 0.95 if intent in ("emergency", "spam") else round(min(0.9, 0.55 + 0.15 * (best - second)), 2)
    return intent, confidence, scores


def extract(text: str) -> dict:
    words = set(re.findall(r"[a-zäöüß]+", text.lower()))
    obj = OBJ_RE.search(text)
    phone = PHONE_RE.search(text)
    addr = ADDR_RE.search(text)
    return {
        "language": "en" if len(words & EN_WORDS) >= 2 else "de",
        "object_id": obj.group(0) if obj else None,
        "phone": phone.group(0).strip() if phone else None,
        "address": f"{addr.group(1)} {addr.group(2)}" if addr else None,
        "top": addr.group(3) if addr and addr.group(3) else (re.search(r"Top\s*(\d+)", text).group(1)
                                                             if re.search(r"Top\s*(\d+)", text) else None),
    }
