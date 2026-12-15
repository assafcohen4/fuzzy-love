"""Start here. Streamlit runs this file from top to bottom after each click."""

import streamlit as st

from matching.ranking import match_profiles
from ui.cards import show_matches, show_saved
from ui.revisit import show_revisit
from ui.sidebar import choose_preferences, choose_settings, reset_demo

st.set_page_config(page_title="Mixed Signals", page_icon="♡", layout="wide")
st.html("""<style>
    .block-container {max-width: 1250px; padding-top: 2rem}
    [data-testid="stVerticalBlockBorderWrapper"] {border-radius: 18px}
    h1 {letter-spacing: -1.5px}
</style>""")

# Session state remembers Lea's choices between clicks.
if "saved" not in st.session_state:
    reset_demo()

with st.sidebar:
    preferences, importance = choose_preferences()
    rules, age_penalty, distance_penalty = choose_settings()

st.title("Mixed Signals")
st.write("Close answers count. Your preferences can change.")
st.caption("01 Set your dials → 02 Find a match → 03 See why → 04 Revisit")
matches_tab, saved_tab, revisit_tab = st.tabs(["Your matches", "Saved profiles", "Revisit preferences"])

with matches_tab:
    methods = {"Fuzzy logic": "fuzzy", "Simple average": "simple"}
    label = st.radio("Compare rankings", list(methods), horizontal=True, key="method")
    matches, excluded = match_profiles(
        preferences, importance, methods[label], rules, age_penalty, distance_penalty
    )
    show_matches(matches, excluded, importance)

with saved_tab:
    # Reuse the same ranking so a saved person's score always stays up to date.
    show_saved(matches, excluded, importance)

with revisit_tab:
    show_revisit(importance)

st.caption("12 fictional people · Original brick-toy avatars · Preferences and saved profiles stay in this session")
