"""Draw the profile and match list. The engines do all the scoring."""

import streamlit as st

from matching.profiles import ME


def show_me():
    """Show my fixed preferences and how much each one matters to me."""
    youngest, oldest = ME["age_range"]
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.image("ui/avatars/Lea.svg", width=65)
            st.subheader(f"Me · {ME['name']}, {ME['age']}")

        st.markdown("#### My preferences")
        st.table([
            ["Family plans", ME["children"], "Important"],
            ["Drinking", ME["drinking"], "Nice to have"],
            ["Age", f"{youngest}–{oldest} years", "Important"],
            ["Distance", f"Within {ME['max_km']} km", "Important"],
            ["Activity", ME["activity"], "Nice to have"],
            ["Smoking", "Non-smoker", "Deal-breaker"],
        ], hide_index=True, hide_header=True, border="horizontal")
        st.caption("I skip smokers. For drinking and activity, a 1-point gap costs only 0.35 points.")


def show_match(match):
    """Display one person's rank, profile facts and score from the chosen engine."""
    person = match["person"]
    name = person["name"]
    with st.container(border=True, horizontal=True, vertical_alignment="center", wrap=False):
        st.image(f"ui/avatars/{name}.svg", width=56)
        with st.container(gap=None):
            st.markdown(f"**#{match['rank']}  {name}, {person['age']}** · {person['km']} km away")
            st.caption(f"{person['children']} · Drinking: {person['drinking']} · Activity: {person['activity']}")
        st.markdown(f"**:blue[{match['score']:.2f}]** / 10", width="content")
