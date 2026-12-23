

# Technical Approach: Automated AI Lead Qualification & Proposal Draft Agent

## 1. System Architecture
The Proof of Concept follows a modular, offline-resilient architecture:
* **Presentation Layer (`app.py`):** Streamlit UI allowing reviewers to load sample leads, input custom inquiries, toggle API vs. Offline mode, inspect scoring signals, and download proposal drafts.
* **Agent Logic Layer (`agent.py`):** Encapsulates both the LLM-based structured extraction path (`gpt-4o-mini` with JSON mode) and a deterministic rule-based offline fallback engine.
* **Demo Data Layer (`sample_leads.json`):** Contains realistic high-, medium-, and low-priority inquiries for instant verification.

## 2. Qualification Schema
Both engines return a unified JSON structure:
* `lead_score` (0–100 integer)
* `priority_tier` (`High`, `Medium`, `Low`)
* `service_track` (e.g., `AI/ML & Automation`, `Full-Stack Web`, `Data & Cloud`)
* `qualification_reasons` (positive signals detected)
* `missing_info_questions` (clarifying questions for discovery calls)
* `proposal_draft` (structured email draft with human-review disclaimer)

## 3. Dual-Mode Reliability (API + Offline Fallback)
To prevent demo failures due to missing keys, rate limits, or network outages:
1. If **OpenAI API mode** is enabled and a valid key is provided, the agent calls `gpt-4o-mini` with `response_format={"type": "json_object"}` and low temperature (`0.2`).
2. If the key is absent, API mode is off, or any runtime exception occurs, execution seamlessly falls back to the **deterministic offline engine** using keyword matching, budget/timeline heuristics, and structured template synthesis.

## 4. Safety & Human-in-the-Loop Guardrails
* Drafts explicitly avoid committing to fixed pricing or binding delivery dates.
* No emails are sent automatically; the output is strictly a downloadable draft for human approval.