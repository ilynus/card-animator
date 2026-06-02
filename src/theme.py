"""
theme.py — PokéCard Animator Design System
Dark, cinematic aesthetic with gold accents.
"""
from __future__ import annotations
import streamlit as st

# ── Color palette ──────────────────────────────────────────────
NAVY    = "#1a2744"
GOLD    = "#f5c542"
GOLD2   = "#ffe080"
BG      = "#08080f"
SURF    = "#12121a"
SURF2   = "#17172a"
BORDER  = "rgba(255,255,255,0.07)"
TEXT    = "#efefef"
MUTED   = "rgba(239,239,239,0.45)"
GREEN   = "#48bb78"
RED     = "#fc8181"


def apply_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Outfit:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

/* ── RESET & BASE ── */
html, body, [data-testid="stAppViewContainer"] {
    background: #08080f !important;
    font-family: 'Outfit', sans-serif !important;
    color: #efefef !important;
}
.main .block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 2rem !important;
    max-width: 1200px !important;
}

/* ── HIDE STREAMLIT CHROME ── */
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden !important; }
[data-testid="stDecoration"] { display: none !important; }

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: linear-gradient(175deg, #060610 0%, #0d0d1e 50%, #10101f 100%) !important;
    border-right: 1px solid rgba(245,197,66,0.15) !important;
}
[data-testid="stSidebar"] * { color: rgba(239,239,239,0.9) !important; }
[data-testid="stSidebarNavLink"] {
    border-radius: 8px !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    color: rgba(239,239,239,0.75) !important;
    transition: all 0.2s !important;
    margin: 0.05rem 0 !important;
}
[data-testid="stSidebarNavLink"]:hover {
    background: rgba(245,197,66,0.08) !important;
    color: #f5c542 !important;
}
[data-testid="stSidebarNavLink"][aria-selected="true"] {
    background: rgba(245,197,66,0.12) !important;
    border-left: 3px solid #f5c542 !important;
    color: #f5c542 !important;
    font-weight: 700 !important;
}
[data-testid="stSidebar"] hr { border-color: rgba(245,197,66,0.1) !important; }
[data-testid="stSidebar"] .stButton button {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    color: rgba(239,239,239,0.9) !important;
    border-radius: 8px !important;
    font-family: 'Outfit', sans-serif !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(245,197,66,0.12) !important;
    border-color: rgba(245,197,66,0.4) !important;
    color: #f5c542 !important;
}

/* ── FILE UPLOADER ── */
[data-testid="stFileUploader"] {
    background: rgba(245,197,66,0.03) !important;
    border: 2px dashed rgba(245,197,66,0.3) !important;
    border-radius: 16px !important;
    padding: 1rem !important;
    transition: all 0.3s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(245,197,66,0.6) !important;
    background: rgba(245,197,66,0.06) !important;
}
[data-testid="stFileUploader"] * { color: #efefef !important; }
[data-testid="stFileUploaderDropzoneInstructions"] div span {
    color: rgba(239,239,239,0.5) !important;
}

/* ── BUTTONS ── */
.stButton button[kind="primary"], .stButton button[data-testid*="primary"] {
    background: linear-gradient(135deg, #f5c542, #ff9800) !important;
    color: #08080f !important;
    border: none !important;
    border-radius: 9px !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 20px rgba(245,197,66,0.3) !important;
}
.stButton button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(245,197,66,0.5) !important;
}
.stButton button:not([kind="primary"]) {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    color: #efefef !important;
    border-radius: 9px !important;
    font-family: 'Outfit', sans-serif !important;
    transition: all 0.2s !important;
}
.stButton button:not([kind="primary"]):hover {
    border-color: rgba(245,197,66,0.4) !important;
    color: #f5c542 !important;
}

/* ── SLIDERS ── */
[data-testid="stSlider"] {
    padding: 0.5rem 0 !important;
}
[data-testid="stSlider"] > div > div > div > div {
    background: linear-gradient(90deg, #f5c542, #ff9800) !important;
}
[data-testid="stSlider"] [data-testid="stThumbValue"] {
    background: #f5c542 !important;
    color: #08080f !important;
    font-weight: 700 !important;
    font-size: 11px !important;
}

/* ── SELECTBOX ── */
[data-testid="stSelectbox"] > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 9px !important;
    color: #efefef !important;
}
[data-testid="stSelectbox"] [data-testid="stWidgetLabel"] p {
    color: rgba(239,239,239,0.6) !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
}

/* ── CHECKBOXES & TOGGLES ── */
[data-testid="stCheckbox"] label { color: #efefef !important; }
[data-testid="stCheckbox"] [data-testid="stMarkdownContainer"] p { color: #efefef !important; }

/* ── PROGRESS BAR ── */
[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #f5c542, #ff9800, #ff6b35) !important;
    border-radius: 99px !important;
}
[data-testid="stProgressBar"] > div {
    background: rgba(255,255,255,0.07) !important;
    border-radius: 99px !important;
}

/* ── METRICS ── */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
}
[data-testid="stMetricLabel"] { color: rgba(239,239,239,0.5) !important; font-size: 0.7rem !important; }
[data-testid="stMetricValue"] { color: #f5c542 !important; font-family: 'Bebas Neue', sans-serif !important; font-size: 2rem !important; }

/* ── EXPANDER ── */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary { color: rgba(239,239,239,0.8) !important; font-weight: 600 !important; }

/* ── ALERTS ── */
[data-testid="stInfo"] {
    background: rgba(66,153,225,0.08) !important;
    border-left: 3px solid #4299e1 !important;
    border-radius: 8px !important;
    color: #efefef !important;
}
[data-testid="stSuccess"] {
    background: rgba(72,187,120,0.08) !important;
    border-left: 3px solid #48bb78 !important;
    border-radius: 8px !important;
    color: #efefef !important;
}
[data-testid="stWarning"] {
    background: rgba(245,197,66,0.08) !important;
    border-left: 3px solid #f5c542 !important;
    border-radius: 8px !important;
    color: #efefef !important;
}
[data-testid="stError"] {
    background: rgba(252,129,129,0.08) !important;
    border-left: 3px solid #fc8181 !important;
    border-radius: 8px !important;
    color: #efefef !important;
}

/* ── DIVIDER ── */
hr { border-color: rgba(245,197,66,0.1) !important; margin: 0.8rem 0 !important; }

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: #08080f; }
::-webkit-scrollbar-thumb { background: rgba(245,197,66,0.3); border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: rgba(245,197,66,0.6); }

/* ── TABS ── */
[data-baseweb="tab-list"] { border-bottom: 2px solid rgba(255,255,255,0.07) !important; gap: 0 !important; }
[data-baseweb="tab"] {
    font-family: 'Outfit', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    color: rgba(239,239,239,0.5) !important;
    border-bottom: 2px solid transparent !important;
    margin-bottom: -2px !important;
    transition: all 0.2s !important;
}
[data-baseweb="tab"]:hover { color: rgba(239,239,239,0.85) !important; }
[aria-selected="true"][data-baseweb="tab"] {
    color: #f5c542 !important;
    border-bottom-color: #f5c542 !important;
    font-weight: 700 !important;
}

/* ── WIDGET LABELS ── */
[data-testid="stWidgetLabel"] p {
    color: rgba(239,239,239,0.55) !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
}

/* ── CARD COMPONENT ── */
.poke-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    transition: all 0.2s ease;
}
.poke-card:hover {
    border-color: rgba(245,197,66,0.25);
    background: rgba(245,197,66,0.03);
}

/* ── KEYFRAMES ── */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(18px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes glowPulse {
    0%,100% { box-shadow: 0 0 20px rgba(245,197,66,0.2); }
    50%      { box-shadow: 0 0 50px rgba(245,197,66,0.5), 0 0 100px rgba(245,197,66,0.15); }
}
@keyframes shimmer {
    0%   { left: -100%; }
    100% { left: 200%; }
}
@keyframes floatAnim {
    0%,100% { transform: translateY(0px) rotate(0deg); }
    33%      { transform: translateY(-10px) rotate(1deg); }
    66%      { transform: translateY(-5px) rotate(-1deg); }
}
@keyframes holoShift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes borderGlow {
    0%,100% { border-color: rgba(245,197,66,0.4); }
    50%      { border-color: rgba(245,197,66,0.9); }
}
@keyframes scanLine {
    0%   { top: 0%; opacity: 0.7; }
    100% { top: 100%; opacity: 0; }
}
@keyframes particleFly {
    0%   { opacity: 1; transform: translate(0, 0) scale(1); }
    100% { opacity: 0; transform: translate(var(--dx), var(--dy)) scale(0); }
}
@keyframes zoomReveal {
    0%   { transform: scale(0.5); opacity: 0; }
    60%  { transform: scale(1.06); }
    100% { transform: scale(1); opacity: 1; }
}

/* ── ANIMATION CARD DISPLAY ── */
.card-display-wrapper {
    position: relative;
    display: inline-block;
    border-radius: 16px;
}
.card-float { animation: floatAnim 5s ease-in-out infinite; }
.card-glow  { animation: glowPulse 3s ease-in-out infinite; }

.holo-overlay {
    position: absolute;
    inset: 0;
    border-radius: 16px;
    background: linear-gradient(
        125deg,
        transparent 18%,
        rgba(255,255,255,0.07) 23%,
        rgba(255,215,0,0.10) 28%,
        rgba(255,80,80,0.08) 33%,
        rgba(80,200,255,0.10) 38%,
        rgba(180,80,255,0.08) 43%,
        transparent 48%
    );
    background-size: 200% 200%;
    animation: holoShift 4s linear infinite;
    pointer-events: none;
    mix-blend-mode: screen;
}
.scan-line {
    position: absolute;
    left: 0; right: 0;
    height: 4px;
    background: linear-gradient(transparent, rgba(245,197,66,0.18), transparent);
    pointer-events: none;
    animation: scanLine 3.5s linear infinite;
}

/* ── PHASE PILLS ── */
.phase-pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 99px;
    font-size: 11px;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.5px;
    border: 1px solid rgba(255,255,255,0.1);
    background: rgba(255,255,255,0.04);
    color: rgba(239,239,239,0.45);
    transition: all 0.3s;
}
.phase-pill.active {
    background: rgba(245,197,66,0.12);
    border-color: rgba(245,197,66,0.5);
    color: #f5c542;
}

/* ── STAT BADGE ── */
.stat-badge {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 8px;
    padding: 8px 12px;
    text-align: center;
}
.stat-badge .label {
    font-size: 9px;
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: rgba(239,239,239,0.4);
    margin-bottom: 3px;
}
.stat-badge .value {
    font-size: 13px;
    font-weight: 700;
    color: #efefef;
}

/* ── INFO BOX ── */
.info-box {
    background: rgba(245,197,66,0.05);
    border: 1px solid rgba(245,197,66,0.2);
    border-left: 3px solid #f5c542;
    border-radius: 10px;
    padding: 12px 16px;
    margin: 8px 0;
}
.info-box.green {
    background: rgba(72,187,120,0.05);
    border-color: rgba(72,187,120,0.2);
    border-left-color: #48bb78;
}
.info-box.red {
    background: rgba(252,129,129,0.05);
    border-color: rgba(252,129,129,0.2);
    border-left-color: #fc8181;
}

/* ── MODE SELECTOR ── */
.mode-btn {
    background: rgba(255,255,255,0.03);
    border: 1.5px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 16px;
    cursor: pointer;
    transition: all 0.2s;
    text-align: center;
}
.mode-btn.selected {
    background: rgba(245,197,66,0.08);
    border-color: #f5c542;
    box-shadow: 0 0 20px rgba(245,197,66,0.15);
}

/* ── STEP INDICATOR ── */
.step-row {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 12px 16px;
    border-radius: 10px;
    margin-bottom: 6px;
    transition: all 0.3s;
}
.step-row.done   { background: rgba(72,187,120,0.06); border: 1px solid rgba(72,187,120,0.2); }
.step-row.active { background: rgba(245,197,66,0.06); border: 1px solid rgba(245,197,66,0.25); }
.step-row.wait   { background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.06); }
.step-num {
    width: 26px; height: 26px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 12px; font-weight: 700; flex-shrink: 0;
    margin-top: 1px;
}
.step-num.done   { background: #48bb78; color: #fff; }
.step-num.active { background: #f5c542; color: #08080f; }
.step-num.wait   { background: rgba(255,255,255,0.1); color: rgba(239,239,239,0.4); }
</style>
"""


# ── Utility HTML helpers ──────────────────────────────────────


def page_header(title: str, subtitle: str = "", emoji: str = "⚡") -> None:
    st.markdown(
        f"""
        <div style="margin-bottom:1.4rem">
          <div style="display:flex;align-items:center;gap:12px;margin-bottom:6px">
            <div style="width:42px;height:42px;border-radius:50%;
              background:linear-gradient(135deg,#f5c542,#ff6b35);
              display:flex;align-items:center;justify-content:center;
              font-size:22px;box-shadow:0 0 20px rgba(245,197,66,.5)">{emoji}</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:clamp(28px,4vw,44px);
              letter-spacing:3px;line-height:1;
              background:linear-gradient(135deg,#f5c542,#ff9800);
              -webkit-background-clip:text;-webkit-text-fill-color:transparent">{title}</div>
          </div>
          {"" if not subtitle else f'<p style="color:rgba(239,239,239,.5);font-size:14px;margin:0;padding-left:54px">{subtitle}</p>'}
          <div style="height:2px;background:linear-gradient(90deg,#f5c542,rgba(245,197,66,.1),transparent);
            margin-top:10px;border-radius:99px"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(text: str, icon: str = "") -> None:
    st.markdown(
        f"""<div style="font-size:11px;font-family:'Space Mono',monospace;
          letter-spacing:1.2px;text-transform:uppercase;
          color:rgba(245,197,66,.7);margin:1.2rem 0 .6rem;
          display:flex;align-items:center;gap:8px">
          {"" if not icon else f'<span>{icon}</span>'}{text}
          <div style="flex:1;height:1px;background:rgba(245,197,66,.15);margin-left:8px"></div>
        </div>""",
        unsafe_allow_html=True,
    )


def stat_badge(label: str, value: str, color: str = "#efefef") -> str:
    return f"""
    <div class="stat-badge">
        <div class="label">{label}</div>
        <div class="value" style="color:{color}">{value}</div>
    </div>"""


def info_box(text: str, style: str = "") -> None:
    cls = f"info-box {style}".strip()
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def phase_pills(current: str) -> None:
    phases = [("upload", "01 UPLOAD"), ("analyze", "02 ANALYSE"),
              ("preview", "03 PREVIEW"), ("animate", "04 ANIMATION")]
    pills = " ".join(
        f'<span class="phase-pill {"active" if p[0] == current else ""}">{p[1]}</span>'
        for p in phases
    )
    st.markdown(f'<div style="display:flex;gap:6px;flex-wrap:wrap">{pills}</div>',
                unsafe_allow_html=True)


def step_row(num: int, title: str, desc: str, state: str) -> None:
    icon = {"done": "✅", "active": "⚡", "wait": str(num)}[state]
    st.markdown(
        f"""<div class="step-row {state}">
          <div class="step-num {state}">{icon}</div>
          <div>
            <div style="font-weight:600;font-size:13px;
              color:{'#48bb78' if state=='done' else '#f5c542' if state=='active' else 'rgba(239,239,239,.6)'}">{title}</div>
            <div style="font-size:11px;color:rgba(239,239,239,.4);margin-top:2px">{desc}</div>
          </div>
        </div>""",
        unsafe_allow_html=True,
    )


def gold_divider() -> None:
    st.markdown(
        '<hr style="border:none;height:1px;background:linear-gradient(90deg,transparent,rgba(245,197,66,.3),transparent);margin:1rem 0">',
        unsafe_allow_html=True,
    )
