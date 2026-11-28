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

/* animated background: two layers of soft colour that slowly drift */
.stApp { background: #0b1020; }
.stApp::before {
    content: ""; position: fixed; inset: -25%; z-index: 0; pointer-events: none;
    background:
        radial-gradient(circle at 18% 22%, rgba(99,102,241,.38), transparent 38%),
        radial-gradient(circle at 82% 28%, rgba(236,72,153,.24), transparent 38%),
        radial-gradient(circle at 55% 88%, rgba(20,184,166,.24), transparent 42%);
    animation: drift 24s ease-in-out infinite alternate;
}
.stApp::after {
    content: ""; position: fixed; inset: -25%; z-index: 0; pointer-events: none;
    background:
        radial-gradient(circle at 75% 75%, rgba(56,189,248,.20), transparent 36%),
        radial-gradient(circle at 25% 80%, rgba(168,85,247,.20), transparent 36%);
    animation: drift2 30s ease-in-out infinite alternate;
}
@keyframes drift {
    0%   { transform: translate(0, 0) scale(1) rotate(0deg); }
    100% { transform: translate(-5%, 4%) scale(1.18) rotate(4deg); }
}
@keyframes drift2 {
    0%   { transform: translate(0, 0) scale(1.1) rotate(0deg); }
    100% { transform: translate(5%, -4%) scale(1) rotate(-4deg); }
}

[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent; }
[data-testid="stAppViewContainer"], [data-testid="stSidebar"] { position: relative; z-index: 1; }
[data-testid="stHeader"] { background: transparent; }

/* page content fades in every time you switch section */
.block-container { padding-top: 2.2rem; max-width: 1250px; animation: fadeUp .6s ease both; }
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* sidebar */
[data-testid="stSidebar"] {
    background: rgba(13, 18, 40, .72);
    backdrop-filter: blur(14px);
    border-right: 1px solid rgba(255,255,255,.08);
}
.brand { font-size: 1.35rem; font-weight: 800; color: #fff; letter-spacing: -.01em; }
.brand-sub { color: #94a3b8; font-size: .82rem; margin-bottom: 1.2rem; }

/* hero header */
.hero {
    padding: 1.8rem 2.2rem; border-radius: 20px; margin-bottom: 1.6rem;
    background: linear-gradient(135deg, rgba(99,102,241,.28), rgba(236,72,153,.12));
    border: 1px solid rgba(255,255,255,.12);
    backdrop-filter: blur(10px);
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
    background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1);
    backdrop-filter: blur(12px);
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
button[data-baseweb="tab"] { font-weight: 600; }
.stDownloadButton button { border-radius: 10px; }
[data-testid="stImage"] img {
    background: #fff; padding: 8px; border-radius: 14px;
    box-shadow: 0 8px 24px rgba(0,0,0,.35);
}
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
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


def show_table(csv_name):
    df = load_csv(csv_name)
    if df is None:
        st.warning(f"Missing file: data/{csv_name}")
        return
    st.dataframe(df, use_container_width=True, hide_index=True)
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
            st.dataframe(pd.DataFrame(value), use_container_width=True, hide_index=True)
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
    c1, c2 = st.columns(2)
    with c1:
        show_figure("q1_engagement_by_content_type.png", "Engagement by content type")
        show_figure("q1_engagement_by_brand.png", "Engagement by brand")
    with c2:
        show_figure("q1_engagement_by_channel_type.png", "Engagement by channel type")
        show_figure("q1_views_per_day_by_content_type.png", "Views per day by content type")


def page_q2():
    page_header("Question 2", "Topics in the comments", SECTIONS[1][2])
    st.subheader("Summary tables")
    t1, t2 = st.tabs(["Topic summary", "Topics by language"])
    with t1:
        show_table("q2_topic_summary.csv")
    with t2:
        show_table("q2_topic_by_language.csv")
    st.subheader("Charts")
    c1, c2 = st.columns(2)
    with c1:
        show_figure("q2_topics.png", "Topics")
    with c2:
        show_figure("q2_topics_by_language.png", "Topics by language")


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
    c1, c2, c3 = st.columns(3)
    with c1:
        show_figure("q4_segment_sizes.png", "Segment sizes")
    with c2:
        show_figure("q4_segment_sentiment.png", "Segment sentiment")
    with c3:
        show_figure("q4_segment_map.png", "Segment map")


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
st.sidebar.markdown('<div class="brand">📊 Audience Engine</div>'
                    '<div class="brand-sub">Project 3 · Big Data Analytics</div>',
                    unsafe_allow_html=True)
choice = st.sidebar.radio("Navigate", list(PAGES.keys()), label_visibility="collapsed")
PAGES[choice]()