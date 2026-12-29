"""Deterministic, explainable email triage. No email content leaves this laptop."""
from __future__ import annotations

import re

URGENCY = ("low", "normal", "high", "critical")
RISK = ("none", "low", "medium", "high")
ACTION = ("none", "review", "reply", "meeting", "deadline", "payment", "verify")

_PATTERNS = {
    "credential_request": re.compile(
        r"\b(?:share|send|reply with|provide|enter|confirm|verify|submit|tell us|give us)\b"
        r".{0,80}\b(password|passcode|one[- ]time password|otp|verification code|login code|recovery code)\b"
        r"|\b(password|passcode|one[- ]time password|otp|verification code|login code|recovery code)\b"
        r".{0,80}\b(?:share|send|reply with|provide|enter|confirm|verify|submit|tell us|give us)\b", re.I),
    "money_scam": re.compile(
        r"\b(?:buy|purchase|send|pay|wire|transfer|claim|pay(?:ment)? immediately)\b"
        r".{0,80}\b(gift cards?|wire transfer|crypto(?:currency)?|money|prize fee|claim fee)\b"
        r"|\b(gift cards?|wire transfer|crypto(?:currency)?|money|prize fee|claim fee)\b"
        r".{0,80}\b(?:buy|purchase|send|pay|wire|transfer|claim)\b", re.I),
    "account_threat": re.compile(r"\b(account (?:will be |has been )?(?:suspended|blocked|closed|compromised)|verify your account|unusual sign[- ]?in)\b", re.I),
    "auth_fail": re.compile(r"\b(?:dmarc|spf|dkim)=fail(?:\b|\s)", re.I),
    "reply_to": re.compile(r"\breply[- ]to (?:domain )?(?:differs|mismatch|does not match)\b", re.I),
    "urgent": re.compile(r"\b(urgent|immediately|right away|asap|action required|respond today)\b", re.I),
    "critical": re.compile(r"\b(service outage|production down|security incident|account compromised|emergency)\b", re.I),
    "deadline": re.compile(r"\b(deadline|due (?:today|tomorrow|on|by)|submit by|last date|expires? (?:today|tomorrow))\b", re.I),
    "meeting": re.compile(r"\b(meeting|calendar invite|interview|appointment|schedule a call)\b", re.I),
    "reply": re.compile(r"\b(please reply|please respond|let me know|confirm (?:whether|if|your)|can you share)\b", re.I),
    "payment": re.compile(r"\b(invoice|payment|bill due|renewal charge|amount due)\b", re.I),
    "verify": re.compile(r"\b(verify|confirm your identity|review your account|check this request)\b", re.I),
    "promo": re.compile(r"\b(unsubscribe|newsletter|% off|discount|sale ends|limited offer)\b", re.I),
}


def classify_email(subject="", body="", flags=None, auth_results="", from_address=""):
    """Return independent urgency, risk, action and confidence dimensions."""
    flags = [str(x) for x in (flags or [])]
    text = f"{subject}\n{body[:5000]}"
    auth = str(auth_results or "")
    evidence = []

    critical = bool(_PATTERNS["critical"].search(text))
    urgent = bool(_PATTERNS["urgent"].search(text))
    deadline = bool(_PATTERNS["deadline"].search(text))
    promo = bool(_PATTERNS["promo"].search(text))
    if critical:
        urgency, urgency_evidence = "critical", "critical incident wording"
    elif urgent or deadline:
        urgency, urgency_evidence = "high", "explicit urgency or deadline"
    elif promo:
        urgency, urgency_evidence = "low", "promotional wording"
    else:
        urgency, urgency_evidence = "normal", "no clear time pressure"
    evidence.append(urgency_evidence)

    credential = bool(_PATTERNS["credential_request"].search(text))
    money_scam = bool(_PATTERNS["money_scam"].search(text))
    account_threat = bool(_PATTERNS["account_threat"].search(text))
    auth_fail = bool(_PATTERNS["auth_fail"].search(auth)) or any(
        re.search(r"\b(?:DMARC|SPF|DKIM)\b.*\bfail", flag, re.I) for flag in flags
    )
    reply_mismatch = any("reply-to" in flag.lower() and ("differs" in flag.lower() or "mismatch" in flag.lower()) for flag in flags)
    if credential or money_scam or account_threat:
        risk = "high"
        evidence.append("credential, account-threat or money-request signal")
    elif auth_fail or reply_mismatch:
        risk = "medium"
        evidence.append("sender authentication or reply-address anomaly")
    elif re.search(r"https?://", text, re.I) and _PATTERNS["verify"].search(text):
        risk = "low"
        evidence.append("verification request containing a link")
    else:
        risk = "none"

    if _PATTERNS["payment"].search(text):
        action = "payment"
    elif deadline:
        action = "deadline"
    elif _PATTERNS["meeting"].search(text):
        action = "meeting"
    elif _PATTERNS["reply"].search(text):
        action = "reply"
    elif _PATTERNS["verify"].search(text):
        action = "verify"
    elif risk != "none":
        action = "review"
    else:
        action = "none"

    # Confidence reflects strength and agreement of explicit signals, not truth probability.
    confidence = 0.58
    if urgency in ("high", "critical"):
        confidence += 0.12
    if risk == "high":
        confidence += 0.20
    elif risk == "medium":
        confidence += 0.12
    if action != "none":
        confidence += 0.06
    if not subject and not body:
        confidence = 0.25
    confidence = round(min(0.98, confidence), 2)
    return {
        "urgency": urgency,
        "risk": risk,
        "action": action,
        "confidence": confidence,
        "evidence": evidence,
        "classification_source": "rules",
    }
