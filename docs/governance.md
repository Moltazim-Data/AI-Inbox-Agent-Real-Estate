# Governance: EU AI Act, GDPR, human in the loop

| Topic | How the agent handles it |
|---|---|
| **AI Act risk class** | Customer-service assistant → *limited risk*: transparency duty (Art. 50). Not used for tenant selection or credit decisions – that would be **high risk** (Annex III). |
| **Transparency (Art. 50)** | Every reply draft ends with a note that it was prepared with an AI system and checked by the team; the test suite checks this. |
| **Human in the loop** | The agent never sends e-mails itself – it creates **drafts**. Emergencies, complaints, terminations, unclear intents, low confidence (< 0.7) and missing information always go to a person. |
| **Safe fallback** | If the LLM API fails, the rule-based path takes over, so no e-mail is lost. |
| **No invented facts** | Replies use only facts from the knowledge base (RAG); the sources are listed in every result. |
| **GDPR** | Data minimisation (only fields needed for the case), no training on customer e-mails, EU-hosted model or Azure OpenAI (EU region) for production, deletion on request (knowledge base `05_kontakt_datenschutz.md`). |
| **Secrets** | API keys and the webhook secret only from environment variables; the webhook rejects calls without the secret. |
| **Monitoring** | `eval/evaluate.py` on a labelled test set before every change; review rate and errors per intent tracked over time. |
