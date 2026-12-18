"""Draw the profile and match list. The engines do all the scoring."""

import streamlit as st

from matching.profiles import ME
from matching.ratings import DEFAULT_FITS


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
            ["Drinking", ME["drinking"], "Important"],
            ["Age", f"{youngest}–{oldest} years", "Important"],
            ["Distance", f"Within {ME['max_km']} km", "Important"],
            ["Activity", ME["activity"], "Nice to have"],
            ["Smoking", "Non-smoker", "Deal-breaker"],
        ], hide_index=True, hide_header=True, border="horizontal")
        st.caption("I skip smokers. For activity, a 1-point gap costs only 0.35 points.")


def edit_fit_scores():
    """Each slider starts at Lea's original score, e.g. Weekends starts at 7."""
    with st.popover("Edit fit scores", width="stretch"):
        st.caption("0 = poor fit · 10 = perfect fit")
        family, drinking, activity = st.tabs(["Family plans", "Drinking", "Activity"])
        tabs = {"children": family, "drinking": drinking, "activity": activity}
        fits = {}
        for feature, tab in tabs.items():
            fits[feature] = {}
            for answer, score in DEFAULT_FITS[feature].items():
                fits[feature][answer] = tab.slider(answer, 0, 10, score)
        return fits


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
