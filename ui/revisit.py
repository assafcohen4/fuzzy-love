"""The Revisit preferences tab changes the same dials as the sidebar."""

import streamlit as st

from matching import profiles


def soften_preference(feature):
    """Lower the selected importance by one step before Streamlit reruns demo.py."""
    key = f"importance_{feature}"
    st.session_state[key] -= 1
    level = profiles.LEVELS[st.session_state[key]]
    label = profiles.LABELS[feature]
    st.session_state.message = f"{label} is now {level.lower()}. Your matches have updated."


def show_revisit(importance):
    """After three simulated dates, let the visitor keep or soften one preference."""
    st.subheader("Feelings change. Your dials can too.")
    st.write("After a few dates, check whether your original preferences still feel right.")
    if st.button("Simulate three dates"):
        st.session_state.reviewing = True
    if not st.session_state.reviewing:
        return

    st.caption("Demo check-in · after three dates")
    feature = st.selectbox("Which preference would you like to revisit?", ["smoking", *profiles.DEFAULT_PREFERENCES],
                           format_func=profiles.LABELS.get, key="review")
    level = importance[feature]
    st.write(f"**{profiles.LABELS[feature]} is {profiles.LEVELS[level].lower()} for you. Still true?**")
    keep, change = st.columns(2)
    if keep.button("Keep my preference", width="stretch"):
        st.session_state.message = "Kept. Your current preference stays in place."
    next_level = profiles.LEVELS[max(0, level - 1)].lower()
    change.button(f"Soften to {next_level}", on_click=soften_preference, args=(feature,),
                  disabled=level == 0, width="stretch")
    if st.session_state.message:
        st.success(st.session_state.message)
