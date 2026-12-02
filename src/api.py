"""Webhook API for the agent (called by n8n, Make, Power Automate or a mail server).

Run:  uvicorn api:app --app-dir src --port 8000
POST /inbound  {"id","sender","subject","body"}  -> agent result as JSON
"""
import hmac
import os
from dataclasses import asdict

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from agent import InboxAgent

app = FastAPI(title="AI Inbox Agent", version="1.0")
agent = InboxAgent()
SECRET = os.getenv("WEBHOOK_SECRET", "")


class Email(BaseModel):
    id: str
    sender: str
    subject: str = ""
    body: str


@app.get("/health")
def health():
    return {"status": "ok", "llm": agent.llm.provider, "kb_chunks": len(agent.kb.chunks)}


@app.post("/inbound")
def inbound(email: Email, x_webhook_secret: str = Header(default="")):
    if SECRET and not hmac.compare_digest(x_webhook_secret, SECRET):
        raise HTTPException(status_code=401, detail="invalid webhook secret")
    return asdict(agent.handle(email.model_dump()))
