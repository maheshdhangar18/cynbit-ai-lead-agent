
# Automated AI Lead Qualification & Proposal Draft Agent

**Cynbit Technologies — AI/ML Engineer Intern Technical Assessment**  
**Author:** Mahesh Dhangar (`maheshdhangar18`)

## Overview
A Human-in-the-Loop (HITL) Streamlit Proof of Concept that triages inbound B2B client inquiries, scores lead fit (0–100), identifies missing requirements, and drafts a structured initial proposal email—with both **OpenAI API** support and a **zero-key offline fallback engine**.

## Deliverables Included
- `AI_Opportunity_Report.md` — Business problem, AI opportunity, impact, and pilot KPIs
- `Technical_Approach.md` — Architecture, JSON schema, fallback design, and guardrails
- `app.py` / `agent.py` — Working Python + Streamlit Proof of Concept

## Local Setup
```bash
git clone [https://github.com/maheshdhangar18/cynbit-ai-lead-agent.git](https://github.com/maheshdhangar18/cynbit-ai-lead-agent.git)
cd cynbit-ai-lead-agent
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py