"""
Project 3 Streamlit app. Run it from the root of the repo with:

    streamlit run streamlit_app.py

It shows the same five sections as the Flask dashboard. It reads the result
files made by the analysis scripts (data/ and figures/) and does no new analysis.
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).parent
DATA = BASE / "data"
FIGURES = BASE / "figures"

st.set_page_config(page_title="Project 3 - Fashion YouTube Analysis", layout="wide")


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


def show_table(title, csv_name):
    st.subheader(title)
    df = load_csv(csv_name)
    if df is None:
        st.warning(f"Missing file: data/{csv_name}")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def show_figure(file_name, caption):
    path = FIGURES / file_name
    if path.exists():
        st.image(str(path), caption=caption, use_container_width=True)
    else:
        st.warning(f"Missing figure: figures/{file_name}")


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
def page_q1():
    st.header("Q1: Content performance")
    show_table("By content type", "q1_content_type_summary.csv")
    show_table("By channel type", "q1_channel_type_summary.csv")
    show_table("By brand", "q1_brand_summary.csv")
    st.subheader("Charts")
    c1, c2 = st.columns(2)
    with c1:
        show_figure("q1_engagement_by_content_type.png", "Engagement by content type")
        show_figure("q1_engagement_by_brand.png", "Engagement by brand")
    with c2:
        show_figure("q1_engagement_by_channel_type.png", "Engagement by channel type")
        show_figure("q1_views_per_day_by_content_type.png", "Views per day by content type")


def page_q2():
    st.header("Q2: Topics in the comments")
    show_table("Topic summary", "q2_topic_summary.csv")
    show_table("Topics by language", "q2_topic_by_language.csv")
    c1, c2 = st.columns(2)
    with c1:
        show_figure("q2_topics.png", "Topics")
    with c2:
        show_figure("q2_topics_by_language.png", "Topics by language")


def page_q3():
    st.header("Q3: Unusual posts")
    show_table("Posts that stand out", "unusual_posts.csv")


def page_q4():
    st.header("Q4: Audience segments")
    show_table("Segment profiles", "segment_profiles.csv")
    show_table("Segments by brand", "segment_by_brand.csv")
    c1, c2, c3 = st.columns(3)
    with c1:
        show_figure("q4_segment_sizes.png", "Segment sizes")
    with c2:
        show_figure("q4_segment_sentiment.png", "Segment sentiment")
    with c3:
        show_figure("q4_segment_map.png", "Segment map")


def page_q5():
    st.header("Q5: Recommendations")
    recs = load_json("recommendations.json")
    if recs is None:
        st.warning("Missing file: data/recommendations.json")
    else:
        show_any(recs)


PAGES = {
    "Q1: Content performance": page_q1,
    "Q2: Topics": page_q2,
    "Q3: Unusual posts": page_q3,
    "Q4: Audience segments": page_q4,
    "Q5: Recommendations": page_q5,
}

# ---------- layout ----------
st.title("Fashion YouTube Analysis")
st.sidebar.title("Sections")
choice = st.sidebar.radio("Go to", list(PAGES.keys()))
PAGES[choice]()
