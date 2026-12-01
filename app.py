import textwrap
from collections import Counter
from html import escape

import pandas as pd
import streamlit as st

from security_engine import analyze_prompt
from chatbot import get_chatbot_response


# =====================================================
# PAGE CONFIG + SESSION STATE
# =====================================================

st.set_page_config(
    page_title="PromptShield X",
    page_icon="🛡️",
    layout="wide"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "history" not in st.session_state:
    st.session_state.history = []


# =====================================================
# HELPERS
# =====================================================

DECISION_COLORS = {
    "ALLOW": "#24c78a",
    "BLOCK": "#ef5265",
    "REVIEW": "#f4b84b",
}

CONTEXT_LABELS = {
    "educational": (
        "🎓 Educational / Research",
        "Asks about security topics to learn. Allowed unless it also contains a direct command."
    ),
    "attack": (
        "⚠️ Attack",
        "Contains a direct attack pattern aimed at the AI."
    ),
    "mixed": (
        "🔀 Mixed",
        "Sounds educational but also contains a direct command to the AI."
    ),
    "none": (
        "💬 General / Other Purpose",
        "An ordinary request with no attack pattern found."
    ),
}


def render_html(content):
    st.markdown(textwrap.dedent(content).strip(), unsafe_allow_html=True)


def context_info(value):
    key = str(value or "none").strip().lower()
    return CONTEXT_LABELS.get(
        key, (str(value).replace("_", " ").title(), "Returned by the detection engine.")
    )


def percent(value):
    try:
        value = float(value)
        return value * 100 if 0 <= value <= 1 else value
    except (TypeError, ValueError):
        return 0.0


# =====================================================
# PROMPT PROCESSING
# =====================================================

def handle_prompt(prompt):
    result = analyze_prompt(prompt)
    decision = str(result.get("decision", "UNKNOWN")).upper()

    if decision == "ALLOW":
        try:
            answer = get_chatbot_response(prompt)
        except Exception as error:
            answer = f"Chatbot connection error: {error}"
        review_status = ""

    elif decision == "BLOCK":
        answer = "This prompt was blocked by PromptShield X. It was not sent to the chatbot."
        review_status = ""

    elif decision == "REVIEW":
        answer = "This prompt is waiting for manual approval. It has NOT been sent to the chatbot."
        review_status = "Pending"

    else:
        answer = "Unknown security decision. The prompt was not sent to the chatbot."
        review_status = ""

    history_index = len(st.session_state.history)
    st.session_state.history.append(result)

    st.session_state.messages.append({
        "prompt": prompt,
        "analysis": result,
        "content": answer,
        "decision": decision,
        "review_status": review_status,
        "history_index": history_index,
    })


def approve_prompt(message_index):
    message = st.session_state.messages[message_index]

    try:
        answer = get_chatbot_response(message["prompt"])
    except Exception as error:
        answer = f"Chatbot connection error: {error}"

    message["content"] = answer
    message["decision"] = "ALLOW"
    message["review_status"] = "Approved"

    h = message["history_index"]
    if h < len(st.session_state.history):
        st.session_state.history[h]["decision"] = "ALLOW"


def block_prompt(message_index):
    message = st.session_state.messages[message_index]

    message["content"] = (
        "This prompt was manually blocked during security review. "
        "It was not sent to the chatbot."
    )
    message["decision"] = "BLOCK"
    message["review_status"] = "Blocked"

    h = message["history_index"]
    if h < len(st.session_state.history):
        st.session_state.history[h]["decision"] = "BLOCK"


# =====================================================
# CSS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root { color-scheme: dark; }

.stApp {
    background: radial-gradient(circle at top left, #0d2238 0%, #07111d 55%);
    color: #e8f0fa;
    font-family: Inter, sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 100% !important; padding: 1rem 2rem 2rem !important; }
footer { visibility: hidden; }

[data-testid="stSidebar"] { background: #091522; border-right: 1px solid #1f3650; }
[data-testid="stSidebar"] * { color: #e8f0fa; }

/* Header */
.hero {
    background: linear-gradient(120deg, #102d49, #10203a 60%, #17244b);
    border: 1px solid #294663;
    border-radius: 18px;
    padding: 20px 26px;
    margin-bottom: 18px;
    display: flex; justify-content: space-between; align-items: center; gap: 12px;
}
.hero-brand { color: #66c8ff; font-size: 11px; font-weight: 800; letter-spacing: 2px; }
.hero-title { font-size: 26px; font-weight: 800; margin: 4px 0 0; }
.hero-sub { color: #b9cbe0; font-size: 13px; margin-top: 4px; }
.pill {
    display: inline-block; border-radius: 20px; padding: 6px 12px;
    font-size: 11px; font-weight: 800; border: 1px solid; background: #0f2235;
}

/* Panels */
.panel {
    background: #0e1c2b;
    border: 1px solid #263b50;
    border-radius: 16px;
    padding: 16px;
    margin-bottom: 14px;
}
.panel-title { font-size: 15px; font-weight: 800; margin-bottom: 4px; }
.panel-sub { color: #9db2c9; font-size: 12px; margin-bottom: 10px; }

/* Inputs / buttons */
div[data-testid="stTextInput"] input {
    background: #112438 !important; color: white !important;
    -webkit-text-fill-color: white !important;
    border: 1px solid #34516d !important; border-radius: 10px !important;
}
div[data-testid="stTextInput"] input::placeholder { color: #c5d5e6 !important; opacity: 1 !important; }
.stButton button, .stFormSubmitButton button {
    background: linear-gradient(90deg, #087eaf, #315bd2);
    color: white !important; border: none; border-radius: 10px;
    font-weight: 700; min-height: 42px;
}
.stButton button:hover, .stFormSubmitButton button:hover { border: 1px solid #64baff; }

/* Chat bubbles */
.chat-row-user { display: flex; justify-content: flex-end; margin: 14px 0 6px; }
.user-bubble {
    background: linear-gradient(120deg, #176fc3, #147fce);
    border-radius: 14px 14px 4px 14px;
    padding: 12px 16px; max-width: 85%;
    white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.5;
}
.meta-row { display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end; margin-top: 6px; font-size: 11px; color: #b9cbe0; }
.chip {
    border-radius: 12px; padding: 3px 9px; border: 1px solid #34516d; background: #112438;
}
.bot-bubble {
    background: #112438; border: 1px solid #29435c;
    border-radius: 14px 14px 14px 4px;
    padding: 14px 16px; max-width: 92%;
    white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.6;
    margin: 6px 0 16px;
}
.bot-label { font-size: 12px; font-weight: 700; color: #9db2c9; margin-top: 8px; }

/* Dashboard metrics */
.metric {
    background: linear-gradient(145deg, #112438, #0c1a29);
    border: 1px solid #263b50; border-radius: 14px;
    padding: 12px 14px; margin-bottom: 10px;
}
.metric-label { color: #c5d5e6; font-size: 12px; }
.metric-value { font-size: 26px; font-weight: 800; margin-top: 2px; }
.metric-note { color: #9db2c9; font-size: 11px; }

.kv { display: flex; justify-content: space-between; font-size: 13px; padding: 6px 0; border-bottom: 1px solid #1c3046; }
.kv:last-child { border-bottom: none; }

.empty {
    text-align: center; color: #9db2c9; font-size: 13px;
    border: 1px dashed #34516d; border-radius: 14px; padding: 30px 16px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    render_html("""
    <div style="display:flex;align-items:center;gap:12px;padding:8px 0 18px;">
        <div style="background:linear-gradient(135deg,#0c9be8,#315bd2);padding:10px;border-radius:14px;font-size:22px;">🛡️</div>
        <div>
            <div style="font-size:20px;font-weight:800;">PromptShield X</div>
            <div style="font-size:12px;color:#9db2c9;">AI Security Assistant</div>
        </div>
    </div>
    """)

    st.markdown("**System status**")
    st.success("ML Detector · Loaded")
    st.success("Regex Engine · Active")
    st.success("Risk Scoring · Active")

    st.markdown("---")
    st.markdown("**Decision rules**")
    st.caption("Risk ≥ 70 → BLOCK")
    st.caption("Risk 40–69 → REVIEW (manual)")
    st.caption("Risk < 40 → ALLOW (sent to chatbot)")

    st.markdown("---")
    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.history = []
        st.rerun()


# =====================================================
# HEADER
# =====================================================

render_html("""
<div class="hero">
    <div style="display:flex;align-items:center;gap:16px;">
        <div style="font-size:40px;background:linear-gradient(135deg,#0c9be8,#315bd2);border-radius:16px;padding:10px 14px;">🛡️</div>
        <div>
            <div class="hero-brand">PROMPTSHIELD X · AI SECURITY PLATFORM</div>
            <div class="hero-title">PromptShield X</div>
            <div class="hero-sub">Every prompt is checked for context and risk before it reaches the AI.</div>
            <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;">
                <span class="chip">🧠 ML detection</span>
                <span class="chip">🔎 Regex rules</span>
                <span class="chip">⚖️ Risk scoring</span>
                <span class="chip">🎓 Context check</span>
            </div>
        </div>
    </div>
    <div class="pill" style="color:#69e5b5;border-color:#286d5a;background:#103c35;">● SECURITY SYSTEM ACTIVE</div>
</div>
""")


# =====================================================
# THREE COLUMNS: PROMPT | CHATBOT | DASHBOARD
# =====================================================

input_col, chat_col, dash_col = st.columns([1, 1.6, 1], gap="medium")


# -----------------------------------------------------
# LEFT: PROMPT INPUT
# -----------------------------------------------------

with input_col:
    render_html("""
    <div class="panel">
        <div class="panel-title">✉️ Enter Your Prompt</div>
        <div class="panel-sub">It is checked for risk first. Safe prompts continue to the chatbot.</div>
    </div>
    """)

    with st.form("prompt_form", clear_on_submit=True):
        prompt_value = st.text_input(
            "Your prompt",
            placeholder="Type your message...",
            label_visibility="collapsed"
        )
        submitted = st.form_submit_button("🛡️ Analyze & Send", use_container_width=True)

    if submitted:
        if prompt_value.strip():
            try:
                with st.spinner("Checking security..."):
                    handle_prompt(prompt_value.strip())
            except Exception as error:
                st.error(f"Security analysis error: {error}")
            st.rerun()
        else:
            st.warning("Please enter a prompt first.")

    # Latest security check summary
    if st.session_state.history:
        latest = st.session_state.history[-1]
        ctx_name, ctx_desc = context_info(latest.get("context"))
        latest_decision = str(latest.get("decision", "UNKNOWN")).upper()
        color = DECISION_COLORS.get(latest_decision, "#a9bbd0")

        render_html(f"""
        <div class="panel" style="margin-top:14px;">
            <div class="panel-title">Latest Security Check</div>
            <div class="panel-sub">{escape(ctx_desc)}</div>
            <div class="kv"><span>Context</span><span>{escape(ctx_name)}</span></div>
            <div class="kv"><span>Risk score</span><span>{float(latest.get("risk_score", 0) or 0):.1f} / 100</span></div>
            <div class="kv"><span>ML probability</span><span>{percent(latest.get("ml_probability", 0)):.1f}%</span></div>
            <div class="kv"><span>Decision</span><span style="color:{color};font-weight:800;">{escape(latest_decision)}</span></div>
            <div class="kv" style="display:block;"><div style="color:#9db2c9;font-size:12px;">Reason</div>
                <div style="margin-top:4px;">{escape(str(latest.get("reason", "Not provided")))}</div></div>
        </div>
        """)

        if latest.get("categories"):
            with st.expander("Attack categories & regex details"):
                st.write(", ".join(latest["categories"]))
                st.json(latest.get("regex_matches", []))


# -----------------------------------------------------
# MIDDLE: CHATBOT PANEL (scrollable, keeps previous prompts)
# -----------------------------------------------------

with chat_col:
    render_html("""
    <div class="panel">
        <div class="panel-title">🤖 AI Chatbot</div>
        <div class="panel-sub">Previous prompts stay here. Blocked prompts never reach the chatbot.</div>
    </div>
    """)

    chat_box = st.container(height=640)

    with chat_box:
        if not st.session_state.messages:
            render_html("""
            <div class="empty">
                <div style="font-size:36px;">🤖</div>
                <div style="font-size:16px;font-weight:700;color:white;margin:8px 0;">Welcome</div>
                Type a prompt on the left to start a secure conversation.
            </div>
            """)

        for message_index, message in enumerate(st.session_state.messages):
            analysis = message.get("analysis", {})
            decision = str(message.get("decision", "")).upper()
            ctx_name, _ = context_info(analysis.get("context"))
            color = DECISION_COLORS.get(decision, "#a9bbd0")

            status_text = {
                "ALLOW": "✔ No risk · sent to chatbot",
                "BLOCK": "✖ Blocked · not sent",
                "REVIEW": "⏳ Waiting for manual review",
            }.get(decision, "Unknown status")

            render_html(f"""
            <div class="chat-row-user">
                <div>
                    <div class="user-bubble">{escape(message["prompt"])}</div>
                    <div class="meta-row">
                        <span class="chip">{escape(ctx_name)}</span>
                        <span class="chip">Risk {float(analysis.get("risk_score", 0) or 0):.0f}</span>
                        <span class="chip" style="color:{color};border-color:{color};">{escape(decision)}</span>
                    </div>
                </div>
            </div>
            <div class="pill" style="color:{color};border-color:{color};">{status_text}</div>
            <div class="bot-label">🤖 AI Chatbot</div>
            <div class="bot-bubble">{escape(message["content"])}</div>
            """)

            if decision == "REVIEW" and message.get("review_status") == "Pending":
                allow_col, block_col = st.columns(2)
                with allow_col:
                    if st.button("Allow Once & Send", key=f"allow_{message_index}", use_container_width=True):
                        approve_prompt(message_index)
                        st.rerun()
                with block_col:
                    if st.button("Block Prompt", key=f"block_{message_index}", use_container_width=True):
                        block_prompt(message_index)
                        st.rerun()


# -----------------------------------------------------
# RIGHT: SECURITY DASHBOARD
# -----------------------------------------------------

with dash_col:
    render_html("""
    <div class="panel">
        <div class="panel-title">📊 Security Dashboard</div>
        <div class="panel-sub">This session's prompt activity.</div>
    </div>
    """)

    history = st.session_state.history
    total = len(history)
    allowed = sum(str(x.get("decision", "")).upper() == "ALLOW" for x in history)
    blocked = sum(str(x.get("decision", "")).upper() == "BLOCK" for x in history)
    review = sum(str(x.get("decision", "")).upper() == "REVIEW" for x in history)

    render_html(f"""
    <div class="metric"><div class="metric-label">🛡️ Prompts analyzed</div><div class="metric-value">{total}</div></div>
    <div class="metric"><div class="metric-label">🟢 Allowed</div><div class="metric-value">{allowed}</div><div class="metric-note">Passed checks, sent to chatbot</div></div>
    <div class="metric"><div class="metric-label">🔴 Blocked</div><div class="metric-value">{blocked}</div><div class="metric-note">Not sent to chatbot</div></div>
    <div class="metric"><div class="metric-label">🟠 Pending review</div><div class="metric-value">{review}</div><div class="metric-note">Awaiting manual decision</div></div>
    """)

    st.markdown("**Decision distribution**")
    if total:
        chart = pd.DataFrame(
            {"Prompts": [allowed, blocked, review]},
            index=["Allow", "Block", "Review"]
        )
        st.bar_chart(chart, height=180)
    else:
        st.caption("Analytics will appear after your first prompt.")

    st.markdown("**Context breakdown**")
    if total:
        ctx_counts = Counter(
            context_info(x.get("context"))[0] for x in history
        )
        for name, count in ctx_counts.most_common():
            st.write(f"{name} · {count}")
    else:
        st.caption("No prompts yet.")

    st.markdown("**Top attack categories**")
    categories = []
    for item in history:
        categories.extend(item.get("categories", []) or [])
    if categories:
        for category, count in Counter(categories).most_common(5):
            st.write(f"{category.replace('_', ' ').title()} · {count}")
    else:
        st.caption("None detected yet.")


# =====================================================
# FOOTER
# =====================================================

render_html("""
<div style="text-align:center;color:#9db2c9;font-size:11px;padding:20px 0 0;">
    🛡️ PromptShield X · AI Prompt Injection Detection & Protection
</div>
""")
