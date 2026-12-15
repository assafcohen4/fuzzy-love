"""Lea's preference controls, rule checkboxes and penalties."""

import streamlit as st

from engines.fuzzy import RULES
from matching import profiles
from matching.ratings import AGE_PENALTY, DISTANCE_PENALTY


def reset_demo():
    """Restore Lea's starting choices and clear this visitor's saved profiles."""
    state = st.session_state
    state.saved = set()
    state.reviewing = False
    state.review = "smoking"
    state.message = ""
    state.method = "Fuzzy logic"
    for feature, value in profiles.DEFAULT_PREFERENCES.items():
        state[feature] = value
    for feature, level in profiles.DEFAULT_IMPORTANCE.items():
        state[f"importance_{feature}"] = level
    state.age_penalty = AGE_PENALTY
    state.distance_penalty = DISTANCE_PENALTY
    for number in RULES:
        state[f"rule_{number}"] = True


def importance_dial(feature):
    """Show one slider. Its key lets the Revisit tab change the same value."""
    st.select_slider(
        f"{profiles.LABELS[feature]} importance", range(4),
        format_func=lambda level: profiles.LEVELS[level], key=f"importance_{feature}",
    )


def choose_preferences():
    """Return two dictionaries, one for Lea's choices and one for their importance."""
    st.header("Lea's preferences")
    st.caption("Lea, 27 · Change your mind whenever you like.")
    st.button("Reset example", on_click=reset_demo, width="stretch")

    with st.expander("Family & lifestyle", expanded=True):
        st.selectbox("Family plans", list(profiles.CHILDREN), format_func=profiles.CHILDREN.get, key="children")
        importance_dial("children")
        st.selectbox("Preferred drinking habits", list(profiles.DRINKING),
                     format_func=profiles.DRINKING.get, key="drinking")
        importance_dial("drinking")
        st.write("**Prefer a non-smoker**")
        importance_dial("smoking")

    with st.expander("Age, distance & activity"):
        st.slider("Preferred age range", 18, 65, key="age")
        importance_dial("age")
        st.slider("Preferred distance (km)", 5, 100, step=5, key="distance")
        importance_dial("distance")
        st.selectbox("Preferred activity", list(profiles.ACTIVITY), format_func=profiles.ACTIVITY.get, key="activity")
        importance_dial("activity")

    st.caption("Ignored = no mismatch penalty. Nice-to-have = a small nudge. "
               "Important = full fit rating. Deal-breaker = must meet your preference.")
    preferences = {name: st.session_state[name] for name in profiles.DEFAULT_PREFERENCES}
    importance = {name: st.session_state[f"importance_{name}"] for name in profiles.DEFAULT_IMPORTANCE}
    return preferences, importance


def choose_settings():
    """Return the checked rule numbers and the two deductions used by both engines."""
    with st.expander("Adjust fuzzy engine"):
        st.write("**Fuzzy rules**")
        st.caption("Tick the rules to use when calculating the fuzzy score.")
        enabled = []
        for number, (condition, outcome) in RULES.items():
            label = f"Rule {number}. IF {condition} THEN match is {outcome}."
            if st.checkbox(label, key=f"rule_{number}"):
                enabled.append(number)
        if not enabled:
            st.info("Select a rule to calculate fuzzy scores. The average still works.")

        st.write("**Age and distance penalties**")
        st.caption("Both rankers use these deductions. Fit starts at 10 and stops at 0.")
        age = st.number_input("Points per year outside the age range", min_value=0.0, step=0.1, key="age_penalty")
        distance = st.number_input("Points per km beyond the distance limit", min_value=0.0, step=0.1,
                                   key="distance_penalty")
    return enabled, age, distance
