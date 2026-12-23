

import json
import os
import re
from typing import Any, Dict, List


SERVICE_KEYWORDS = {
    "AI/ML & Automation": [
        "ai", "llm", "ml", "machine learning", "nlp", "rag", "chatbot",
        "extraction", "pipeline", "automation", "openai", "ocr", "pdf"
    ],
    "Full-Stack Web": [
        "react", "next", "dashboard", "web", "frontend", "backend",
        "api", "rest", "e-commerce", "portal", "app"
    ],
    "Data & Cloud": [
        "postgres", "postgresql", "sql", "database", "analytics",
        "cloud", "aws", "devops", "docker", "etl", "warehouse"
    ],
}


def _detect_service_track(text: str) -> str:
    lower = text.lower()
    scores = {}
    for track, words in SERVICE_KEYWORDS.items():
        scores[track] = sum(1 for w in words if re.search(rf"\b{re.escape(w)}\b", lower))
    best_track = max(scores, key=scores.get)
    return best_track if scores[best_track] > 0 else "General Consulting"


def _estimate_score_and_tier(lead: Dict[str, Any]) -> Dict[str, Any]:
    msg = (lead.get("message") or "").strip()
    budget = (lead.get("budget") or "").lower()
    timeline = (lead.get("timeline") or "").lower()
    score = 35
    reasons: List[str] = []
    missing: List[str] = []

    if len(msg) >= 120:
        score += 20
        reasons.append("Detailed problem description provided.")
    elif len(msg) >= 50:
        score += 10
        reasons.append("Moderate context provided.")
    else:
        missing.append("Specific project goals, target users, and core features.")

    if any(sym in budget for sym in ["15,000", "20,000", "25,000", "30,000", "50,000"]):
        score += 25
        reasons.append("Strong budget signal for custom engineering.")
    elif any(sym in budget for sym in ["5,000", "8,000", "10,000"]):
        score += 15
        reasons.append("Defined mid-range budget.")
    else:
        missing.append("Approximate budget range.")

    if any(w in timeline for w in ["week", "month", "urgent", "asap", "q1", "q2"]):
        score += 15
        reasons.append("Clear delivery timeline stated.")
    else:
        missing.append("Target launch date or preferred timeline.")

    if "@" in (lead.get("email") or "") and "example.com" in (lead.get("email") or ""):
        score += 5
    elif lead.get("company") and lead.get("company").lower() != "stealth idea":
        score += 5

    score = max(10, min(98, score))
    if score >= 75:
        tier = "High"
    elif score >= 50:
        tier = "Medium"
    else:
        tier = "Low"

    return {"score": score, "tier": tier, "reasons": reasons, "missing": missing}


def _offline_analyze(lead: Dict[str, Any]) -> Dict[str, Any]:
    msg = lead.get("message", "")
    track = _detect_service_track(msg)
    eval_data = _estimate_score_and_tier(lead)
    name = lead.get("contact_name") or "there"
    company = lead.get("company") or "your team"

    questions = eval_data["missing"] or [
        "What systems or data sources should the solution integrate with?",
        "Who will be the primary end users and what does v1 success look like?"
    ]

    proposal = f"""Subject: Re: {track} Inquiry — {company} x Cynbit Technologies

Hi {name},

Thank you for reaching out to Cynbit Technologies regarding your requirements for {company}.

**Understanding of Your Need**
Based on your message, this looks like a strong fit for our **{track}** practice. We understand you are exploring a solution around:
> "{msg.strip()[:220]}{'...' if len(msg.strip()) > 220 else ''}"

**Proposed Initial Approach**
1. **Discovery & Architecture (Week 1):** Finalize requirements, data privacy/security constraints, and integration points.
2. **Core MVP Build:** Implement and validate the primary workflow with iterative check-ins.
3. **Testing, Deployment & Handover:** Deliver production-ready code with documentation and support.

**A Few Quick Questions Before Our Call**
""" + "\n".join([f"- {q}" for q in questions]) + """

**Note on Pricing & Timeline:** Final estimates and milestones will be confirmed after the discovery call.

Would you be available for a 25-minute call this week to walk through the scope?

Best regards,  
Cynbit Technologies Team  
*(Draft generated for human review)*"""

    return {
        "mode": "Offline Fallback Engine",
        "lead_score": eval_data["score"],
        "priority_tier": eval_data["tier"],
        "service_track": track,
        "budget_signal": lead.get("budget") or "Not specified",
        "timeline_signal": lead.get("timeline") or "Not specified",
        "qualification_reasons": eval_data["reasons"],
        "missing_info_questions": questions,
        "proposal_draft": proposal,
    }


def _openai_analyze(lead: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    prompt = f"""
You are an AI Lead Qualification & Proposal Draft Agent for Cynbit Technologies.
Analyze this inbound client lead and return ONLY valid JSON with these exact keys:
- lead_score (integer 0-100)
- priority_tier ("High", "Medium", or "Low")
- service_track (short label)
- budget_signal (string)
- timeline_signal (string)
- qualification_reasons (array of short strings)
- missing_info_questions (array of short clarifying questions)
- proposal_draft (concise, professional email draft marked for human review; do NOT commit to fixed pricing)

Lead Data:
Company: {lead.get("company")}
Contact: {lead.get("contact_name")}
Email: {lead.get("email")}
Budget: {lead.get("budget")}
Timeline: {lead.get("timeline")}
Message: {lead.get("message")}
"""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "Return strictly valid JSON only."},
            {"role": "user", "content": prompt},
        ],
    )
    data = json.loads(response.choices[0].message.content)
    data["mode"] = "OpenAI API (gpt-4o-mini)"
    return data


def qualify_lead(lead: Dict[str, Any], use_api: bool = False, api_key: str = "") -> Dict[str, Any]:
    """Qualify a lead using OpenAI API when enabled and available; otherwise use offline fallback."""
    resolved_key = (api_key or os.getenv("OPENAI_API_KEY", "")).strip()
    if use_api and resolved_key:
        try:
            return _openai_analyze(lead, resolved_key)
        except Exception as exc:
            fallback = _offline_analyze(lead)
            fallback["mode"] = f"Offline Fallback (API error: {type(exc).__name__})"
            return fallback
    return _offline_analyze(lead)