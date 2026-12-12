from pathlib import Path
import hashlib
import html
import sys

import streamlit as st

# Ensure the project root is importable even if Streamlit is launched
# from a different working directory.
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.retrieval.rag_engine import answer_question
from src.retrieval.indexer import index_document


# ============================================================
# SENTINEL | Security Intelligence & Investigation Console
# Frontend refresh: preserves the existing RAG/indexer interface
# ============================================================

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="SENTINEL | Security Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------- Session state ----------------------------

DEFAULTS = {
    "investigation_result": None,
    "last_question": "",
    "indexed_this_session": [],
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ------------------------------- Styling -------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #080e1a;
        --panel: #101a2b;
        --panel-2: #132139;
        --line: rgba(148, 179, 218, .16);
        --muted: #91a2ba;
        --text: #edf4ff;
        --cyan: #45d6f5;
        --blue: #4b8dff;
        --green: #42d6a0;
    }

    html, body, [class*="css"] {
        font-family: 'Manrope', sans-serif;
    }

    .stApp {
        background:
          radial-gradient(ellipse at 75% 0%, rgba(35, 101, 180, .17), transparent 38%),
          radial-gradient(ellipse at 0% 40%, rgba(23, 117, 153, .08), transparent 35%),
          var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(8, 14, 26, .78);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1728 0%, #0a1220 100%);
        border-right: 1px solid var(--line);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.4rem;
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 5px 0 18px 0;
    }
    .brand-mark {
        width: 43px;
        height: 43px;
        display: grid;
        place-items: center;
        border-radius: 13px;
        color: #061323;
        font-size: 23px;
        background: linear-gradient(145deg, #65e4ff, #438bff);
        box-shadow: 0 8px 26px rgba(49, 157, 255, .25);
    }
    .brand-name {
        color: #f3f7ff;
        font-size: 1.15rem;
        line-height: 1.15;
        font-weight: 800;
        letter-spacing: .16em;
    }
    .brand-caption {
        color: #8296b2;
        font: 500 .61rem 'DM Mono', monospace;
        letter-spacing: .12em;
        margin-top: 5px;
    }

    .eyebrow {
        color: var(--cyan);
        font: 500 .69rem 'DM Mono', monospace;
        letter-spacing: .16em;
        text-transform: uppercase;
    }
    .hero {
        position: relative;
        overflow: hidden;
        padding: 30px 32px 28px 32px;
        border: 1px solid rgba(103, 169, 236, .23);
        border-radius: 22px;
        background:
          radial-gradient(circle at 88% 18%, rgba(60, 153, 255, .20), transparent 30%),
          linear-gradient(115deg, rgba(17, 35, 60, .98), rgba(11, 24, 42, .96));
        box-shadow: 0 18px 60px rgba(0, 0, 0, .18);
        margin-bottom: 22px;
    }
    .hero:after {
        content: "S";
        position: absolute;
        right: 42px;
        top: -62px;
        color: rgba(105, 179, 255, .045);
        font-size: 19rem;
        line-height: 1;
        font-weight: 800;
        pointer-events: none;
    }
    .hero h1 {
        color: #f5f8ff;
        font-size: clamp(2.2rem, 4vw, 3.25rem);
        letter-spacing: .075em;
        line-height: 1.05;
        margin: 10px 0 9px 0;
        font-weight: 800;
    }
    .hero-sub {
        color: #9ceaff;
        font-size: 1.04rem;
        font-weight: 650;
        margin-bottom: 9px;
    }
    .hero-copy {
        color: #a9b8cc;
        max-width: 720px;
        font-size: .91rem;
        line-height: 1.7;
    }
    .hero-status {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 11px;
        border: 1px solid rgba(66, 214, 160, .24);
        border-radius: 999px;
        color: #8de8c4;
        background: rgba(24, 126, 91, .12);
        font: 500 .68rem 'DM Mono', monospace;
        letter-spacing: .06em;
        margin-top: 18px;
    }
    .pulse {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--green);
        box-shadow: 0 0 12px rgba(66, 214, 160, .8);
    }

    .section-kicker {
        color: #7890ae;
        font: 500 .67rem 'DM Mono', monospace;
        letter-spacing: .15em;
        text-transform: uppercase;
        margin: 24px 0 10px 1px;
    }
    .panel {
        background: linear-gradient(145deg, rgba(19, 34, 56, .96), rgba(13, 25, 43, .96));
        border: 1px solid var(--line);
        border-radius: 16px;
        padding: 18px 19px;
        min-height: 112px;
        box-shadow: 0 8px 26px rgba(0, 0, 0, .12);
    }
    .panel-label {
        color: #8fa4bf;
        font: 500 .66rem 'DM Mono', monospace;
        letter-spacing: .12em;
        text-transform: uppercase;
        margin-bottom: 11px;
    }
    .panel-value {
        color: #f2f7ff;
        font-size: 1.13rem;
        font-weight: 800;
        line-height: 1.35;
    }
    .panel-note {
        color: #8094af;
        font-size: .74rem;
        margin-top: 6px;
    }

    .workspace {
        border: 1px solid rgba(89, 153, 220, .22);
        border-radius: 19px;
        padding: 22px 23px 18px 23px;
        background: linear-gradient(145deg, rgba(16, 31, 52, .98), rgba(10, 22, 38, .98));
        box-shadow: 0 16px 42px rgba(0, 0, 0, .15);
    }
    .workspace-title {
        color: #f1f6ff;
        font-size: 1.32rem;
        font-weight: 800;
        margin: 0 0 5px 0;
    }
    .workspace-copy {
        color: #91a4bd;
        font-size: .83rem;
        margin-bottom: 16px;
    }
    .mini-chip {
        display: inline-block;
        padding: 5px 9px;
        margin: 3px 4px 3px 0;
        border: 1px solid rgba(69, 214, 245, .18);
        border-radius: 7px;
        background: rgba(69, 214, 245, .055);
        color: #9eddec;
        font: 500 .64rem 'DM Mono', monospace;
    }

    .report-heading {
        color: #f1f6ff;
        font-size: 1.45rem;
        font-weight: 800;
        margin: 4px 0 2px 0;
    }
    .report-sub {
        color: #91a4bd;
        font-size: .82rem;
        margin-bottom: 15px;
    }
    .answer-panel {
        border: 1px solid rgba(86, 155, 226, .22);
        border-left: 3px solid var(--cyan);
        border-radius: 13px;
        background: rgba(16, 31, 52, .78);
        padding: 20px 22px;
        color: #dce8f8;
        line-height: 1.8;
    }
    .source-tag {
        display: inline-block;
        padding: 6px 9px;
        border-radius: 7px;
        border: 1px solid var(--line);
        background: rgba(20, 39, 64, .75);
        color: #b8d4f4;
        font: 500 .7rem 'DM Mono', monospace;
        margin: 3px 4px 3px 0;
    }
    .sidebar-note {
        border: 1px solid var(--line);
        border-radius: 11px;
        padding: 11px 12px;
        background: rgba(20, 37, 60, .55);
        color: #91a4bd;
        font-size: .75rem;
        line-height: 1.55;
    }

    .stTextArea textarea {
        background: #0a1525 !important;
        color: #edf4ff !important;
        border: 1px solid rgba(117, 159, 207, .30) !important;
        border-radius: 12px !important;
        min-height: 130px;
        font-size: .92rem;
    }
    .stTextArea textarea:focus {
        border-color: var(--cyan) !important;
        box-shadow: 0 0 0 1px rgba(69, 214, 245, .2) !important;
    }
    .stTextArea label, .stFileUploader label, .stSlider label {
        color: #c4d2e5 !important;
        font-weight: 650 !important;
    }
    div[data-testid="stFileUploader"] section {
        background: rgba(12, 25, 43, .7);
        border: 1px dashed rgba(105, 161, 216, .38);
        border-radius: 12px;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 10px !important;
        min-height: 2.8rem;
        font-weight: 750 !important;
        transition: all .18s ease;
    }
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        background: linear-gradient(100deg, #28b9df, #397ff0) !important;
        border: 0 !important;
        color: #061323 !important;
        box-shadow: 0 7px 22px rgba(47, 150, 236, .22);
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        border-color: var(--cyan) !important;
        transform: translateY(-1px);
    }
    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #142640, #101d31);
        border: 1px solid var(--line);
        border-radius: 13px;
        padding: 14px 16px;
    }
    div[data-testid="stMetricLabel"] {
        color: #9aacc3;
    }
    div[data-testid="stMetricValue"] {
        color: #f3f7ff;
    }
    div[data-testid="stExpander"] {
        background: rgba(15, 29, 48, .72);
        border: 1px solid var(--line);
        border-radius: 11px;
    }
    [data-testid="stAlert"] {
        border-radius: 11px;
    }
    hr {
        border-color: rgba(148, 179, 218, .13);
    }
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }


    /* Screenshot-driven refinement: consistent controls and readable helper text */
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stForm"] button[kind="primary"],
    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(105deg, #39d5ee 0%, #438cff 100%) !important;
        background-color: #328fe8 !important;
        color: #061323 !important;
        border: 1px solid rgba(115, 224, 255, .55) !important;
        font-weight: 800 !important;
        box-shadow: 0 8px 24px rgba(49, 157, 255, .25) !important;
    }
    [data-testid="stFormSubmitButton"] button:hover,
    [data-testid="stForm"] button[kind="primary"]:hover,
    div[data-testid="stButton"] button[kind="primary"]:hover {
        filter: brightness(1.08);
        box-shadow: 0 10px 28px rgba(49, 157, 255, .34) !important;
    }
    .stTextArea textarea::placeholder {
        color: #9aacc3 !important;
        -webkit-text-fill-color: #9aacc3 !important;
        opacity: 1 !important;
    }
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] [data-testid="stCaption"],
    [data-testid="stCaptionContainer"] {
        color: #9aacc3 !important;
    }
    [data-testid="stSlider"] [data-testid="stThumbValue"],
    [data-testid="stSlider"] [data-testid="stTickBarMin"],
    [data-testid="stSlider"] [data-testid="stTickBarMax"] {
        color: #b7c8df !important;
    }
    [data-testid="stSlider"] [role="slider"] {
        background: #49c9ed !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #b4c3d8;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
        background: rgba(15, 31, 52, .9) !important;
    }


    /* Final control overrides: Streamlit themes can otherwise recolor primary buttons red. */
    div[data-testid="stFormSubmitButton"] button,
    div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button,
    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(105deg, #39d5ee 0%, #438cff 100%) !important;
        background-color: #328fe8 !important;
        color: #061323 !important;
        -webkit-text-fill-color: #061323 !important;
        border: 1px solid rgba(115, 224, 255, .62) !important;
        border-radius: 11px !important;
        font-weight: 800 !important;
        box-shadow: 0 8px 24px rgba(49, 157, 255, .25) !important;
    }
    div[data-testid="stFormSubmitButton"] button:hover,
    div[data-testid="stForm"] div[data-testid="stFormSubmitButton"] button:hover,
    div[data-testid="stButton"] button[kind="primary"]:hover {
        filter: brightness(1.08);
        border-color: #8beaff !important;
        box-shadow: 0 10px 28px rgba(49, 157, 255, .34) !important;
    }
    .stTextArea textarea::placeholder {
        color: #a9bad0 !important;
        -webkit-text-fill-color: #a9bad0 !important;
        opacity: 1 !important;
    }
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] [data-testid="stCaption"],
    [data-testid="stCaptionContainer"] {
        color: #9aacc3 !important;
    }

    @media (max-width: 800px) {
        .block-container { padding: 1rem 1rem 2rem 1rem; }
        .hero { padding: 23px 20px; }
        .hero:after { right: 5px; font-size: 12rem; }
        .workspace { padding: 17px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------- Sidebar --------------------------------

with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
          <div class="brand-mark">⬡</div>
          <div>
            <div class="brand-name">SENTINEL</div>
            <div class="brand-caption">SECURITY INTELLIGENCE</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-kicker">Knowledge base</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sidebar-note">Add trusted cybersecurity reports and reference documents to the local evidence library.</div>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Add a document",
        type=["pdf", "txt"],
        help="Supported formats: PDF and TXT. Maximum file size is controlled by Streamlit configuration.",
    )

    stored_documents = [
        item for item in RAW_DATA_DIR.iterdir()
        if item.is_file() and item.suffix.lower() in {".pdf", ".txt"}
    ]
    st.caption(f"{len(stored_documents)} document file(s) stored in data/raw")

    if uploaded_file is not None:
        st.caption(f"Ready to add: {uploaded_file.name}")
        if st.button("＋  Index document", use_container_width=True, type="primary"):
            try:
                file_bytes = uploaded_file.getvalue()
                file_hash = hashlib.sha256(file_bytes).hexdigest()[:12]
                safe_name = Path(uploaded_file.name).name
                destination = RAW_DATA_DIR / f"{file_hash}_{safe_name}"

                with st.spinner("Extracting and indexing document..."):
                    destination.write_bytes(file_bytes)
                    index_document(str(destination))

                st.session_state.indexed_this_session.append(safe_name)
                st.success("Document indexed successfully.")
                st.rerun()
            except Exception as error:
                st.error("Document indexing failed.")
                st.exception(error)

    if st.session_state.indexed_this_session:
        st.caption("Added in this session")
        for filename in st.session_state.indexed_this_session[-5:]:
            st.markdown(f"• `{filename}`")

    st.divider()
    st.markdown('<div class="section-kicker">Retrieval settings</div>', unsafe_allow_html=True)
    top_k = st.slider(
        "Evidence passages to retrieve",
        min_value=3,
        max_value=8,
        value=8,
        help="Maximum number of passages retrieved for an investigation.",
    )

    st.divider()
    st.markdown('<div class="section-kicker">Local architecture</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sidebar-note">
          <b style="color:#dceaff">RAG retrieval</b><br>
          Sentence Transformers<br><br>
          <b style="color:#dceaff">Vector storage</b><br>
          ChromaDB<br><br>
          <b style="color:#dceaff">Generation</b><br>
          Ollama · Qwen 2.5<br><br>
          <b style="color:#dceaff">File formats</b><br>
          PDF · TXT
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    if st.button("↺  Clear current investigation", use_container_width=True):
        st.session_state.investigation_result = None
        st.session_state.last_question = ""
        st.rerun()

    st.markdown(
        '<div style="color:#617792;font:500 .62rem DM Mono,monospace;letter-spacing:.08em;margin-top:12px">SENTINEL // LOCAL ANALYSIS CONSOLE</div>',
        unsafe_allow_html=True,
    )

# -------------------------------- Header ---------------------------------

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Cybersecurity analysis platform&nbsp; / &nbsp;01</div>
      <h1>SENTINEL</h1>
      <div class="hero-sub">Security Intelligence &amp; Investigation Assistant</div>
      <div class="hero-copy">
        Investigate cybersecurity documents with evidence-led retrieval and local AI.
        Every response is grounded in the indexed knowledge base, with source material
        available for inspection.
      </div>
      <div class="hero-status"><span class="pulse"></span> LOCAL PROCESSING WORKSPACE</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------- System cards -----------------------------

st.markdown('<div class="section-kicker">Platform overview</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
cards = [
    (c1, "01 / ARCHITECTURE", "Retrieval-Augmented Generation", "Evidence-first document retrieval"),
    (c2, "02 / LANGUAGE MODEL", "Qwen 2.5 · Ollama", "Locally executed generation"),
    (c3, "03 / DATA HANDLING", "Local environment", "Documents and inference stay local to this setup"),
]
for column, label, value, note in cards:
    with column:
        st.markdown(
            f"""
            <div class="panel">
              <div class="panel-label">{label}</div>
              <div class="panel-value">{value}</div>
              <div class="panel-note">{note}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown('<div class="section-kicker">Investigation workspace</div>', unsafe_allow_html=True)
st.markdown(
    """
    <div class="workspace">
      <div class="eyebrow">New investigation</div>
      <div class="workspace-title">What do you need to investigate?</div>
      <div class="workspace-copy">
        Ask a focused question. SENTINEL will retrieve relevant passages before generating findings.
      </div>
      <span class="mini-chip">EVIDENCE RETRIEVAL</span>
      <span class="mini-chip">SOURCE TRACEABILITY</span>
      <span class="mini-chip">LOCAL AI</span>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("investigation_form", clear_on_submit=False):
    question = st.text_area(
        "Investigation query",
        placeholder=(
            "Example: What containment and recovery measures are recommended "
            "when an organization discovers compromised hosts?"
        ),
        height=135,
        label_visibility="visible",
    )
    submitted = st.form_submit_button("⌕  Run investigation", type="primary", use_container_width=True)

if submitted:
    if not question.strip():
        st.warning("Enter an investigation question before continuing.")
    else:
        try:
            with st.spinner("Retrieving evidence and preparing findings..."):
                result = answer_question(question=question, top_k=top_k)
            st.session_state.investigation_result = result
            st.session_state.last_question = question.strip()
        except Exception as error:
            st.error("SENTINEL could not complete this investigation.")
            st.exception(error)

# ------------------------------ Report ----------------------------------

result = st.session_state.investigation_result

if result is not None:
    st.divider()
    st.markdown('<div class="eyebrow">Investigation output</div>', unsafe_allow_html=True)
    st.markdown('<div class="report-heading">Investigation report</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="report-sub">Review the generated findings, source references and retrieved evidence below.</div>',
        unsafe_allow_html=True,
    )

    metric1, metric2, metric3 = st.columns(3)
    with metric1:
        st.metric("Retrieved passages", result["retrieved_chunks"])
    with metric2:
        st.metric("Supporting sources", len(result["sources"]))
    with metric3:
        st.metric(
            "Investigation status",
            "Insufficient evidence" if result["abstained"] else "Answer generated",
        )

    st.markdown("#### Investigation question")
    st.info(st.session_state.last_question)

    st.markdown("#### AI-generated findings")
    if result["abstained"]:
        st.warning(
            "The indexed documents did not provide sufficient evidence to answer this question. "
            "Review the retrieved passages and consider adding more relevant sources."
        )
    else:
        with st.container(border=True):
            st.markdown(result["answer"])

    st.markdown("#### Source references")
    if result["sources"]:
        source_html = "".join(
            f'<span class="source-tag">{html.escape(str(source))}</span>'
            for source in result["sources"]
        )
        st.markdown(source_html, unsafe_allow_html=True)
    else:
        st.caption("No supporting source references were returned.")

    st.markdown("#### Retrieved evidence")
    st.caption(
        "Inspect the retrieved passages and verify important findings against the original documents."
    )
    if result["evidence"]:
        for item in result["evidence"]:
            with st.expander(f"{item['evidence_id']}  ·  {item['reference']}"):
                st.caption(f"Cosine distance: {item['distance']:.4f}")
                st.write(item["text"])
    else:
        st.info("No relevant evidence passages were returned.")

# -------------------------------- Footer ---------------------------------

st.divider()
st.markdown(
    """
    <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;
                color:#71849e;font:500 .64rem 'DM Mono',monospace;letter-spacing:.05em">
      <span>SENTINEL · SECURITY INTELLIGENCE</span>
      <span>LOCAL RAG PROTOTYPE · DEFENSIVE CYBERSECURITY USE</span>
    </div>
    """,
    unsafe_allow_html=True,
)
