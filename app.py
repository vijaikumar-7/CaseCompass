from src.llm_helper import ask_packet, explain_decision
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import uuid
import os

from src.storage import get_all_cases, get_case, get_documents_for_case, get_audit_trail, clear_db, save_document, save_case
from src.data_generator import generate_demo_data
from src.utils import Case, Document
from src.parser import parse_file
from src.classifier import classify_document
from src.extractor import extract_fields
from src.scoring import score_case
from src.audit import log_event
from src.rules_manager import load_rules, save_rules, reset_to_defaults
from src.exports import generate_missing_doc_request, export_case_report, export_case_json
from src.what_if import simulate_what_if

# -------------------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------------------
st.set_page_config(
    page_title="CaseCompass AI",
    layout="wide",
    initial_sidebar_state="collapsed" if not st.session_state.get('app_loaded', False) else "expanded"
)

# -------------------------------------------------------------
# INTRO SCREEN LOGIC
# -------------------------------------------------------------
if 'app_loaded' not in st.session_state:
    st.session_state.app_loaded = False

# -------------------------------------------------------------
# AI COPILOT SESSION STATE
# -------------------------------------------------------------
if "ai_last_case_id" not in st.session_state:
    st.session_state.ai_last_case_id = None

if "ai_packet_answer" not in st.session_state:
    st.session_state.ai_packet_answer = None

if "ai_decision_explanation" not in st.session_state:
    st.session_state.ai_decision_explanation = None

if "ai_last_question" not in st.session_state:
    st.session_state.ai_last_question = ""

if not st.session_state.app_loaded:
    st.markdown("""
    <style>
        /* Hide all default Streamlit elements during intro */
        [data-testid="stSidebar"] { display: none !important; }
        [data-testid="collapsedControl"] { display: none !important; }
        [data-testid="stHeader"] { display: none !important; }
        
        body { background-color: #0e1117; }
        
        .intro-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 90vh;
            color: #ffffff;
            font-family: "IBM Plex Mono", "Courier New", monospace;
        }
        
        .typewriter h1 {
            overflow: hidden; 
            border-right: .15em solid #ffffff; 
            white-space: nowrap; 
            margin: 0 auto; 
            letter-spacing: .15em; 
            animation: 
                typing 2s steps(14, end),
                blink-caret .75s step-end infinite;
            font-size: 3rem;
            font-weight: 700;
        }
        
        .subtitle {
            margin-top: 1rem;
            font-size: 1rem;
            color: #888888;
            opacity: 0;
            animation: fadeIn 1s forwards;
            animation-delay: 2.2s; 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }
        
        @keyframes typing {
            from { width: 0 }
            to { width: 100% }
        }
        
        @keyframes blink-caret {
            from, to { border-color: transparent }
            50% { border-color: #ffffff; }
        }
        
        @keyframes fadeIn {
            to { opacity: 1; }
        }
    </style>
    <div class="intro-container">
        <div class="typewriter">
            <h1>CASECOMPASS AI</h1>
        </div>
        <div class="subtitle">Guided mortgage intake, prioritization, and compliance insights</div>
    </div>
    """, unsafe_allow_html=True)
    
    time.sleep(3.5)
    st.session_state.app_loaded = True
    st.rerun()

# -------------------------------------------------------------
# GLOBAL STYLING
# -------------------------------------------------------------
st.markdown("""
<style>
    /* Global Variables */
    :root {
        --primary-accent: #3b82f6; 
        --bg-dark: #0e1117;
        --card-bg: #1e222b;
        --text-main: #e2e8f0;
        --text-muted: #94a3b8;
    }
    
    /* Typography Overrides */
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        color: var(--text-main);
    }
    
    /* Wordmarks */
    .brand-wordmark {
        font-family: "IBM Plex Mono", "Courier New", monospace;
        font-weight: 700;
        letter-spacing: 0.1em;
        color: #ffffff;
    }
    .brand-wordmark-sidebar {
        font-size: 1.5rem;
        margin-bottom: 0px;
        padding-bottom: 0px;
    }
    .brand-subtitle {
        font-size: 0.75rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 5px;
        margin-bottom: 30px;
    }
    
    /* KPI Cards */
    .kpi-container {
        display: flex;
        gap: 15px;
        margin-bottom: 30px;
    }
    .kpi-card {
        background-color: var(--card-bg);
        padding: 24px;
        border-radius: 8px;
        border: 1px solid #334155;
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .kpi-title { 
        font-size: 13px; 
        color: var(--text-muted); 
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
        font-weight: 600;
    }
    .kpi-value { 
        font-size: 32px; 
        color: #ffffff; 
        font-weight: 300; 
        font-family: "IBM Plex Mono", "Courier New", monospace;
    }
    
    /* Tabs styling override */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 1px solid #334155;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 0;
        color: var(--text-muted);
        font-weight: 500;
        font-size: 15px;
        padding-top: 10px;
        padding-bottom: 15px;
        border-bottom: 2px solid transparent;
    }
    .stTabs [aria-selected="true"] {
        color: #ffffff;
        border-bottom-color: var(--primary-accent);
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 4px;
        border: 1px solid #334155;
        font-weight: 500;
        letter-spacing: 0.02em;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        border-color: var(--primary-accent);
        color: var(--primary-accent);
    }
    
    /* Specific Headers */
    h1, h2, h3 {
        font-weight: 600 !important;
        letter-spacing: -0.01em;
    }
    h3 {
        margin-bottom: 25px !important;
    }
    
    hr {
        border-top: 1px solid #334155;
        margin: 30px 0;
    }
    
    /* Info / Success / Error Blocks */
    .info-box {
        background-color: rgba(59, 130, 246, 0.1);
        border-left: 3px solid var(--primary-accent);
        padding: 16px;
        border-radius: 0 4px 4px 0;
        margin-bottom: 20px;
        font-size: 14px;
        line-height: 1.5;
    }
    .error-box {
        background-color: rgba(239, 68, 68, 0.1);
        border-left: 3px solid #ef4444;
        padding: 16px;
        border-radius: 0 4px 4px 0;
        margin-bottom: 20px;
        font-size: 14px;
        line-height: 1.5;
    }
    .success-box {
        background-color: rgba(16, 185, 129, 0.1);
        border-left: 3px solid #10b981;
        padding: 16px;
        border-radius: 0 4px 4px 0;
        margin-bottom: 20px;
        font-size: 14px;
        line-height: 1.5;
    }
    
    /* Dataframes Fixes */
    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# SIDEBAR
# -------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand-wordmark brand-wordmark-sidebar">CASECOMPASS AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Guided mortgage intake,<br>prioritization, and compliance insights</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button("Load Demo Cases", use_container_width=True):
        with st.spinner("Generating synthetic packets..."):
            generate_demo_data(15)
        st.success("Loaded cases successfully.", icon="✅")
        time.sleep(0.5)
        st.rerun()
        
    if st.button("Clear All Data", use_container_width=True):
        clear_db()
        st.success("Database initialized.", icon="✅")
        time.sleep(0.5)
        st.rerun()

    st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)
    st.markdown("### Process New Packet")
    uploaded_files = st.file_uploader("Upload Borrow Documents (PDF, PNG)", accept_multiple_files=True, label_visibility="collapsed")
    
    if st.button("Submit Case", type="primary", use_container_width=True):
        if uploaded_files:
            with st.spinner("Processing Documents..."):
                case_id = str(uuid.uuid4())
                case = Case(case_id=case_id)
                log_event(case_id, "CASE_CREATED", "Manual packet upload started")
                
                docs_processed = []
                all_fields = {}
                total_conf = 0.0
                docs_received = set()
                
                for f in uploaded_files:
                    doc_id = str(uuid.uuid4())
                    parsed = parse_file(f.read(), f.name)
                    doc_type = classify_document(f.name, parsed['text'])
                    extracted, evidence = extract_fields(parsed['text'], doc_type)
                    
                    doc = Document(
                        doc_id=doc_id,
                        case_id=case_id,
                        filename=f.name,
                        doc_type=doc_type,
                        extracted_text=parsed['text'],
                        extraction_confidence=parsed['confidence'],
                        parsed_fields=extracted,
                        source_evidence=evidence
                    )
                    log_event(case_id, "DOC_PROCESSED", f"Processed {f.name} as {doc_type}")
                    save_document(doc)
                    
                    docs_processed.append(doc)
                    docs_received.add(doc_type)
                    total_conf += parsed['confidence']
                    all_fields.update(extracted)
                    
                case.documents_received = list(docs_received)
                case.extraction_confidence_avg = total_conf / len(uploaded_files)
                case.borrower_name = all_fields.get('borrower_name', 'Unknown')
                case.loan_number = all_fields.get('loan_number', 'Unknown')
                case.property_address = all_fields.get('property_address', 'Unknown')
                case.hardship_reason = all_fields.get('hardship_reason', 'Unknown')
                case.delinquency_amount = float(all_fields.get('delinquency_amount', 0.0))
                
                from src.inconsistency import detect_inconsistencies
                case.inconsistencies = detect_inconsistencies(case, docs_processed)
                
                case = score_case(case)
                log_event(case_id, "CASE_SCORED", "AI Scoring and Prioritization complete")
                save_case(case)
                
            st.success(f"Case {case_id[:8]} processed.", icon="✅")
            time.sleep(1)
            st.rerun()
        else:
            st.warning("Please attach files before submitting.", icon="⚠️")

# -------------------------------------------------------------
# FETCH DATA
# -------------------------------------------------------------
cases = get_all_cases()
df = pd.DataFrame([c.__dict__ for c in cases]) if cases else pd.DataFrame()

if not df.empty:
    df['missing_count'] = df['required_docs_missing'].apply(len)
    df['docs_received'] = df['documents_received'].apply(lambda x: ", ".join(x))
    df['missing_docs'] = df['required_docs_missing'].apply(lambda x: ", ".join(x))

# -------------------------------------------------------------
# HEADER
# -------------------------------------------------------------
st.markdown('<div class="brand-wordmark" style="font-size: 2.2rem; margin-bottom: 5px;">CASECOMPASS AI</div>', unsafe_allow_html=True)
st.markdown('<div class="brand-subtitle" style="margin-bottom: 25px; margin-top: 0px;">Operations Intelligence Platform</div>', unsafe_allow_html=True)

# -------------------------------------------------------------
# TABS
# -------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Dashboard", 
    "Case Queue", 
    "Case Review", 
    "Rules & Audit", 
    "Business Impact"
])

# -------------------------------------------------------------
# TAB 1: DASHBOARD
# -------------------------------------------------------------
with tab1:
    st.markdown("### Operations Dashboard")
    
    if df.empty:
        st.info("No cases in the system. Load sample data from the sidebar.", icon="ℹ️")
    else:
        total_cases = len(df)
        high_priority = len(df[df.priority_bucket == 'High'])
        avg_complete = int(df.completeness_score.mean())
        avg_conf = int(df.extraction_confidence_avg.mean() * 100)
        
        st.markdown(f"""
        <div class="kpi-container">
            <div class="kpi-card">
                <div class="kpi-title">Active Cases</div>
                <div class="kpi-value">{total_cases}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">High Priority</div>
                <div class="kpi-value" style="color: #ef4444;">{high_priority}</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">Avg Completeness</div>
                <div class="kpi-value">{avg_complete}%</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-title">AI Confidence</div>
                <div class="kpi-value">{avg_conf}%</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        c1, c2 = st.columns(2)
        with c1:
            fig1 = px.pie(
                df,
                names='priority_bucket',
                color='priority_bucket',
                color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#10b981"},
                hole=0.55
            )
            fig1.update_layout(
                title="Queue Volume by Level",
                title_font_size=15,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0')
            )
            st.plotly_chart(fig1, use_container_width=True)
            
        with c2:
            missing_series = df.explode('required_docs_missing')['required_docs_missing'].value_counts()
            missing_df = pd.DataFrame({'Doc Type': missing_series.index, 'Count': missing_series.values})
            fig2 = px.bar(missing_df, x='Count', y='Doc Type', orientation='h', color_discrete_sequence=['#3b82f6'])
            fig2.update_layout(
                title="Top Missing Documents",
                yaxis={'categoryorder': 'total ascending'},
                title_font_size=15,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0')
            )
            st.plotly_chart(fig2, use_container_width=True)

# -------------------------------------------------------------
# TAB 2: CASE QUEUE
# -------------------------------------------------------------
with tab2:
    st.markdown("### Analyst Case Queue")
    
    if not df.empty:
        col1, col2 = st.columns(2)
        filter_priority = col1.selectbox("Filter by Priority Level", ["All Priority Levels", "High", "Medium", "Low"], label_visibility="collapsed")
        filter_sla = col2.selectbox("Filter by SLA Status", ["All SLA Levels", "Healthy", "Watch", "Overdue"], label_visibility="collapsed")
        
        display_df = df.copy()
        if filter_priority != "All Priority Levels":
            display_df = display_df[display_df.priority_bucket == filter_priority]
        if filter_sla != "All SLA Levels":
            display_df = display_df[display_df.sla_status == filter_sla]
            
        display_df = display_df[['case_id', 'borrower_name', 'priority_bucket', 'completeness_score', 'sla_status', 'analyst_status', 'missing_count', 'recommended_next_action']]
        display_df.columns = ['ID', 'Borrower', 'Priority', 'Score', 'SLA', 'Status', 'Missing', 'Recommendation']
        display_df['ID'] = display_df['ID'].apply(lambda x: str(x)[:8])
        
        st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("No cases available in the queue.", icon="ℹ️")

# -------------------------------------------------------------
# TAB 3: CASE REVIEW
# -------------------------------------------------------------
with tab3:
    st.markdown("### Copilot Analytics & Review")
    
    if not df.empty:
        selected_case_id = st.selectbox(
            "Select Case Identifier",
            df['case_id'].tolist(),
            format_func=lambda x: f"ID: {x[:8]} | Borrower: {df[df.case_id == x]['borrower_name'].values[0]}"
        )
        
        case_data = get_case(selected_case_id)
        docs = get_documents_for_case(selected_case_id)
        audit = get_audit_trail(selected_case_id)

        # Reset AI Copilot state when switching cases
        if st.session_state.ai_last_case_id != selected_case_id:
            st.session_state.ai_last_case_id = selected_case_id
            st.session_state.ai_packet_answer = None
            st.session_state.ai_decision_explanation = None
            st.session_state.ai_last_question = ""
        
        if case_data:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"#### {case_data.borrower_name}")
                st.markdown(
                    f"<span style='color: var(--text-muted); font-size: 14px;'>Loan Number: {case_data.loan_number} &nbsp;|&nbsp; Property: {case_data.property_address}</span>",
                    unsafe_allow_html=True
                )
                sla_color = "#10b981" if case_data.sla_status == "Healthy" else "#f59e0b" if case_data.sla_status == "Watch" else "#ef4444"
                st.markdown(
                    f"<span style='color: {sla_color}; font-size: 12px; font-weight: 600; padding: 2px 6px; border: 1px solid {sla_color}; border-radius: 4px;'>SLA: {case_data.sla_status} ({case_data.case_age_days} days)</span>",
                    unsafe_allow_html=True
                )

            with col2:
                pctcolor = "#ef4444" if case_data.priority_bucket == "High" else "#f59e0b" if case_data.priority_bucket == "Medium" else "#10b981"
                st.markdown(f"""
                <div style='border: 1px solid {pctcolor}; padding: 12px; border-radius: 6px; text-align: center; background-color: rgba({int(pctcolor[1:3], 16)}, {int(pctcolor[3:5], 16)}, {int(pctcolor[5:7], 16)}, 0.1);'>
                    <div style='font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 600; letter-spacing: 0.05em;'>Priority Level</div>
                    <div style='font-size: 20px; font-weight: 600; color: {pctcolor};'>{case_data.priority_bucket} ({int(case_data.priority_score)})</div>
                </div>
                """, unsafe_allow_html=True)
                
            st.divider()
            
            crtab1, crtab2, crtab3, crtab4, crtab5 = st.tabs([
                "Analysis & Evidence",
                "Analyst Workspace",
                "What-If Simulator",
                "Exports & Requests",
                "AI Copilot"
            ])
            
            with crtab1:
                r1c1, r1c2 = st.columns(2)
                with r1c1:
                    st.markdown("#### System Evaluation")
                    st.markdown(
                        f"<div class='info-box'><strong>System Recommendation:</strong><br>{case_data.recommended_next_action}</div>",
                        unsafe_allow_html=True
                    )
                    
                    st.markdown(f"""
                    <div style='font-size: 14px; margin-bottom: 20px;'>
                        <div style='margin-bottom: 8px;'><span style='color: var(--text-muted);'>Identified Hardship:</span> <strong>{case_data.hardship_reason}</strong></div>
                        <div style='margin-bottom: 8px;'><span style='color: var(--text-muted);'>Delinquency Tracker:</span> <strong>${case_data.delinquency_amount:,.2f}</strong></div>
                        <div><span style='color: var(--text-muted);'>Packet Completeness:</span> <strong>{int(case_data.completeness_score)}/100</strong></div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if case_data.inconsistencies:
                        st.markdown("#### ⚠️ Anomalies Detected")
                        for inc in case_data.inconsistencies:
                            color = "#ef4444" if inc.get("severity") == "Critical" else "#f59e0b" if inc.get("severity") == "Warning" else "#3b82f6"
                            st.markdown(
                                f"<div style='border-left: 3px solid {color}; padding-left: 10px; margin-bottom: 8px; font-size: 13px;'><strong>{inc.get('severity')}</strong>: {inc.get('description')}</div>",
                                unsafe_allow_html=True
                            )
                        st.markdown("<br>", unsafe_allow_html=True)
                        
                    with st.expander("View Score Explanation", expanded=False):
                        if case_data.score_explanation:
                            st.markdown("\n".join(case_data.score_explanation))
                        else:
                            st.write("Score explanation data unavailable for this case.")
                            
                with r1c2:
                    st.markdown("#### Document Evidence")
                    if case_data.required_docs_missing:
                        st.markdown(
                            f"<div class='error-box'><strong>Missing Deficiencies:</strong><br>{', '.join(case_data.required_docs_missing)}</div>",
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            "<div class='success-box'><strong>Documentation Integrity:</strong><br>All mandatory components verified.</div>",
                            unsafe_allow_html=True
                        )
                        
                    for d in docs:
                        with st.expander(f"{d.doc_type}"):
                            st.caption(f"Confidence Level: {int(d.extraction_confidence * 100)}%")
                            if d.source_evidence:
                                for k, v in d.source_evidence.items():
                                    st.markdown(
                                        f"<div style='font-size: 12px; color: var(--text-muted); margin-top: 10px; text-transform: uppercase;'>{k.replace('_', ' ')}</div>",
                                        unsafe_allow_html=True
                                    )
                                    st.markdown(
                                        f"<div style='font-size: 14px; margin-bottom: 4px;'><strong>{v.get('value')}</strong></div>",
                                        unsafe_allow_html=True
                                    )
                                    st.markdown(
                                        f"<div style='font-size: 13px; font-family: monospace; padding: 8px; background-color: rgba(255,255,255,0.05); border-radius: 4px; color: #a1a1aa;'>{v.get('snippet')}</div>",
                                        unsafe_allow_html=True
                                    )
                            else:
                                st.code(d.extracted_text[:400] + ("..." if len(d.extracted_text) > 400 else ""), language="text")
                                
            with crtab2:
                st.markdown("#### Analyst Controls")
                with st.form("analyst_form"):
                    status_options = ["New", "Pending Documents", "Under Review", "Escalated", "Ready for Full Review", "Closed"]
                    new_status = st.selectbox(
                        "Case Status",
                        status_options,
                        index=status_options.index(case_data.analyst_status) if case_data.analyst_status in status_options else 0
                    )
                    new_analyst = st.text_input("Assigned Analyst", value=case_data.assigned_analyst)
                    new_notes = st.text_area("Analyst Notes & Justifications", value=case_data.analyst_notes, height=150)
                    
                    if st.form_submit_button("Update Analyst Record"):
                        case_data.analyst_status = new_status
                        case_data.assigned_analyst = new_analyst
                        case_data.analyst_notes = new_notes
                        save_case(case_data)
                        log_event(case_data.case_id, "ANALYST_UPDATE", f"Updated status to {new_status}")
                        st.success("Record saved.")
                        time.sleep(0.5)
                        st.rerun()
                        
                st.markdown("#### Immutable Audit Log")
                for a in audit[-8:]:
                    st.markdown(
                        f"<div style='font-size: 13px; padding: 6px 0; border-bottom: 1px solid #1e222b;'><span style='color: var(--text-muted); font-family: \"IBM Plex Mono\", monospace;'>{a.timestamp[11:19]}</span>&nbsp;&nbsp;&nbsp;&nbsp;<strong style='font-size: 12px; letter-spacing: 0.05em; color: var(--text-main);'>{a.event_type}</strong><br><span style='color: var(--text-muted);'>{a.description}</span></div>",
                        unsafe_allow_html=True
                    )

            with crtab3:
                st.markdown("#### What-If Scenario Simulator")
                st.markdown(
                    "<span style='color: var(--text-muted); font-size: 14px;'>Adjust parameters below to see how the system would rescore the packet. Operations handled here do not persist to the global case log.</span>",
                    unsafe_allow_html=True
                )
                st.markdown("<br>", unsafe_allow_html=True)
                
                sim_col1, sim_col2 = st.columns(2)
                with sim_col1:
                    sim_delq = st.number_input("Delinquency Amount ($)", value=float(case_data.delinquency_amount), step=500.0)
                    sim_hardship = st.text_input("Hardship Reason Text", value=case_data.hardship_reason)
                    base_docs_pool = ['Hardship Letter', 'Pay Stub / Income Proof', 'Mortgage Statement', 'Government ID', 'Tax Return']
                    all_docs_pool = list(set(base_docs_pool + case_data.documents_received))
                    sim_docs = st.multiselect("Documents Received", options=all_docs_pool, default=case_data.documents_received)
                
                with sim_col2:
                    simulated_case = simulate_what_if(case_data, {
                        "delinquency_amount": sim_delq,
                        "hardship_reason": sim_hardship,
                        "documents_received": sim_docs
                    })
                    
                    st.markdown("##### Simulation Results")
                    
                    delta_pri = simulated_case.priority_score - case_data.priority_score
                    delta_comp = simulated_case.completeness_score - case_data.completeness_score
                    
                    pri_arrow = "↑" if delta_pri > 0 else "↓" if delta_pri < 0 else "−"
                    pri_color = "#ef4444" if delta_pri > 0 else "#10b981" if delta_pri < 0 else "var(--text-muted)"
                    
                    st.markdown(
                        f"**Priority Score:** {int(simulated_case.priority_score)} <span style='color: {pri_color};'>({pri_arrow} {abs(int(delta_pri))})</span> -> {simulated_case.priority_bucket}",
                        unsafe_allow_html=True
                    )
                    comp_color = "var(--text-muted)" if delta_comp == 0 else "#10b981" if delta_comp > 0 else "#ef4444"
                    comp_arrow = "↑" if delta_comp > 0 else "↓" if delta_comp < 0 else "−"
                    st.markdown(
                        f"**Completeness:** {int(simulated_case.completeness_score)} <span style='color: {comp_color};'>({comp_arrow} {abs(int(delta_comp))})</span>",
                        unsafe_allow_html=True
                    )
                    st.markdown(f"**Recommendation:** {simulated_case.recommended_next_action}")

            with crtab4:
                st.markdown("#### Outbound Documentation Generation")
                if st.button("Generate Missing Document Request"):
                    letter = generate_missing_doc_request(case_data)
                    case_data.last_generated_request = letter
                    save_case(case_data)
                    log_event(case_data.case_id, "DOC_GENERATION", "Missing Document Request generated.")
                    st.success("Draft Generated!")
                    
                if case_data.last_generated_request:
                    st.text_area("Draft Communication:", value=case_data.last_generated_request, height=250)
                    
                st.divider()
                st.markdown("#### Offline Data Extracts")
                ecol1, ecol2 = st.columns(2)
                with ecol1:
                    json_data = export_case_json(case_data)
                    st.download_button(
                        label="Export JSON Payload",
                        data=json_data,
                        file_name=f"case_{case_data.case_id[:8]}.json",
                        mime="application/json"
                    )
                with ecol2:
                    txt_data = export_case_report(case_data)
                    st.download_button(
                        label="Export Text Summary",
                        data=txt_data,
                        file_name=f"case_{case_data.case_id[:8]}.txt",
                        mime="text/plain"
                    )

            with crtab5:
                st.markdown("#### AI Copilot")
                st.markdown(
                    "<div class='info-box'>This AI copilot explains case evidence and recommendations using data already extracted by the system. It supports analyst judgment and does not replace final review.</div>",
                    unsafe_allow_html=True
                )

                st.markdown("##### Ask the Packet")
                question = st.text_area(
                    "Ask a question about this case",
                    value=st.session_state.ai_last_question,
                    height=100,
                    placeholder="Example: Why is this case high priority?"
                )

                if st.button("Ask", key="ask_packet_button"):
                    if not question.strip():
                        st.warning("Please enter a question before asking.", icon="⚠️")
                    else:
                        st.session_state.ai_last_question = question.strip()
                        with st.spinner("Analyzing packet..."):
                            try:
                                st.session_state.ai_packet_answer = ask_packet(case_data, docs, question.strip())
                            except ImportError:
                                st.error("OpenAI SDK is not installed. Please run: pip install openai")
                            except ValueError as e:
                                st.error(str(e))
                            except Exception as e:
                                st.error(f"AI Copilot could not answer this question: {str(e)}")

                if st.session_state.ai_packet_answer:
                    st.markdown("###### Copilot Answer")
                    st.markdown(st.session_state.ai_packet_answer)

                st.divider()

                st.markdown("##### Decision Explanation")
                if st.button("Explain This Decision", key="explain_decision_button"):
                    with st.spinner("Generating decision explanation..."):
                        try:
                            st.session_state.ai_decision_explanation = explain_decision(case_data, docs)
                        except ImportError:
                            st.error("OpenAI SDK is not installed. Please run: pip install openai")
                        except ValueError as e:
                            st.error(str(e))
                        except Exception as e:
                            st.error(f"AI Copilot could not generate an explanation: {str(e)}")

                if st.session_state.ai_decision_explanation:
                    st.markdown("###### Decision Explanation")
                    st.markdown(st.session_state.ai_decision_explanation)

    else:
        st.info("No cases currently initialized for review.", icon="ℹ️")

# -------------------------------------------------------------
# TAB 4: RULES & AUDIT
# -------------------------------------------------------------
with tab4:
    st.markdown("### System Configuration & Engine Logic")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Engine Rules Manager")
        st.markdown(
            "<span style='color: var(--text-muted); font-size: 14px;'>Adjust the core decision engine logic parameters below. Changes will securely persist locally and affect all future case processing.</span>",
            unsafe_allow_html=True
        )
        st.markdown("<br>", unsafe_allow_html=True)
        
        current_rules = load_rules()
        
        with st.form("rules_engine_form"):
            st.markdown("##### Performance Thresholds")
            new_delq = st.number_input(
                "High Delinquency Target ($)",
                min_value=0,
                max_value=50000,
                value=current_rules.get("thresholds", {}).get("high_delinquency_amount", 5000)
            )
            new_conf = st.number_input(
                "Low Confidence Threshold (Float)",
                min_value=0.0,
                max_value=1.0,
                value=current_rules.get("thresholds", {}).get("low_confidence_threshold", 0.70)
            )
            
            new_sla_healthy = st.number_input(
                "SLA Healthy Maximum (Days)",
                min_value=0,
                max_value=60,
                value=current_rules.get("sla_days", {}).get("healthy_max", 2)
            )
            new_sla_watch = st.number_input(
                "SLA Watch Maximum (Days)",
                min_value=0,
                max_value=120,
                value=current_rules.get("sla_days", {}).get("watch_max", 5)
            )
            
            st.markdown("##### Core Penalties & Boosts")
            new_docs_str = st.text_input("Required Mandatory Documents (Comma Separated)", value=", ".join(current_rules.get("required_documents", [])))
            new_kws_str = st.text_input("Severe Hardship Keywords (Comma Separated)", value=", ".join(current_rules.get("severe_hardship_keywords", [])))
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Completeness Penalties**")
                p_hardship = st.number_input(
                    "- Hardship Letter",
                    min_value=-100,
                    max_value=0,
                    value=current_rules.get("completeness_penalties", {}).get("Hardship Letter", -30)
                )
                p_income = st.number_input(
                    "- Pay Stub / Income",
                    min_value=-100,
                    max_value=0,
                    value=current_rules.get("completeness_penalties", {}).get("Pay Stub / Income Proof", -25)
                )
                p_mortgage = st.number_input(
                    "- Mortgage Statement",
                    min_value=-100,
                    max_value=0,
                    value=current_rules.get("completeness_penalties", {}).get("Mortgage Statement", -20)
                )
                p_id = st.number_input(
                    "- Government ID",
                    min_value=-100,
                    max_value=0,
                    value=current_rules.get("completeness_penalties", {}).get("Government ID", -15)
                )
            
            with col_b:
                st.markdown("**Priority Adjustments**")
                b_base = st.number_input(
                    "Base Initial Score",
                    min_value=0,
                    max_value=100,
                    value=current_rules.get("priority_weights", {}).get("base_score", 20)
                )
                b_sev = st.number_input(
                    "Severe Hardship Boost",
                    min_value=0,
                    max_value=100,
                    value=current_rules.get("priority_weights", {}).get("severe_hardship_boost", 20)
                )
                b_delq = st.number_input(
                    "High Delinquency Boost",
                    min_value=0,
                    max_value=100,
                    value=current_rules.get("priority_weights", {}).get("high_delinquency_boost", 20)
                )
                b_miss = st.number_input(
                    "Multiple Missing Boost",
                    min_value=0,
                    max_value=100,
                    value=current_rules.get("priority_weights", {}).get("missing_multiple_docs_boost", 20)
                )
                
            if st.form_submit_button("Commit Rules to Engine", type="primary"):
                current_rules["thresholds"]["high_delinquency_amount"] = new_delq
                current_rules["thresholds"]["low_confidence_threshold"] = new_conf
                current_rules["sla_days"]["healthy_max"] = new_sla_healthy
                current_rules["sla_days"]["watch_max"] = new_sla_watch
                
                current_rules["required_documents"] = [x.strip() for x in new_docs_str.split(",") if x.strip()]
                current_rules["severe_hardship_keywords"] = [x.strip() for x in new_kws_str.split(",") if x.strip()]
                
                current_rules["completeness_penalties"]["Hardship Letter"] = p_hardship
                current_rules["completeness_penalties"]["Pay Stub / Income Proof"] = p_income
                current_rules["completeness_penalties"]["Mortgage Statement"] = p_mortgage
                current_rules["completeness_penalties"]["Government ID"] = p_id
                
                current_rules["priority_weights"]["base_score"] = b_base
                current_rules["priority_weights"]["severe_hardship_boost"] = b_sev
                current_rules["priority_weights"]["high_delinquency_boost"] = b_delq
                current_rules["priority_weights"]["missing_multiple_docs_boost"] = b_miss
                
                save_rules(current_rules)
                st.success("Rules saved securely.")
                time.sleep(1)
                st.rerun()
                
        if st.button("Revert to Defaults"):
            reset_to_defaults()
            st.success("Defaults restored.")
            time.sleep(1)
            st.rerun()
            
    with col2:
        st.markdown("#### Engine Transparency View")
        st.json(current_rules)

# -------------------------------------------------------------
# TAB 5: BUSINESS IMPACT
# -------------------------------------------------------------
with tab5:
    st.markdown("### Executive Analytics & ROI Validation")
    
    st.markdown("#### Quantitative Operational Enhancements")
    col1, col2, col3 = st.columns(3)
    
    col1.markdown("""
    <div style='border-left: 3px solid #334155; padding-left: 15px; margin-bottom: 20px;'>
        <div style='font-size: 12px; color: var(--text-muted); text-transform: uppercase;'>Manual AHT (Legacy)</div>
        <div style='font-size: 26px; font-weight: 600;'>25.0<span style='font-size: 16px; font-weight: 400;'>m</span> <span style='font-size: 14px; font-weight: 500; color: #ef4444; margin-left: 8px;'>(-15 min)</span></div>
    </div>
    """, unsafe_allow_html=True)
    
    col2.markdown("""
    <div style='border-left: 3px solid var(--primary-accent); padding-left: 15px; margin-bottom: 20px;'>
        <div style='font-size: 12px; color: var(--text-muted); text-transform: uppercase;'>Copilot AHT (Target)</div>
        <div style='font-size: 26px; font-weight: 600;'>10.0<span style='font-size: 16px; font-weight: 400;'>m</span> <span style='font-size: 14px; font-weight: 500; color: #10b981; margin-left: 8px;'>(+150%)</span></div>
    </div>
    """, unsafe_allow_html=True)
    
    col3.markdown("""
    <div style='border-left: 3px solid var(--text-muted); padding-left: 15px; margin-bottom: 20px;'>
        <div style='font-size: 12px; color: var(--text-muted); text-transform: uppercase;'>Defect Capture Optimization</div>
        <div style='font-size: 26px; font-weight: 600;'>98.0<span style='font-size: 16px; font-weight: 400;'>%</span> <span style='font-size: 14px; font-weight: 500; color: #10b981; margin-left: 8px;'>(+12%)</span></div>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    try:
        with open("docs/business_analysis.md", "r") as f:
            content = f.read()
            st.markdown(content)
    except FileNotFoundError:
        st.warning("Business analysis documentation is not currently available.", icon="⚠️")