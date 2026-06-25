"""Rule-based ticket classifier (prototype).

This is the single seam where the classification logic lives. To make the
system AI-driven later, swap the body of `classify()` for a Claude API call
that returns the same dict shape — nothing else in the app needs to change.
"""

import re

PRIORITY_LABELS = {
    "P0": "Critical",
    "P1": "High",
    "P2": "Medium",
    "P3": "Low",
}

# Currency amounts like "€15k/hour" or "$2,000".
_MONEY_RE = re.compile(r"[€$£]\s?[\d.,]+\s?k?(?:/\s?(?:hour|hr|day))?", re.I)
# Numbers attached to people, e.g. "2,000 customers", "500+ employees".
_AFFECTED_RE = re.compile(r"([\d.,]+\+?)\s+(customers|users|employees|hires)", re.I)


def _find(text, *needles):
    return any(n in text for n in needles)


def _extract_signals(text):
    money = _MONEY_RE.search(text)
    affected = _AFFECTED_RE.search(text)
    return {
        "revenue_impact": money.group(0).strip() if money else None,
        "customers_affected": affected.group(0).strip() if affected else None,
        "deadline": _find(text, "before end of quarter", "end of quarter",
                          "starting monday", "deadline", "by monday"),
        "customer_facing": _find(text, "customer", "customers"),
        "outage": _find(text, "500 error", "outage", "locked out",
                        "no users can log in", "returning 500", "down"),
        "escalation": _find(text, "escalat", "urgent", " vp"),
        "regression": _find(text, "regression", "used to") and _find(text, "now"),
    }


def _classify_team(text):
    if _find(text, "onboard", "provision", "new hire", "new employee",
             "sso", "locked out", "idp", "saml", "access"):
        return "IT"
    if _find(text, "api gateway", "rate limit", "req/min", "endpoint",
             "infrastructure"):
        return "Platform"
    return "Development"


def _classify_type(text, sig):
    if sig["outage"]:
        return "Incident"
    if sig["regression"]:
        return "Regression"
    if _find(text, "provision", "onboard", "new hire", "new employee"):
        return "Service Request"
    if _find(text, "request:", "add ", "feature", "dark mode", "not urgent"):
        return "Feature Request"
    if _find(text, "question", "can we", "can i"):
        return "Question"
    return "Bug"


def _classify_priority(text, sig):
    large_scale = bool(sig["revenue_impact"]) or _find(
        text, "all endpoints", "500+", "2,000", "no users can log in")
    if sig["outage"] and large_scale:
        return "P0"
    if (sig["customer_facing"] and sig["regression"]) or (
        _find(text, "billing", "invoice", "revenue")
        and (sig["escalation"] or sig["deadline"])
    ):
        return "P1"
    if _find(text, "request:", "add ", "feature", "dark mode", "not urgent",
             "question", "can we"):
        return "P3"
    return "P2"


def _rationale(team, ttype, priority, sig):
    bits = []
    if sig["outage"]:
        bits.append("active outage")
    if sig["revenue_impact"]:
        bits.append(f"revenue impact {sig['revenue_impact']}")
    if sig["customers_affected"]:
        bits.append(f"{sig['customers_affected']} affected")
    if sig["escalation"]:
        bits.append("escalated")
    if sig["deadline"]:
        bits.append("has deadline")
    if sig["customer_facing"] and not sig["outage"]:
        bits.append("customer-facing")
    if not bits:
        bits.append(f"{ttype.lower()} for {team}")
    return f"{PRIORITY_LABELS[priority]}: " + ", ".join(bits) + "."


def classify(ticket):
    """Classify one ticket dict -> classification dict."""
    text = f"{ticket.get('subject', '')} {ticket.get('body', '')}".lower()
    sig = _extract_signals(text)
    team = _classify_team(text)
    ttype = _classify_type(text, sig)
    priority = _classify_priority(text, sig)
    return {
        **ticket,
        "team": team,
        "type": ttype,
        "priority": priority,
        "priority_label": PRIORITY_LABELS[priority],
        "signals": sig,
        "rationale": _rationale(team, ttype, priority, sig),
    }