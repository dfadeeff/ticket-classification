"""Simple FastAPI backend for the ticket classification prototype."""

import json
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from classifier import classify

app = FastAPI(title="Ticket Classifier (prototype)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _load_tickets():
    path = os.path.join(os.path.dirname(__file__), "tickets.json")
    with open(path) as f:
        return json.load(f)


class TicketIn(BaseModel):
    subject: str
    body: str = ""


@app.get("/api/tickets")
def get_tickets():
    """Return all sample tickets, classified."""
    return [classify(t) for t in _load_tickets()]


@app.post("/api/classify")
def classify_one(ticket: TicketIn):
    """Classify a single pasted ticket."""
    return classify({"id": "T-new", "subject": ticket.subject, "body": ticket.body})