"""Streamlit controls for experimenting with the demo's scoring settings."""

import streamlit as st

from matching.matches import DEFAULT_AGE_PENALTY, DEFAULT_DISTANCE_PENALTY
from engines.fuzzy import ALL_RULES, RULE_LABELS


def reset_advanced_settings():
    st.session_state.age_penalty = DEFAULT_AGE_PENALTY
    st.session_state.distance_penalty = DEFAULT_DISTANCE_PENALTY
    for number in ALL_RULES:
        st.session_state[f"rule_{number}"] = True


def choose_advanced_settings():
    # An already-open demo session also needs defaults when this panel first appears.
    if "age_penalty" not in st.session_state:
        reset_advanced_settings()

    with st.expander("Adjust fuzzy engine"):
        st.write("**Fuzzy rules**")
        st.caption("Tick the rules to use when calculating the fuzzy score.")
        enabled_rules = []
        for number, label in enumerate(RULE_LABELS, start=1):
            if st.checkbox(f"Rule {number}. {label}", key=f"rule_{number}"):
                enabled_rules.append(number)
        if not enabled_rules:
            st.info("Select a rule to calculate fuzzy scores. The average still works.")

        st.write("**Age and distance penalties**")
        st.caption("Both rankers use these deductions. Fit starts at 10 and stops at 0.")
        age_penalty = st.number_input(
            "Points per year outside the age range", min_value=0.0, step=0.1, key="age_penalty",
        )
        distance_penalty = st.number_input(
            "Points per km beyond the distance limit", min_value=0.0, step=0.1, key="distance_penalty",
        )

    return enabled_rules, age_penalty, distance_penalty
