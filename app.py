import re
import uuid
from datetime import datetime

import streamlit as st

st.set_page_config(
    page_title="VeriPulse | News, with context",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------- Luxury ambient editorial styling ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=swap');
    :root { color-scheme: dark; }
    html, body, [data-testid="stAppViewContainer"] {
        background:
          radial-gradient(ellipse at 12% 8%, rgba(164,128,75,.15), transparent 34%),
          radial-gradient(ellipse at 88% 22%, rgba(61,130,101,.13), transparent 36%),
          #0A0A0C;
        color: #F4F1EB;
        font-family: 'DM Sans', sans-serif;
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { right: 1rem; }
    .block-container { max-width: 1120px; padding-top: 2rem; padding-bottom: 4rem; }
    .brand { font-size: 13px; letter-spacing: .18em; font-weight: 700; color: #F4F1EB; }
    .eyebrow { color: #D8C29A; letter-spacing: .2em; text-transform: uppercase; font-size: 10px; }
    .hero {
        font-family: 'Instrument Serif', Georgia, serif;
        font-size: clamp(48px, 7vw, 78px);
        line-height: .98; letter-spacing: -.025em; color: #F4F0E8;
        margin: 24px 0 14px 0;
    }
    .sub { color: rgba(255,255,255,.48); font-size: 15px; line-height: 1.8; }
    .glass {
        background: rgba(255,255,255,.035);
        border: 1px solid rgba(255,255,255,.09);
        border-radius: 22px; padding: 22px;
        box-shadow: 0 18px 70px rgba(0,0,0,.25);
    }
    .muted { color: rgba(255,255,255,.38); font-size: 12px; }
    .mono { font-family: 'DM Mono', monospace; }
    .verdict {
        display: inline-block; border-radius: 99px; padding: 7px 12px;
        font-size: 10px; letter-spacing: .12em; text-transform: uppercase;
        border: 1px solid rgba(255,255,255,.16);
    }
    .verdict-green { color: #B8E5CB; background: rgba(92,180,127,.10); border-color: rgba(92,180,127,.3); }
    .verdict-amber { color: #F0D7A1; background: rgba(220,175,87,.10); border-color: rgba(220,175,87,.3); }
    .verdict-red { color: #F2B5B5; background: rgba(220,100,100,.10); border-color: rgba(220,100,100,.3); }
    .verdict-orange { color: #F3C49B; background: rgba(220,140,80,.10); border-color: rgba(220,140,80,.3); }
    .metric-label { color: rgba(255,255,255,.4); font-size: 11px; }
    .metric-value { color: #F4F1EB; font-family: 'DM Mono', monospace; font-size: 27px; margin-top: 7px; }
    .source-row { border-bottom: 1px solid rgba(255,255,255,.07); padding: 12px 0; }
    div.stButton > button {
        border-radius: 12px; border: 1px solid rgba(255,255,255,.13);
        background: rgba(255,255,255,.055); color: #EEE9DF;
        padding: .55rem 1rem; transition: all .2s ease;
    }
    div.stButton > button:hover { border-color: rgba(216,194,154,.5); color: #D8C29A; background: rgba(255,255,255,.08); }
    div.stButton > button[kind="primary"] {
        background: #E2D1B1; color: #171512; border: none; font-weight: 700;
    }
    div.stButton > button[kind="primary"]:hover { background: #F0DFBF; color: #171512; }
    [data-baseweb="tab-list"] { gap: 8px; }
    [data-baseweb="tab"] { background: rgba(255,255,255,.035); border-radius: 10px; padding: 8px 16px; }
    [data-testid="stFileUploader"] section { background: rgba(255,255,255,.025); border: 1px dashed rgba(255,255,255,.18); }
    textarea, input { background: rgba(255,255,255,.04) !important; }
    hr { border-color: rgba(255,255,255,.08); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Demo analysis engine ----------
EXAMPLES = {
    "Verified news brief": (
        "Reuters reports that the national statistics office published its quarterly "
        "economic report on Tuesday. The report includes tables, named officials and "
        "an official statement from the agency."
    ),
    "Suspicious viral claim": (
        "BREAKING: A secret plan has been exposed and a miracle cure is being hidden "
        "from everyone. Share this before it disappears. No sources are needed because "
        "the truth is obvious."
    ),
    "AI-written explainer": (
        "In conclusion, it is important to understand that language models can generate "
        "text. This generated overview provides a comprehensive perspective and explores "
        "various aspects of the topic."
    ),
    "Unverified opinion blog": (
        "The city is changing quickly, and residents have mixed opinions about the latest "
        "development. The writer argues that officials should publish more information "
        "and invite public feedback."
    ),
}


def analyze_demo(text: str, mode: str, filename: str = "") -> dict:
    """Deterministic demo only. Replace with licensed provider adapters for production."""
    content = (text or "").lower()

    if any(term in content for term in ("secret plan", "miracle cure", "share this before")):
        verdict = "Likely Misleading"
        css = "verdict-red"
        ai_score, credibility, confidence = 91, 18, 88
        summary = (
            "The sample contains sensational framing and unsupported claims. "
            "It should be independently checked; wording alone cannot establish that it is false."
        )
        playful = "CERTIFIED CAP 🤖"
    elif any(term in content for term in ("generated overview", "language models", "in conclusion, it is important")):
        verdict = "Likely AI-Generated"
        css = "verdict-orange"
        ai_score, credibility, confidence = 89, 56, 86
        summary = (
            "The sample shows repetitive phrasing and uniform sentence structure. "
            "These patterns can also occur in human writing, so this is only a screening signal."
        )
        playful = "NICE TRY, ROBOT 🤖"
    elif any(term in content for term in ("reuters", "associated press", "official statement")):
        verdict = "Human-Written & Verified"
        css = "verdict-green"
        ai_score, credibility, confidence = 8, 92, 94
        summary = (
            "The sample resembles an attributable news brief with named institutions "
            "and a traceable publication context. Live source matching is not enabled in demo mode."
        )
        playful = ""
    else:
        verdict = "Human-Written, Unverified"
        css = "verdict-amber"
        ai_score, credibility, confidence = 24, 43, 72
        summary = (
            "The writing appears editorial in style, but there is not enough independent "
            "evidence in the supplied content to verify its central claims."
        )
        playful = ""

    if mode == "image":
        summary = (
            "Image preview received. OCR and C2PA metadata extraction are not connected yet. "
            "Add OCR and provenance providers before using image analysis."
        )
        verdict, css = "Insufficient Evidence", "verdict-amber"
        ai_score, credibility, confidence = 0, 0, 35
        playful = ""

    if mode == "url":
        summary += " The current demo does not fetch the article webpage; it only evaluates the URL text."

    return {
        "id": str(uuid.uuid4()),
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "verdict": verdict,
        "css": css,
        "ai": ai_score,
        "credibility": credibility,
        "confidence": confidence,
        "summary": summary,
        "playful": playful,
        "preview": (text or filename or "Image upload")[:180],
        "sources": [
            ("Independent news wires", "No live match", "Connect a news search provider to compare coverage."),
            ("Primary documentation", "Needs review", "Look for original reports, public records or official statements."),
            ("Google Fact Check", "Not connected", "Configure a Google Fact Check API key to enable claim lookup."),
        ],
        "signals": [
            ("Writing pattern", "High AI-like signals" if ai_score > 75 else "Low / mixed AI-like signals"),
            ("Claim support", "Strong indicators" if credibility > 75 else "Needs corroboration"),
            ("Source trace", "Not live-verified in demo mode"),
        ],
    }


# ---------- Session state ----------
if "history" not in st.session_state:
    st.session_state.history = []
if "bookmarks" not in st.session_state:
    st.session_state.bookmarks = set()
if "result" not in st.session_state:
    st.session_state.result = None

# ---------- Header / hero ----------
left, right = st.columns([3, 1])
with left:
    st.markdown('<div class="brand">◈ &nbsp; VERIPULSE<span style="color:#D8C29A">.</span></div>', unsafe_allow_html=True)
with right:
    st.markdown('<div style="text-align:right" class="muted">SIGNAL OVER NOISE &nbsp; · &nbsp; DEMO MODE</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div style="text-align:center; margin-top:62px">
      <div class="eyebrow">Independent context for a noisy world</div>
      <div class="hero">News deserves<br><span style="color:rgba(255,255,255,.43)">a second look.</span></div>
      <div class="sub">Trace the source. Examine the signals. Make a more informed call.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
st.write("")

# ---------- Input hub ----------
st.markdown('<div class="glass">', unsafe_allow_html=True)
tab_url, tab_text, tab_image = st.tabs(["↗  Article URL", "▤  Paste text", "▧  Image / screenshot"])

with tab_url:
    url_value = st.text_input("Article URL", placeholder="https://example.com/news/article", label_visibility="collapsed", key="url_input")
with tab_text:
    text_value = st.text_area(
        "Article or claim text",
        placeholder="Paste the article, claim, or social post you want to examine…",
        height=150,
        label_visibility="collapsed",
        key="text_input",
    )
with tab_image:
    image_file = st.file_uploader("Upload a screenshot or image", type=["png", "jpg", "jpeg", "webp"], label_visibility="collapsed")
    if image_file:
        st.image(image_file, caption=image_file.name, use_container_width=True)

st.markdown('<div class="muted">Try an example</div>', unsafe_allow_html=True)
example_cols = st.columns(4)
chosen_example = None
for col, (name, sample) in zip(example_cols, EXAMPLES.items()):
    with col:
        if st.button(name, key=f"example_{name}", use_container_width=True):
            chosen_example = sample
if chosen_example:
    st.session_state.text_input = chosen_example
    st.rerun()

st.write("")
analyze_col, privacy_col = st.columns([1, 2])
with analyze_col:
    run_analysis = st.button("🛡  Analyze credibility", type="primary", use_container_width=True)
with privacy_col:
    st.markdown('<div class="muted" style="padding:12px 0">Demo analysis · No account required · History stays in this session</div>', unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# Determine active tab input using the widget state values.
if run_analysis:
    # Prefer whichever input has content; uploaded image takes precedence when present.
    if image_file is not None:
        active_mode, active_text, active_filename = "image", "", image_file.name
    elif text_value.strip():
        active_mode, active_text, active_filename = "text", text_value.strip(), ""
    elif url_value.strip():
        active_mode, active_text, active_filename = "url", url_value.strip(), ""
        if not re.match(r"^https?://", active_text, flags=re.I):
            st.error("Please enter a URL beginning with http:// or https://.")
            st.stop()
    else:
        st.error("Add an article URL, paste some text, or upload an image first.")
        st.stop()

    with st.status("Examining your submission…", expanded=True) as status:
        steps = [
            "Parsing text and input",
            "Running AI linguistic checks",
            "Checking image metadata / C2PA readiness",
            "Cross-referencing trusted news wires",
        ]
        progress = st.progress(0)
        for i, step in enumerate(steps):
            st.write(f"◌  {step}")
            progress.progress((i + 1) * 25)
        result = analyze_demo(active_text, active_mode, active_filename)
        status.update(label="Demo analysis complete", state="complete", expanded=False)

    st.session_state.result = result
    st.session_state.history.insert(0, result)
    st.session_state.history = st.session_state.history[:30]

# ---------- Result dashboard ----------
result = st.session_state.result
if result:
    st.write("")
    st.markdown('<div class="eyebrow">Verification report</div>', unsafe_allow_html=True)
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    top1, top2 = st.columns([5, 1])
    with top1:
        st.markdown(f'<span class="verdict {result["css"]}">● &nbsp; {result["verdict"]}</span>', unsafe_allow_html=True)
        st.markdown(f'<div style="font-family:Instrument Serif,Georgia,serif;font-size:42px;margin-top:16px">{result["verdict"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="sub" style="font-size:13px">{result["summary"]}</div>', unsafe_allow_html=True)
    with top2:
        is_saved = result["id"] in st.session_state.bookmarks
        if st.button("★ Saved" if is_saved else "☆ Save", use_container_width=True):
            if is_saved:
                st.session_state.bookmarks.remove(result["id"])
            else:
                st.session_state.bookmarks.add(result["id"])
            st.rerun()
    if result["playful"]:
        st.markdown(
            f'<div style="text-align:right;color:#F2B5B5;font-weight:800;letter-spacing:.12em;font-size:12px;margin:8px 10px">{result["playful"]}</div>',
            unsafe_allow_html=True,
        )

    st.write("")
    metric_cols = st.columns(3)
    metrics = [
        ("AI-like writing signals", result["ai"]),
        ("Claim credibility signals", result["credibility"]),
        ("Demo confidence", result["confidence"]),
    ]
    for col, (label, number) in zip(metric_cols, metrics):
        with col:
            st.markdown(
                f'<div class="glass"><div class="metric-label">{label}</div><div class="metric-value">{number}%</div></div>',
                unsafe_allow_html=True,
            )
            st.progress(number / 100)

    st.write("")
    source_col, signal_col = st.columns([1.2, 1])
    with source_col:
        st.markdown("#### ◈ Source trace")
        for name, state, detail in result["sources"]:
            st.markdown(
                f'<div class="source-row"><div style="display:flex;justify-content:space-between;gap:12px">'
                f'<span style="font-size:13px;color:#eee">{name}</span>'
                f'<span class="muted">{state}</span></div>'
                f'<div class="muted" style="margin-top:5px">{detail}</div></div>',
                unsafe_allow_html=True,
            )
    with signal_col:
        st.markdown("#### ◌ Signal breakdown")
        for label, value in result["signals"]:
            st.markdown(
                f'<div class="source-row"><div class="muted">{label}</div>'
                f'<div style="font-size:13px;margin-top:5px">{value}</div></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    st.markdown(
        '<div class="glass"><div class="eyebrow">Important context</div>'
        '<div class="muted" style="line-height:1.8;margin-top:10px">'
        'This is a mock simulation, not a live fact-check or forensic AI detector. '
        'AI-writing scores do not prove authorship, and credibility scores do not prove truth. '
        'Verify important claims against original documents and independent reporting.</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- Local session history ----------
with st.expander(f"◷  Verification history ({len(st.session_state.history)})", expanded=False):
    if not st.session_state.history:
        st.caption("Your analyzed reports will appear here during this session.")
    else:
        for item in st.session_state.history:
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(f"**{item['verdict']}**  ·  `{item['created']}`")
                st.caption(item["preview"])
            with c2:
                if st.button("Open", key=f"open_{item['id']}"):
                    st.session_state.result = item
                    st.rerun()

st.markdown(
    """
    <div style="text-align:center;margin-top:70px;padding-top:22px;border-top:1px solid rgba(255,255,255,.08)">
      <div class="muted">VERIPULSE © 2026 &nbsp; · &nbsp; READ BEYOND THE HEADLINE</div>
      <div class="muted" style="margin-top:8px">AI detection is a signal, not a verdict on truth.</div>
    </div>
    """,
    unsafe_allow_html=True,
)
