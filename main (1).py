import os
import json
import anthropic
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="QueueStorm Ticket Sorter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,       # must be False when allow_origins=["*"]
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


# ---------- schemas ----------

class TicketRequest(BaseModel):
    ticket_id: str
    channel: Optional[str] = None
    locale: Optional[str] = None
    message: str


class TicketResponse(BaseModel):
    ticket_id: str
    case_type: str
    severity: str
    department: str
    agent_summary: str
    human_review_required: bool
    confidence: float


# ---------- prompt ----------

SYSTEM_PROMPT = """You are a CRM ticket classifier for a digital finance company.
Classify the customer message and respond ONLY with a valid JSON object — no explanation, no markdown.

case_type must be one of:
  wrong_transfer        — money sent to wrong recipient
  payment_failed        — transaction failed, balance may be deducted
  refund_request        — customer asking for a refund
  phishing_or_social_engineering — suspicious calls, SMS, someone asking for PIN/OTP/password
  other                 — anything else

severity must be one of: low, medium, high, critical

department must be one of:
  customer_support      — for: other, low-severity refund_request
  dispute_resolution    — for: wrong_transfer, contested refund_request
  payments_ops          — for: payment_failed
  fraud_risk            — for: phishing_or_social_engineering

agent_summary: one or two neutral sentences describing the ticket.
CRITICAL SAFETY RULE: NEVER ask or suggest the customer to share their PIN, OTP, password, or full card number.

human_review_required: true if severity is critical OR case_type is phishing_or_social_engineering

confidence: float between 0 and 1

Respond with ONLY this JSON shape:
{
  "case_type": "...",
  "severity": "...",
  "department": "...",
  "agent_summary": "...",
  "human_review_required": true/false,
  "confidence": 0.0
}"""


# ---------- endpoints ----------

@app.get("/")
def root():
    return {"status": "ok", "service": "QueueStorm"}


@app.get("/health")
def health():
    return {"status": "ok", "service": "QueueStorm Ticket Sorter"}


@app.post("/sort-ticket", response_model=TicketResponse)
def sort_ticket(req: TicketRequest):
    user_msg = f"Customer message: {req.message}"
    if req.channel:
        user_msg += f"\nChannel: {req.channel}"
    if req.locale:
        user_msg += f"\nLocale: {req.locale}"

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )

    raw = response.content[0].text.strip()
    # strip accidental markdown fences
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    data = json.loads(raw)

    return TicketResponse(
        ticket_id=req.ticket_id,
        case_type=data["case_type"],
        severity=data["severity"],
        department=data["department"],
        agent_summary=data["agent_summary"],
        human_review_required=data["human_review_required"],
        confidence=data["confidence"],
    )
