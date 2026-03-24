import streamlit as st
from dotenv import load_dotenv
load_dotenv()
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
import re

st.set_page_config(
    page_title="ICD-10 Code Lookup Assistant",
    page_icon="🏥",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8fafc; }
    .stApp header { background: transparent; }

    /* Hero banner */
    .hero-banner {
        background: linear-gradient(135deg, #1e3a5f 0%, #2d6a9f 100%);
        color: white;
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
    }
    .hero-banner h1 { color: white; font-size: 1.8rem; margin-bottom: 0.3rem; }
    .hero-banner p  { color: rgba(255,255,255,0.82); margin: 0; font-size: 0.95rem; }

    /* Result card */
    .result-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.5rem;
        margin-top: 1rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }

    /* ICD code pill */
    .icd-pill {
        display: inline-block;
        background: #ebf5ff;
        color: #1a56db;
        font-family: monospace;
        font-size: 1.05rem;
        font-weight: 600;
        padding: 4px 14px;
        border-radius: 999px;
        border: 1px solid #93c5fd;
        margin: 3px 4px;
    }

    /* Category badge */
    .cat-badge {
        display: inline-block;
        background: #f0fdf4;
        color: #15803d;
        font-size: 0.78rem;
        padding: 2px 10px;
        border-radius: 999px;
        border: 1px solid #86efac;
        font-weight: 500;
    }

    /* Sidebar styling */
    .sidebar-section {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    .sidebar-section h4 { margin: 0 0 0.6rem; font-size: 0.85rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; }

    /* History item */
    .history-item {
        background: #f8fafc;
        border-left: 3px solid #2d6a9f;
        padding: 8px 12px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 6px;
        cursor: pointer;
        font-size: 0.88rem;
        color: #334155;
    }
    .history-item:hover { background: #eff6ff; }

    /* Tip box */
    .tip-box {
        background: #fffbeb;
        border: 1px solid #fcd34d;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        font-size: 0.85rem;
        color: #92400e;
        margin-top: 1rem;
    }

    button[kind="primary"] { background: #1e3a5f !important; border: none !important; }
    .stTextArea textarea { border-radius: 10px !important; font-size: 0.95rem !important; }
    .stSelectbox > div > div { border-radius: 8px !important; }
</style>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "last_query" not in st.session_state:
    st.session_state.last_query = ""
if "condition_text" not in st.session_state:
    st.session_state.condition_text = ""

# ── LangChain setup ───────────────────────────────────────────────────────────
@st.cache_resource
def get_llm():
    return ChatOpenAI(
        model="gpt-4o",
        temperature=0.1,
        streaming=True,
    )

ICD_PROMPT = PromptTemplate(
    input_variables=["condition", "detail_level", "context_notes"],
    template="""You are a certified medical coding expert specializing in ICD-10-CM codes.

A clinician has described the following condition or symptom:
CONDITION: {condition}
DETAIL LEVEL: {detail_level}
ADDITIONAL CONTEXT: {context_notes}

Please provide:

1. PRIMARY ICD-10-CM CODE(S)
   - Code(s) in the format X00.X (e.g., E11.9)
   - Full official description for each code
   - Whether it is a primary or additional code

2. RELATED / ADDITIONAL CODES
   - Any relevant manifestation, etiology, or combination codes
   - External cause codes (V, W, X, Y) if applicable

3. CODING NOTES
   - Key coding guidelines that apply (e.g., "Code first", "Use additional code", excludes notes)
   - Specificity requirements (laterality, encounter type, stage, etc.)
   - Common coding mistakes to avoid

4. CLINICAL CATEGORY
   - ICD-10 chapter and block this falls under

5. BRIEF CLINICAL CONTEXT
   - 1-2 sentence plain-language description of the condition

Format your response clearly with headers. Always list codes in monospace format like: `E11.9`
If the description is ambiguous, list the top 2-3 most likely codes and explain the differentiating factors.
"""
)

FOLLOWUP_PROMPT = PromptTemplate(
    input_variables=["history", "question"],
    template="""You are a certified ICD-10-CM coding expert continuing a conversation.

Previous conversation context:
{history}

Follow-up question: {question}

Answer concisely and accurately, referencing specific codes where relevant. 
Format any ICD codes in backticks like `E11.9`.
"""
)

# ── Helper: extract codes from text ──────────────────────────────────────────
def extract_codes(text: str) -> list[str]:
    pattern = r'`([A-Z]\d{2}(?:\.\w+)?)`'
    return list(set(re.findall(pattern, text)))

# ── UI ────────────────────────────────────────────────────────────────────────
col_main, col_side = st.columns([3, 1], gap="large")

with col_main:
    st.markdown("""
    <div class="hero-banner">
        <h1>ICD-10 Code Lookup Assistant</h1>
        <p>Describe a condition, symptom, or diagnosis in plain language — get accurate ICD-10-CM codes with coding guidance.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Input area ─────────────────────────────────────────────────────────────
    with st.container():
        condition_input = st.text_area(
            "Describe the condition or diagnosis",
            value=st.session_state.condition_text,
            placeholder="e.g., Type 2 diabetes with diabetic chronic kidney disease, stage 3\nor: chest pain radiating to left arm, rule-out MI\nor: post-operative wound infection after appendectomy",
            height=110,
        )

        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            detail_level = st.selectbox(
                "Detail level",
                ["Standard", "Detailed with guidelines", "Quick lookup only"],
                index=0,
            )
        with c2:
            context_notes = st.text_input(
                "Additional context (optional)",
                placeholder="e.g., initial encounter, left side, stage IV…",
            )
        with c3:
            st.write("")
            st.write("")
            search_btn = st.button("Look up codes", type="primary", use_container_width=True)

    # ── Main lookup ────────────────────────────────────────────────────────────
    if search_btn and condition_input.strip():
        llm = get_llm()
        chain = ICD_PROMPT | llm | StrOutputParser()

        with st.spinner("Searching ICD-10-CM database…"):
            response_text = chain.invoke({
                "condition": condition_input,
                "detail_level": detail_level,
                "context_notes": context_notes or "None provided",
            })

        # Save to history
        codes_found = extract_codes(response_text)
        st.session_state.history.append({
            "query": condition_input[:60] + ("…" if len(condition_input) > 60 else ""),
            "codes": codes_found,
            "response": response_text,
        })
        st.session_state.last_query = condition_input

        # Display result
        st.markdown('<div class="result-card">', unsafe_allow_html=True)

        if codes_found:
            st.markdown("**Codes found:**")
            pills_html = " ".join(f'<span class="icd-pill">{c}</span>' for c in codes_found)
            st.markdown(pills_html, unsafe_allow_html=True)
            st.divider()

        st.markdown(response_text)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="tip-box">⚠️ Always verify codes against the current ICD-10-CM Official Guidelines. This tool is for reference only and does not replace certified medical coding review.</div>', unsafe_allow_html=True)

    elif search_btn:
        st.warning("Please enter a condition or diagnosis to look up.")

    # ── Follow-up Q&A ──────────────────────────────────────────────────────────
    if st.session_state.history:
        st.markdown("---")
        st.markdown("#### Ask a follow-up question")
        followup_col1, followup_col2 = st.columns([4, 1])
        with followup_col1:
            followup_q = st.text_input(
                "Follow-up",
                placeholder="e.g., What's the difference between E11.65 and E11.649?",
                label_visibility="collapsed",
            )
        with followup_col2:
            ask_btn = st.button("Ask", use_container_width=True)

        if ask_btn and followup_q.strip():
            llm = get_llm()
            chain = FOLLOWUP_PROMPT | llm | StrOutputParser()
            history_str = "\n".join(
                f"Q: {h['query']}\nA (codes): {', '.join(h['codes'])}"
                for h in st.session_state.history[-3:]
            )
            with st.spinner("Thinking…"):
                fu_result = chain.invoke({"history": history_str, "question": followup_q})
            st.info(fu_result)

with col_side:
    # ── Recent lookups ──────────────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<h4>Recent lookups</h4>', unsafe_allow_html=True)

    if st.session_state.history:
        for item in reversed(st.session_state.history[-6:]):
            codes_str = ", ".join(item["codes"][:3]) if item["codes"] else "–"
            st.markdown(
                f'<div class="history-item"><strong>{codes_str}</strong><br>{item["query"]}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.caption("Your lookups will appear here.")
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Quick examples ──────────────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<h4>Quick examples</h4>', unsafe_allow_html=True)

    examples = [
        "Hypertensive heart disease with heart failure",
        "Acute MI, inferolateral wall, initial encounter",
        "Generalized anxiety disorder",
        "Type 1 diabetes with hypoglycemia",
        "Community-acquired pneumonia, unspecified organism",
        "Fracture of distal radius, right side",
    ]
    for ex in examples:
        if st.button(ex, key=f"ex_{ex}", use_container_width=True):
            st.session_state.condition_text = ex
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # ── ICD chapters quick ref ──────────────────────────────────────────────────
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown('<h4>Common ICD-10 chapters</h4>', unsafe_allow_html=True)
    chapters = {
        "A00–B99": "Infectious diseases",
        "C00–D49": "Neoplasms",
        "E00–E89": "Endocrine / metabolic",
        "F01–F99": "Mental disorders",
        "I00–I99": "Circulatory system",
        "J00–J99": "Respiratory system",
        "K00–K95": "Digestive system",
        "M00–M99": "Musculoskeletal",
        "S00–T88": "Injury / poisoning",
        "Z00–Z99": "Factors influencing health",
    }
    for code_range, desc in chapters.items():
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;font-size:0.8rem;padding:3px 0;border-bottom:0.5px solid #f1f5f9;">'
            f'<span style="font-family:monospace;color:#2d6a9f;font-weight:600;">{code_range}</span>'
            f'<span style="color:#64748b;">{desc}</span></div>',
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)
