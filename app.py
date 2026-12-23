

import json
from pathlib import Path
import streamlit as st
from agent import qualify_lead

st.set_page_config(
    page_title="Cynbit AI — Lead Qualification Agent",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Clean Minimal Light Theme (Stripe / Linear style) ---
st.markdown(
    """
    <style>
        .stApp {
            background-color: #f8fafc;
            color: #0f172a;
        }
        [data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
        }
        .topbar {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1.15rem 1.5rem;
            margin-bottom: 1.25rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .topbar-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
        }
        .topbar-sub {
            font-size: 0.88rem;
            color: #64748b;
            margin-top: 0.15rem;
        }
        .status-chip {
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.3rem 0.7rem;
            border-radius: 999px;
            background: #f1f5f9;
            color: #334155;
            border: 1px solid #e2e8f0;
            white-space: nowrap;
        }
        .stat-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 0.9rem 1.05rem;
            height: 100%;
        }
        .stat-label {
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748b;
            margin-bottom: 0.3rem;
        }
        .stat-value {
            font-size: 1.25rem;
            font-weight: 700;
            color: #0f172a;
            line-height: 1.2;
        }
        .tier-pill {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .tier-high { background: #dcfce7; color: #166534; }
        .tier-medium { background: #fef3c7; color: #92400e; }
        .tier-low { background: #fee2e2; color: #991b1b; }
        div.stButton > button[kind="primary"] {
            background-color: #0f172a;
            color: #ffffff;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            padding: 0.55rem 1rem;
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #1e293b;
        }
        #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

SAMPLES_PATH = Path(__file__).parent / "sample_leads.json"
samples = json.loads(SAMPLES_PATH.read_text(encoding="utf-8")) if SAMPLES_PATH.exists() else []

# --- Sidebar ---
with st.sidebar:
    st.markdown("### Configuration")
    use_api = st.toggle("Use OpenAI API", value=False)
    api_key = ""
    if use_api:
        api_key = st.text_input("OpenAI API Key", type="password", placeholder="sk-...")
        st.caption("Falls back to offline engine automatically if key is missing.")
    else:
        st.caption("Running locally in **Offline Fallback Mode**.")

    st.divider()
    st.markdown("### Sample Inquiries")
    sample_labels = ["— Custom Input —"] + [f"{s['company']} ({s['contact_name']})" for s in samples]
    selected = st.selectbox("Prefill a demo lead:", sample_labels)

preset = {}
if selected != "— Custom Input —":
    preset = samples[sample_labels.index(selected) - 1]

mode_label = "OpenAI API" if (use_api and api_key.strip()) else "Offline Fallback"

# --- Clean Top Bar ---
st.markdown(
    f"""
    <div class="topbar">
        <div>
            <div class="topbar-title">Cynbit AI Lead Qualification & Proposal Agent</div>
            <div class="topbar-sub">Internal Human-in-the-Loop copilot for inbound B2B inquiry triage</div>
        </div>
        <div class="status-chip">Engine: {mode_label}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Main Two-Column Workspace ---
col_left, col_right = st.columns([1, 1.15], gap="large")

with col_left:
    with st.container(border=True):
        st.markdown("**1. Inbound Lead Details**")
        with st.form("lead_form", border=False):
            company = st.text_input("Company", value=preset.get("company", ""), placeholder="e.g., FinEdge Analytics")
            contact_name = st.text_input("Contact Name", value=preset.get("contact_name", ""), placeholder="e.g., Rohan Kulkarni")
            email = st.text_input("Work Email", value=preset.get("email", ""), placeholder="name@company.com")
            c1, c2 = st.columns(2)
            with c1:
                budget = st.text_input("Budget", value=preset.get("budget", ""), placeholder="$15,000 - $25,000")
            with c2:
                timeline = st.text_input("Timeline", value=preset.get("timeline", ""), placeholder="6-8 weeks")
            message = st.text_area(
                "Inquiry Message",
                value=preset.get("message", ""),
                height=145,
                placeholder="Paste the client's inquiry email or message...",
            )
            submitted = st.form_submit_button("Qualify Lead & Draft Proposal", type="primary", use_container_width=True)

with col_right:
    st.markdown("**2. Qualification Result**")
    if submitted:
        if not message.strip():
            st.warning("Please enter an inquiry message first.")
        else:
            lead = {
                "company": company,
                "contact_name": contact_name,
                "email": email,
                "budget": budget,
                "timeline": timeline,
                "message": message,
            }
            with st.spinner("Analyzing inquiry..."):
                result = qualify_lead(lead, use_api=use_api, api_key=api_key)

            tier = result["priority_tier"]
            tier_cls = {"High": "tier-high", "Medium": "tier-medium", "Low": "tier-low"}.get(tier, "tier-medium")

            k1, k2, k3 = st.columns([0.9, 0.85, 1.35])
            with k1:
                st.markdown(
                    f"""<div class="stat-card"><div class="stat-label">Lead Score</div>
                    <div class="stat-value">{result['lead_score']}<span style="font-size:0.85rem;color:#64748b;font-weight:500;"> / 100</span></div></div>""",
                    unsafe_allow_html=True,
                )
            with k2:
                st.markdown(
                    f"""<div class="stat-card"><div class="stat-label">Priority</div>
                    <div style="margin-top:0.2rem;"><span class="tier-pill {tier_cls}">{tier}</span></div></div>""",
                    unsafe_allow_html=True,
                )
            with k3:
                st.markdown(
                    f"""<div class="stat-card"><div class="stat-label">Service Track</div>
                    <div class="stat-value" style="font-size:1.05rem;">{result['service_track']}</div></div>""",
                    unsafe_allow_html=True,
                )

            st.write("")
            with st.container(border=True):
                tab1, tab2, tab3 = st.tabs(["Proposal Draft", "Signals & Questions", "Raw JSON"])
                with tab1:
                    st.text_area("Draft", value=result["proposal_draft"], height=280, label_visibility="collapsed")
                    st.download_button(
                        "Download Draft (.txt)",
                        data=result["proposal_draft"],
                        file_name=f"proposal_{company.lower().replace(' ', '_') or 'lead'}.txt",
                        mime="text/plain",
                    )
                with tab2:
                    if result.get("qualification_reasons"):
                        st.markdown("**Positive Signals**")
                        for r in result["qualification_reasons"]:
                            st.markdown(f"- {r}")
                    st.markdown("**Clarifying Questions for Discovery Call**")
                    for q in result.get("missing_info_questions", []):
                        st.markdown(f"- {q}")
                with tab3:
                    st.json(result)
    else:
        with st.container(border=True):
            st.info("Pick a sample inquiry from the sidebar or fill in the form, then click **Qualify Lead & Draft Proposal**.")