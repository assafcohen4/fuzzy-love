"""Streamlit reruns this page when I switch engines or edit a fit score."""

import streamlit as st

from matching.ranking import rank_people
from ui.cards import edit_fit_scores, show_me, show_match

st.set_page_config(page_title="Mixed Signals", page_icon="♡", layout="wide")
st.title("Mixed Signals")
profile, results = st.columns([2, 3], gap="large")

with profile:
    show_me()
    fits = edit_fit_scores()

with results:
    engine = st.segmented_control(
        "Rank my matches by",
        ["Fuzzy engine 1", "Fuzzy engine 2", "Average"],
        default="Fuzzy engine 1", required=True, width="stretch",
    )
    if engine == "Fuzzy engine 2":
        st.caption("Sugeno weights · Family plans 5 · Drinking 4 · Age 3 · Distance 2 · Activity 1")

    matches = rank_people(engine, fits)
    for match in matches:
        show_match(match)
