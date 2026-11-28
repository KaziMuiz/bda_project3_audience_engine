"""
Project 3 Streamlit app (professional dark theme with an animated background).
Run it from the root of the repo with:

    py -m streamlit run streamlit_app.py

It reads the result files made by the analysis scripts (data/ and figures/).
It does no new analysis. All the styling lives in the CSS block below.
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).parent
DATA = BASE / "data"
FIGURES = BASE / "figures"

st.set_page_config(
    page_title="Audience Engine | Project 3",
    page_icon="📊",
    layout="wide",
)

# ---------- styling ----------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, .stApp, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer { visibility: hidden; }

/* animated background: 4 layers. Only transform and opacity are animated, so the browser
   runs it on the GPU and scrolling stays smooth. */
.stApp { background: #070b18; }
.stApp::before {
    content: ""; position: fixed; inset: -30%; z-index: 0; pointer-events: none; will-change: transform;
    background:
        radial-gradient(circle at 15% 20%, rgba(99,102,241,.55), transparent 34%),
        radial-gradient(circle at 85% 18%, rgba(236,72,153,.38), transparent 34%),
        radial-gradient(circle at 70% 80%, rgba(20,184,166,.38), transparent 36%),
        radial-gradient(circle at 20% 85%, rgba(168,85,247,.40), transparent 36%),
        radial-gradient(circle at 50% 50%, rgba(56,189,248,.22), transparent 40%);
    animation: drift 20s ease-in-out infinite alternate;
}
.stApp::after {
    content: ""; position: fixed; inset: -30%; z-index: 0; pointer-events: none; will-change: transform;
    background:
        radial-gradient(circle at 60% 20%, rgba(244,114,182,.30), transparent 30%),
        radial-gradient(circle at 30% 60%, rgba(59,130,246,.32), transparent 32%),
        radial-gradient(circle at 90% 60%, rgba(168,85,247,.28), transparent 30%);
    animation: drift2 26s ease-in-out infinite alternate;
}
/* moving grid (the element is 56px bigger and slides 56px, so the loop has no jump) */
[data-testid="stAppViewContainer"]::before {
    content: ""; position: fixed; top: -56px; left: -56px; right: 0; bottom: 0;
    z-index: -1; pointer-events: none; will-change: transform;
    background-image:
        linear-gradient(rgba(255,255,255,.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,.05) 1px, transparent 1px);
    background-size: 56px 56px;
    -webkit-mask-image: radial-gradient(ellipse at center, #000 15%, transparent 78%);
    mask-image: radial-gradient(ellipse at center, #000 15%, transparent 78%);
    animation: gridmove 14s linear infinite;
}
/* floating particles (tiles of 200/300/600px, the element slides 600px, so the loop has no jump) */
[data-testid="stAppViewContainer"]::after {
    content: ""; position: fixed; top: 0; left: 0; right: 0; bottom: -600px;
    z-index: -1; pointer-events: none; will-change: transform, opacity;
    background-image:
        radial-gradient(circle, rgba(255,255,255,.85) 0, rgba(255,255,255,.85) 1.4px, transparent 2.2px),
        radial-gradient(circle, rgba(199,210,254,.75) 0, rgba(199,210,254,.75) 1.8px, transparent 2.8px),
        radial-gradient(circle, rgba(249,168,212,.65) 0, rgba(249,168,212,.65) 2.4px, transparent 3.4px);
    background-size: 200px 200px, 300px 300px, 600px 600px;
    background-position: 40px 30px, 120px 90px, 200px 160px;
    animation: rise 40s linear infinite, twinkle 6s ease-in-out infinite alternate;
}
@keyframes drift {
    0%   { transform: translate(0, 0) scale(1) rotate(0deg); }
    50%  { transform: translate(-8%, 6%) scale(1.25) rotate(6deg); }
    100% { transform: translate(6%, -5%) scale(1.1) rotate(-4deg); }
}
@keyframes drift2 {
    0%   { transform: translate(0, 0) scale(1.1) rotate(0deg); }
    100% { transform: translate(8%, -6%) scale(1) rotate(-6deg); }
}
@keyframes gridmove { from { transform: translate(0, 0); } to { transform: translate(56px, 56px); } }
@keyframes rise { from { transform: translateY(0); } to { transform: translateY(-600px); } }
@keyframes twinkle { from { opacity: .45; } to { opacity: 1; } }

[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent; }
[data-testid="stAppViewContainer"], [data-testid="stSidebar"] { position: relative; z-index: 1; }
[data-testid="stHeader"] { background: transparent; }

/* page content fades in every time you switch section */
.block-container { padding-top: 2.2rem; max-width: 1250px; animation: fadeIn .5s ease; }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

/* sidebar */
[data-testid="stSidebar"] {
    background: rgba(10, 14, 32, .90);
    border-right: 1px solid rgba(255,255,255,.08);
}
.brand { font-size: 1.35rem; font-weight: 800; color: #fff; letter-spacing: -.01em; }
.brand-sub { color: #94a3b8; font-size: .82rem; margin-bottom: 1.2rem; }

/* sidebar navigation */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .35rem; }
.nav-group {
    color: #64748b; font-size: .7rem; font-weight: 700; letter-spacing: .14em;
    text-transform: uppercase; margin: 1.2rem 0 .8rem .35rem;
}
[data-testid="stSidebar"] .stButton button {
    justify-content: flex-start; text-align: left; border-radius: 12px; padding: .55rem .9rem;
    font-weight: 600; background: transparent; color: #cbd5e1; border: 1px solid transparent;
    transition: all .2s ease;
}
[data-testid="stSidebar"] .stButton button > div { justify-content: flex-start; }
[data-testid="stSidebar"] .stButton button p { text-align: left; width: 100%; }
[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(255,255,255,.07); border-color: rgba(255,255,255,.12);
    color: #fff; transform: translateX(4px);
}
[data-testid="stSidebar"] .stButton button[kind="primary"],
[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"],
[data-testid="stSidebar"] .stButton button[kind="primary"]:hover,
[data-testid="stSidebar"] .stButton button[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(90deg, rgba(99,102,241,.9), rgba(168,85,247,.8));
    color: #fff; border-color: rgba(255,255,255,.2); box-shadow: 0 6px 18px rgba(99,102,241,.38);
}
.side-foot { color: #64748b; font-size: .75rem; margin-top: 2rem; padding-left: .35rem; }

/* hero header */
.hero {
    padding: 1.8rem 2.2rem; border-radius: 20px; margin-bottom: 1.6rem;
    background: linear-gradient(135deg, rgba(99,102,241,.28), rgba(236,72,153,.12));
    border: 1px solid rgba(255,255,255,.12);
}
.hero h1 {
    font-size: 2.3rem; font-weight: 800; margin: 0; letter-spacing: -.02em;
    background: linear-gradient(90deg, #e0e7ff, #fbcfe8);
    -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.hero p { color: #cbd5e1; margin: .55rem 0 0; font-size: 1.02rem; }
.badge {
    display: inline-block; padding: .22rem .75rem; margin-bottom: .8rem; border-radius: 999px;
    background: rgba(129,140,248,.2); color: #c7d2fe;
    font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase;
}

/* cards */
.card {
    padding: 1.2rem 1.3rem; margin-bottom: 1rem; border-radius: 16px; min-height: 120px;
    background: rgba(26, 34, 68, .68); border: 1px solid rgba(255,255,255,.1);
    transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;
}
.card:hover {
    transform: translateY(-5px); border-color: rgba(129,140,248,.55);
    box-shadow: 0 12px 30px rgba(99,102,241,.22);
}
.card .value { font-size: 2.1rem; font-weight: 800; color: #fff; line-height: 1.1; }
.card .label { color: #94a3b8; font-size: .78rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; margin-top: .35rem; }
.card h4 { margin: 0 0 .4rem; color: #e0e7ff; font-size: 1.02rem; font-weight: 700; }
.card p  { margin: 0; color: #a5b4cf; font-size: .9rem; line-height: 1.5; }

/* headings, tabs, buttons, charts */
h2, h3 { color: #e2e8f0; font-weight: 700; letter-spacing: -.01em; }
button[data-baseweb="tab"] { font-weight: 600; color: #94a3b8; }
button[data-baseweb="tab"][aria-selected="true"] { color: #e0e7ff; }
[data-baseweb="tab-highlight"] { background-color: #818cf8; }
[data-baseweb="tab-border"] { background-color: rgba(255,255,255,.1); }
.stDownloadButton button { border-radius: 10px; }
[data-testid="stImage"] img {
    background: #fff; padding: 8px; border-radius: 14px;
    box-shadow: 0 4px 12px rgba(0,0,0,.25);
}
[data-testid="stExpander"] details {
    background: rgba(26, 34, 68, .68); border: 1px solid rgba(255,255,255,.1); border-radius: 12px;
    transition: border-color .2s ease;
}
[data-testid="stExpander"] details:hover { border-color: rgba(129,140,248,.5); }
[data-testid="stExpander"] summary { font-weight: 600; color: #e0e7ff; padding: .7rem 1rem; }
[data-testid="stDataFrame"] { border: 1px solid rgba(255,255,255,.1); border-radius: 12px; overflow: hidden; }
@media (prefers-reduced-motion: reduce) {
    .stApp::before, .stApp::after,
    [data-testid="stAppViewContainer"]::before, [data-testid="stAppViewContainer"]::after,
    .block-container { animation: none; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------- helpers ----------
@st.cache_data
def load_csv(name):
    """Read one CSV result file from data/. Returns None if it is missing."""
    path = DATA / name
    return pd.read_csv(path).fillna("") if path.exists() else None


@st.cache_data
def load_json(name):
    path = DATA / name
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def page_header(tag, title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="badge">{tag}</div><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def style_df(df):
    """Slightly lighter background on every second row, so long tables are easier to read."""
    return df.style.apply(
        lambda col: ["background-color: #10183a" if i % 2 else "" for i in range(len(col))], axis=0
    )


def show_table(csv_name):
    df = load_csv(csv_name)
    if df is None:
        st.warning(f"Missing file: data/{csv_name}")
        return
    st.dataframe(style_df(df), use_container_width=True, hide_index=True)
    left, right = st.columns([4, 1])
    left.caption(f"{len(df):,} rows")
    right.download_button(
        "Download CSV", df.to_csv(index=False).encode("utf-8"),
        file_name=csv_name, mime="text/csv", key=f"dl_{csv_name}",
    )


def show_figure(file_name, caption):
    path = FIGURES / file_name
    if path.exists():
        st.image(str(path), caption=caption, use_container_width=True)
    else:
        st.warning(f"Missing figure: figures/{file_name}")


def show_charts(charts):
    """Every chart sits in a closed box. Click its title to open it, click again to close it."""
    st.caption("Click a chart title to open it.")
    for file_name, title in charts:
        with st.expander(f"📊  {title}"):
            _, middle, _ = st.columns([1, 4, 1])
            with middle:
                show_figure(file_name, None)


def count_rows(csv_name):
    df = load_csv(csv_name)
    return "–" if df is None else f"{len(df):,}"


def show_any(value, level=0):
    """Show any JSON value: dicts become headings, lists of records become tables."""
    if isinstance(value, dict):
        for key, item in value.items():
            label = str(key).replace("_", " ").title()
            if isinstance(item, (dict, list)):
                st.markdown(f"{'#' * min(3 + level, 5)} {label}")
                show_any(item, level + 1)
            else:
                st.markdown(f"**{label}:** {item}")
    elif isinstance(value, list):
        if value and all(isinstance(i, dict) for i in value):
            st.dataframe(style_df(pd.DataFrame(value)), use_container_width=True, hide_index=True)
        else:
            for item in value:
                if isinstance(item, (dict, list)):
                    show_any(item, level + 1)
                else:
                    st.markdown(f"- {item}")
    else:
        st.write(value)


# ---------- pages ----------
SECTIONS = [
    ("Q1", "Content performance", "How engagement differs by content type, channel type and brand."),
    ("Q2", "Topics", "Which topics people talk about in the comments, and in which languages."),
    ("Q3", "Unusual posts", "Posts whose performance stands out from the rest."),
    ("Q4", "Audience segments", "Groups of commenters with similar behaviour and sentiment."),
    ("Q5", "Recommendations", "Action points that follow from the findings."),
]


def page_overview():
    page_header("Big Data Analytics · Project 3", "Audience Engine",
                "Fashion brand YouTube analysis: what content works, what the audience talks about, "
                "and what to do next.")
    kpis = [
        (count_rows("fashion_posts_labeled.csv"), "Posts analysed"),
        (count_rows("fashion_comments_clean.csv"), "Clean comments"),
        (count_rows("q2_topic_summary.csv"), "Topics found"),
        (count_rows("segment_profiles.csv"), "Audience segments"),
    ]
    cols = st.columns(4)
    for col, (value, label) in zip(cols, kpis):
        col.markdown(f'<div class="card"><div class="value">{value}</div>'
                     f'<div class="label">{label}</div></div>', unsafe_allow_html=True)

    st.subheader("Sections")
    for start in range(0, len(SECTIONS), 3):
        cols = st.columns(3)
        for col, (tag, title, text) in zip(cols, SECTIONS[start:start + 3]):
            col.markdown(f'<div class="card"><h4>{tag} · {title}</h4><p>{text}</p></div>',
                         unsafe_allow_html=True)
    st.caption("Use the menu on the left to open a section.")


def page_q1():
    page_header("Question 1", "Content performance", SECTIONS[0][2])
    st.subheader("Summary tables")
    t1, t2, t3 = st.tabs(["By content type", "By channel type", "By brand"])
    with t1:
        show_table("q1_content_type_summary.csv")
    with t2:
        show_table("q1_channel_type_summary.csv")
    with t3:
        show_table("q1_brand_summary.csv")
    st.subheader("Charts")
    show_charts([
        ("q1_engagement_by_content_type.png", "Engagement by content type"),
        ("q1_engagement_by_channel_type.png", "Engagement: official vs third-party channels"),
        ("q1_engagement_by_brand.png", "Engagement by brand"),
        ("q1_views_per_day_by_content_type.png", "Reach by content type (corrected for video age)"),
    ])


def page_q2():
    page_header("Question 2", "Topics in the comments", SECTIONS[1][2])
    st.subheader("Summary tables")
    t1, t2 = st.tabs(["Topic summary", "Topics by language"])
    with t1:
        show_table("q2_topic_summary.csv")
    with t2:
        show_table("q2_topic_by_language.csv")
    st.subheader("Charts")
    show_charts([
        ("q2_topics.png", "Topics"),
        ("q2_topics_by_language.png", "Topics by language"),
    ])


def page_q3():
    page_header("Question 3", "Unusual posts", SECTIONS[2][2])
    show_table("unusual_posts.csv")


def page_q4():
    page_header("Question 4", "Audience segments", SECTIONS[3][2])
    st.subheader("Summary tables")
    t1, t2 = st.tabs(["Segment profiles", "Segments by brand"])
    with t1:
        show_table("segment_profiles.csv")
    with t2:
        show_table("segment_by_brand.csv")
    st.subheader("Charts")
    show_charts([
        ("q4_segment_sizes.png", "Segment sizes"),
        ("q4_segment_sentiment.png", "Segment sentiment"),
        ("q4_segment_map.png", "Segment map"),
    ])


def page_q5():
    page_header("Question 5", "Recommendations", SECTIONS[4][2])
    recs = load_json("recommendations.json")
    if recs is None:
        st.warning("Missing file: data/recommendations.json")
    else:
        show_any(recs)


PAGES = {
    "Overview": page_overview,
    "Q1 · Content performance": page_q1,
    "Q2 · Topics": page_q2,
    "Q3 · Unusual posts": page_q3,
    "Q4 · Audience segments": page_q4,
    "Q5 · Recommendations": page_q5,
}

# ---------- layout ----------
NAV = [
    ("Main", [("Overview", "🏠")]),
    ("Analysis", [("Q1 · Content performance", "📈"), ("Q2 · Topics", "💬"),
                  ("Q3 · Unusual posts", "🔎"), ("Q4 · Audience segments", "👥")]),
    ("Insights", [("Q5 · Recommendations", "💡")]),
]

if "page" not in st.session_state:
    st.session_state.page = "Overview"

st.sidebar.markdown('<div class="brand">📊 Audience Engine</div>'
                    '<div class="brand-sub">Project 3 · Big Data Analytics</div>',
                    unsafe_allow_html=True)

for group, items in NAV:
    st.sidebar.markdown(f'<div class="nav-group">{group}</div>', unsafe_allow_html=True)
    for name, icon in items:
        is_active = st.session_state.page == name
        if st.sidebar.button(f"{icon}  {name}", key=f"nav_{name}", use_container_width=True,
                             type="primary" if is_active else "secondary"):
            st.session_state.page = name
            st.rerun()

st.sidebar.markdown('<div class="side-foot">Built with Streamlit<br>Data: data/ and figures/ folders</div>',
                    unsafe_allow_html=True)

PAGES[st.session_state.page]()