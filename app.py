"""Streamlit interface for GeographyTutor."""

from html import escape

import streamlit as st

from config import AppConfig, load_config
from logger import log_interaction
from tutor_agent import TutorAgent


st.set_page_config(
    page_title="GeographyTutor | Explore the world",
    page_icon="🌍",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --navy: #153247;
        --teal: #167c80;
        --sky: #e4f3f5;
        --paper: #fbfaf6;
        --ink: #253b4b;
        --muted: #587080;
        --line: #dce7e5;
    }
    .stApp { background: var(--paper); color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(251, 250, 246, 0.94); }
    [data-testid="stMain"] > div { padding-top: 2rem; }
    [data-testid="stSidebar"] {
        background: #edf4f1;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong {
        color: #19394d !important;
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {
        color: #153247 !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] ul {
        color: #19394d !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li::marker {
        color: #167c80;
    }
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] [data-testid="stCaptionContainer"] {
        color: #253b4b;
    }
    h1, h2, h3 { color: var(--navy); letter-spacing: -0.025em; }
    .hero {
        padding: 1.65rem 1.75rem 1.45rem;
        margin: 0 0 1.5rem;
        border: 1px solid var(--line);
        border-radius: 22px;
        background: linear-gradient(125deg, #e8f4f2 0%, #f5f8f3 60%, #e8f2f8 100%);
    }
    .hero-mark { font-size: 2.25rem; line-height: 1; margin-bottom: .65rem; }
    .hero h1 { font-size: clamp(2rem, 6vw, 2.65rem); margin: 0; }
    .hero p { color: var(--muted); font-size: 1.05rem; margin: .55rem 0 0; }
    .section-label {
        color: var(--teal); font-weight: 700; font-size: .79rem;
        letter-spacing: .11em; text-transform: uppercase; margin-bottom: .4rem;
    }
    div[data-testid="stForm"] {
        border: 1px solid var(--line); border-radius: 18px;
        padding: 1.2rem 1.3rem; background: white;
        box-shadow: 0 8px 24px rgba(21, 50, 71, .05);
    }
    div[data-testid="stTextArea"] label { color: var(--navy); font-weight: 650; }
    div[data-testid="stTextArea"] textarea {
        border-radius: 12px; border-color: #cbdad9;
        background: #fff; color: #19394d; font-size: 1rem;
    }
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #607789; opacity: 1;
    }
    div.stButton > button, div[data-testid="stFormSubmitButton"] button {
        border-radius: 11px; min-height: 2.7rem; font-weight: 650;
        transition: transform .15s ease, box-shadow .15s ease;
    }
    div.stButton > button {
        background: #fff;
        color: #153247;
        border: 1px solid #9db8b9;
    }
    div.stButton > button:hover {
        background: #e7f2ef;
        color: #153247;
        border-color: #167c80;
    }
    div.stButton > button:focus-visible,
    div[data-testid="stFormSubmitButton"] button:focus-visible {
        outline: 3px solid #167c80;
        outline-offset: 2px;
    }
    div[data-testid="stFormSubmitButton"] button {
        background: var(--teal); color: white; border: 1px solid var(--teal);
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        background: #11696d; border-color: #11696d; color: white;
        box-shadow: 0 5px 14px rgba(22, 124, 128, .18);
        transform: translateY(-1px);
    }
    .answer-card {
        padding: 1.35rem 1.5rem; border-radius: 18px; margin: 1rem 0;
        background: white; border: 1px solid var(--line);
        box-shadow: 0 8px 24px rgba(21, 50, 71, .06);
    }
    .answer-card.normal { border-left: 5px solid var(--teal); }
    .answer-card.clarify { border-left: 5px solid #d59a32; background: #fffdf7; }
    .answer-card.unknown { border-left: 5px solid #5792bf; background: #f8fbff; }
    .answer-card.error { border-left: 5px solid #c55d58; background: #fff9f8; }
    .answer-title { color: var(--navy); font-weight: 750; font-size: 1.12rem; }
    .answer-copy { color: var(--ink); line-height: 1.7; margin-top: .55rem; }
    .topic-badge {
        display: inline-block; margin-top: .8rem; padding: .24rem .7rem;
        border-radius: 999px; background: var(--sky); color: #145e63;
        font-size: .78rem; font-weight: 700;
    }
    .small-note, .footer-note { color: var(--muted); font-size: .88rem; }
    .footer-note { border-top: 1px solid var(--line); padding-top: 1rem; margin-top: 2.3rem; }
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {
        color: #19394d !important;
    }
    @media (max-width: 640px) {
        [data-testid="stMain"] > div { padding: 1rem .75rem 2rem; }
        .hero { padding: 1.2rem; border-radius: 17px; }
        div[data-testid="stForm"] { padding: .9rem; }
        .answer-card { padding: 1.05rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def use_sample_question(question: str) -> None:
    """Put a sample question into the form on the next Streamlit rerun."""
    st.session_state["question_input"] = question


@st.cache_resource
def get_agent() -> tuple[TutorAgent, AppConfig]:
    config = load_config()
    return TutorAgent.from_json(config.knowledge_base_path), config


agent, config = get_agent()

with st.sidebar:
    st.markdown("## 🧭 Your field guide")
    st.markdown(
        "Answers are grounded in an **approved classroom knowledge base**. "
        "The tutor won't guess outside it."
    )
    st.markdown("### Topics we can explore")
    for topic in agent.topic_names:
        st.markdown(f"- {topic}")
    st.divider()
    st.markdown(
        '<p class="small-note">Ask one clear question at a time. '
        "Please don't include personal information.</p>",
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="hero">
      <div class="hero-mark" aria-hidden="true">🌍</div>
      <h1>GeographyTutor</h1>
      <p>Curious about our world? Let's explore it, one question at a time.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">Ask your question</div>', unsafe_allow_html=True)
with st.form("question_form", clear_on_submit=False):
    question = st.text_area(
        "What would you like to learn about?",
        key="question_input",
        placeholder="For example: Which is the largest ocean?",
        height=105,
        max_chars=500,
        label_visibility="visible",
    )
    submitted = st.form_submit_button("Ask the tutor  →", use_container_width=True)

if submitted:
    if not question.strip():
        st.session_state["tutor_result"] = {
            "state": "error",
            "message": "Type a question first, and then we'll explore it together.",
            "topic": None,
        }
    else:
        result = agent.answer(question, config)
        st.session_state["tutor_result"] = result
        log_interaction(
            question=question,
            matched_topic=result.get("topic"),
            prepared_answer=result.get("prepared_answer", ""),
            final_response=result["message"],
        )

result = st.session_state.get("tutor_result")
if result:
    state = result["state"]
    card_state = {"answer": "normal", "clarification": "clarify"}.get(state, state)
    headings = {
        "answer": "Here's what the field guide says",
        "clarification": "Let's narrow that down",
        "unknown": "Let's explore a supported topic",
        "error": "A little more to get started",
    }
    topic_badge = (
        f'<span class="topic-badge">{escape(result["topic"])}</span>'
        if result.get("topic")
        else ""
    )
    st.markdown(
        f'<div class="answer-card {card_state}">'
        f'<div class="answer-title">{headings[state]}</div>'
        f'<div class="answer-copy">{escape(result["message"])}</div>'
        f"{topic_badge}"
        "</div>",
        unsafe_allow_html=True,
    )
    if result.get("notice"):
        st.info(result["notice"])

st.markdown('<div class="section-label">Try a sample question</div>', unsafe_allow_html=True)
samples = [
    "Which is the largest ocean on Earth?",
    "How many continents are there?",
    "Why are rivers important?",
    "What is climate?",
]
sample_columns = st.columns(2)
for index, sample in enumerate(samples):
    with sample_columns[index % 2]:
        st.button(
            sample,
            key=f"sample_{index}",
            use_container_width=True,
            on_click=use_sample_question,
            args=(sample,),
        )

st.markdown(
    '<div class="footer-note">Made for learning and discovery · '
    "A classroom learning tool, not a substitute for your teacher.</div>",
    unsafe_allow_html=True,
)
