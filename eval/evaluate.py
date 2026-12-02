"""Evaluate the agent on data/sample_emails.jsonl -> eval/results.json + eval/results.md
Run:  python eval/evaluate.py            (offline)
      LLM_PROVIDER=openai python eval/evaluate.py
"""
import collections
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agent import InboxAgent  # noqa: E402

msgs = [json.loads(l) for l in (ROOT / "data" / "sample_emails.jsonl").read_text(encoding="utf-8").splitlines()]
agent = InboxAgent(today=dt.date(2026, 12, 2))
rows, conf = [], collections.Counter()
for m in msgs:
    r = agent.handle(m)
    conf[(m["label_intent"], r.intent)] += 1
    rows.append({"id": m["id"], "true": m["label_intent"], "pred": r.intent, "conf": r.confidence,
                 "obj_ok": r.fields.get("object_id") == m["label_object_id"],
                 "phone_ok": (r.fields.get("phone") or None) == m["label_phone"],
                 "review": r.needs_review, "mode": r.mode})

n = len(rows)
intents = sorted({r["true"] for r in rows})
per_intent = {i: {"n": sum(r["true"] == i for r in rows),
                  "correct": sum(r["true"] == i and r["pred"] == i for r in rows)} for i in intents}
res = {
    "emails": n, "mode": rows[0]["mode"],
    "intent_accuracy": round(sum(r["true"] == r["pred"] for r in rows) / n, 3),
    "object_id_accuracy": round(sum(r["obj_ok"] for r in rows) / n, 3),
    "phone_accuracy": round(sum(r["phone_ok"] for r in rows) / n, 3),
    "emergency_recall": round(per_intent["emergency"]["correct"] / per_intent["emergency"]["n"], 3),
    "human_review_rate": round(sum(r["review"] for r in rows) / n, 3),
    "auto_ready_drafts": sum(not r["review"] and r["pred"] != "spam" for r in rows),
    "per_intent": per_intent,
    "errors": [r for r in rows if r["true"] != r["pred"]],
}
(ROOT / "eval" / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
md = ["| Metric | Value |", "|---|---|"] + [f"| {k.replace('_', ' ')} | {v} |" for k, v in res.items()
                                           if k not in ("per_intent", "errors")]
md += ["", "| Intent | E-mails | Correct |", "|---|---|---|"] + \
      [f"| {i} | {v['n']} | {v['correct']} |" for i, v in per_intent.items()]
md += ["", "**Misclassified:** " + (", ".join(f"{e['id']} ({e['true']} → {e['pred']})" for e in res["errors"]) or "none")]
(ROOT / "eval" / "results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
