"""Start here. Streamlit runs this page again when I switch engines."""

import streamlit as st

from matching.ranking import rank_people
from ui.cards import show_me, show_match

st.set_page_config(page_title="Mixed Signals", page_icon="♡", layout="wide")
st.title("Mixed Signals")
profile, results = st.columns([2, 3], gap="large")

with profile:
    show_me()

with results:
    engine = st.segmented_control(
        "Rank my matches by",
        ['Fuzzy logic "engine 1"', "Simple average"],
        default='Fuzzy logic "engine 1"', required=True, width="stretch",
    )
    matches = rank_people(engine)
    for match in matches:
        show_match(match)
