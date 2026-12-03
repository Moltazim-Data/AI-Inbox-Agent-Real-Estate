# AI Inbox Agent – Real Estate (RAG · Tools · Human in the loop)

[![tests](https://github.com/Moltazim-Data/AI-Inbox-Agent-Real-Estate/actions/workflows/tests.yml/badge.svg)](https://github.com/Moltazim-Data/AI-Inbox-Agent-Real-Estate/actions/workflows/tests.yml) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

> Practice project: an AI agent for the inbox of a real-estate agency and property manager (fictional *Wohnwerk Immobilien*, Vienna). It **classifies** incoming e-mails, **extracts** the key data, **answers from a knowledge base (RAG)**, **acts with tools** (CRM lead, viewing slots, repair ticket, escalation) and decides when a **person must review**. It runs behind a **webhook API** and is connected to Gmail with **n8n**.

Runs **offline** (rules + TF-IDF retrieval, no API key) or with an **LLM** (OpenAI or Anthropic) – same pipeline, switch with one environment variable.

## How it works
```mermaid
flowchart LR
  A[Gmail / n8n] -->|webhook| B[FastAPI /inbound]
  B --> C[1. Classify + extract<br/>intent, object ID, phone, address]
  C --> D[2. Retrieve<br/>RAG on knowledge base<br/>filtered by intent]
  D --> E[3. Act – tools<br/>CRM lead · viewing slots<br/>repair ticket · escalate]
  E --> F[4. Draft reply<br/>only facts from sources<br/>+ AI disclosure]
  F --> G{5. Needs a person?}
  G -->|emergency, complaint,<br/>termination, low confidence,<br/>missing info| H[Slack review queue]
  G -->|no| I[Gmail draft]
```

## Results (40 labelled test e-mails, offline mode)
| Metric | Value |
|---|---|
| Intent accuracy | **97.5 %** (39/40) |
| Object ID / phone extraction | 100 % / 100 % |
| Emergency recall | **100 %** (3/3 escalated) |
| Sent to human review | 32.5 % |
| Reply drafts ready without review | 24 of 40 |

8 intents: viewing, rental application, repair, emergency, valuation/sale, termination, complaint, spam – German and English.
Full results: [`eval/results.md`](eval/results.md) · example inputs and outputs: [`docs/examples.md`](docs/examples.md)

⚠️ **Honest limits:** the rules and the test e-mails are both sample data, so 97.5 % shows the pipeline works – not real-world accuracy. The one error (M026: *"zum nächstmöglichen **Termin**"* → classified as viewing instead of termination) still reached a person because information was missing. For production: LLM mode, evaluated on real, anonymised e-mails.

![Intent accuracy per class](eval/results.png)

## Contents
| Folder | Content |
|---|---|
| `src/agent.py` | the agent: classify → retrieve → act → draft → review decision |
| `src/rag.py` | knowledge-base retrieval (TF-IDF char n-grams, one search per customer question, metadata filter by intent, sources cited) |
| `src/llm.py` | provider layer: offline · OpenAI · Anthropic, JSON output |
| `src/rules.py` | rule-based classification and regex extraction (offline mode + fallback if the API fails) |
| `src/tools.py` | tools: `create_crm_lead`, `propose_viewing_slots`, `create_repair_ticket`, `escalate` (SQLite stand-in for CRM / ticket system) |
| `src/api.py` | FastAPI webhook `POST /inbound` with shared-secret check, `GET /health` |
| `knowledge/` | 6 knowledge-base documents (German): viewings, applications, repairs, sale/valuation, contact/GDPR, termination |
| `data/` | 40 labelled sample e-mails (+ generator script) |
| `eval/` | evaluation script and results |
| `n8n/inbox_agent.json` | Gmail trigger → agent → spam label / Slack review queue / Gmail draft |
| `docs/governance.md` | EU AI Act (Art. 50 transparency), GDPR, human in the loop, fallback, secrets |
| `tests/` | 8 pytest tests (extraction, escalation, weekday slots, review rules, spam, AI disclosure, RAG, API secret) |

## Quick start
```bash
pip install -r requirements.txt
python src/agent.py "Guten Tag, ich möchte W-1042 besichtigen. Tel. 0660 1234567"
python eval/evaluate.py
pytest -q
uvicorn api:app --app-dir src --port 8000      # then POST to http://localhost:8000/inbound
```
With an LLM: copy `.env.example` → set `LLM_PROVIDER=openai` (or `anthropic`) and the API key.

## Design decisions
- **The agent never sends e-mails** – it writes drafts; a person sends them. Emergencies, complaints and terminations always go to a person.
- **Metadata filter in RAG**: after the intent is known, only the matching documents are searched – fewer wrong facts in answers.
- **Same output with or without LLM**: if the API fails, the rule-based path takes over, so no e-mail is lost.
- **AI disclosure in every reply** (EU AI Act Art. 50), checked by a test.

**Tech:** Python · scikit-learn (TF-IDF) · FastAPI · OpenAI / Anthropic API · n8n · SQLite · pytest

## License
MIT – see [LICENSE](LICENSE). Sample data only.

---

### 🇩🇪 Kurzfassung
Übungsprojekt: KI-Agent für das E-Mail-Postfach einer Immobilienverwaltung. Er erkennt das Anliegen (8 Kategorien), liest Objektnummer, Telefon und Adresse aus, beantwortet Fragen aus einer Wissensdatenbank (RAG), legt Leads und Reparaturtickets an, schlägt Besichtigungstermine vor und gibt Notfälle, Beschwerden und Kündigungen immer an eine Person weiter. Läuft als Webhook-API, angebunden über n8n an Gmail und Slack; offline oder mit OpenAI/Anthropic. Wissensdatenbank auf Deutsch, fiktive Daten.

**Author:** Abdelhamid Moltazim · Vienna
