"""Streamlit website for the dating demo. Run with: streamlit run demo.py"""

import streamlit as st

import demo_profiles as data
from advanced_settings import choose_advanced_settings, reset_advanced_settings
from avatars import avatar
from demo_matching import explanation, match_profiles

METHODS = {"Fuzzy logic": "fuzzy", "Simple average": "simple"}


def main():
    st.set_page_config(page_title="Mixed Signals", page_icon="♡", layout="wide")
    st.markdown("""<style>
        .block-container {max-width: 1250px; padding-top: 2rem}
        [data-testid="stVerticalBlockBorderWrapper"] {border-radius: 18px}
        h1 {letter-spacing: -1.5px}
    </style>""", unsafe_allow_html=True)
    if "demo_saved" not in st.session_state:
        reset_demo()

    with st.sidebar:
        preferences, importance = choose_preferences()
        enabled_rules, age_penalty, distance_penalty = choose_advanced_settings()
    st.title("Mixed Signals")
    st.write("Close answers count. Your preferences can change.")
    st.caption("01 Set your dials → 02 Find a match → 03 See why → 04 Revisit")
    matches, saved, revisit = st.tabs(["Your matches", "Saved profiles", "Revisit preferences"])

    with matches:
        method_label = st.radio("Compare rankings", list(METHODS), horizontal=True, key="demo_method")
        rows = match_profiles(
            preferences, importance, METHODS[method_label],
            enabled_rules=enabled_rules, age_penalty=age_penalty, distance_penalty=distance_penalty,
        )
        eligible = [row for row in rows if not row["blocked"]]
        excluded = [row for row in rows if row["blocked"]]
        show_matches(eligible, excluded, method_label, importance)
    with saved:
        show_saved(eligible, excluded, method_label, importance)
    with revisit:
        show_revisit(importance)

    st.caption("12 fictional people · Original brick-toy avatars · Preferences and saved profiles stay in this session")


def reset_demo():
    # Streamlit remembers these values while the visitor clicks around.
    for feature, value in data.DEFAULT_PREFERENCES.items():
        st.session_state[f"demo_pref_{feature}"] = value
    for feature, level in data.DEFAULT_IMPORTANCE.items():
        st.session_state[f"demo_imp_{feature}"] = level

    st.session_state.demo_saved = set()
    st.session_state.demo_dates = 0
    st.session_state.demo_message = ""
    st.session_state.demo_method = "Fuzzy logic"
    st.session_state.demo_review = "smoking"
    reset_advanced_settings()


def importance_dial(feature):
    st.select_slider(
        f"{data.LABELS[feature]} importance", range(len(data.LEVELS)),
        format_func=lambda level: data.LEVELS[level], key=f"demo_imp_{feature}",
    )


def choose_preferences():
    st.header("Lea's preferences")
    st.caption("Lea, 27 · Change your mind whenever you like.")
    st.button("Reset example", on_click=reset_demo, width="stretch")

    with st.expander("Family & lifestyle", expanded=True):
        st.selectbox("Family plans", list(data.CHILDREN), format_func=data.CHILDREN.get, key="demo_pref_children")
        importance_dial("children")
        st.selectbox("Preferred drinking habits", list(data.DRINKING),
                     format_func=data.DRINKING.get, key="demo_pref_drinking")
        importance_dial("drinking")
        st.write("**Prefer a non-smoker**")
        importance_dial("smoking")

    with st.expander("Age, distance & activity"):
        st.slider("Preferred age range", 18, 65, key="demo_pref_age")
        importance_dial("age")
        st.slider("Preferred distance (km)", 5, 100, step=5, key="demo_pref_distance")
        importance_dial("distance")
        st.selectbox("Preferred activity", list(data.ACTIVITY), format_func=data.ACTIVITY.get, key="demo_pref_activity")
        importance_dial("activity")

    st.caption("Ignored = no mismatch penalty. Nice-to-have = a small nudge. "
               "Important = full fit rating. Deal-breaker = must meet your preference.")
    preferences = {name: st.session_state[f"demo_pref_{name}"] for name in data.DEFAULT_PREFERENCES}
    importance = {name: st.session_state[f"demo_imp_{name}"] for name in data.DEFAULT_IMPORTANCE}
    return preferences, importance


def toggle_saved(name):
    saved = st.session_state.demo_saved
    if name in saved:
        saved.remove(name)
    else:
        saved.add(name)


def profile_card(row, method_label, importance, tab):
    person = row["person"]
    name = person["name"]
    with st.container(border=True):
        face, title = st.columns([1, 2.6])
        face.image(avatar(person["avatar"]), width=85)
        title.subheader(f"{name}, {person['age']}")
        smoking = "Smoker" if person["smoker"] else "Non-smoker"
        title.caption(f"{person['distance']} km away · {smoking}")
        st.write(person["bio"])
        st.caption(f"{data.CHILDREN[person['children']]} · {data.DRINKING[person['drinking']]} · {data.ACTIVITY[person['activity']]}")

        scores = row["scores"]
        score = scores[METHODS[method_label]]
        if score is not None:
            st.write(f"**#{row['rank']} · {method_label}: {score:.1f} / 10**")
            st.progress(score / 10)

        # The average can still rank a profile when no selected fuzzy rule applies.
        if scores["simple"] is None:
            st.write("Preferences off · explore freely")
        elif scores["fuzzy"] is None:
            st.caption(f"No enabled fuzzy rule applies · Average {scores['simple']:.1f}")
        else:
            st.caption(f"Fuzzy {scores['fuzzy']:.1f} · Average {scores['simple']:.1f}")

        with st.expander(f"Why you see {name}"):
            for reason in explanation(row, importance):
                st.write(reason)
        label = "♥ Saved" if name in st.session_state.demo_saved else "♡ Save"
        st.button(label, key=f"{tab}_{name}", on_click=toggle_saved, args=(name,), width="stretch")


def show_matches(eligible, excluded, method_label, importance):
    st.subheader(f"{len(eligible)} people to discover")
    if not any(importance.values()):
        st.info("All dials are off, so the profiles are unranked. Turn on a preference to calculate fit.")
    if not eligible:
        st.info("No profiles meet all your deal-breakers. Relax a dial to see more people.")

    columns = st.columns(2)
    for position, row in enumerate(eligible):
        with columns[position % 2]:
            profile_card(row, method_label, importance, "matches")
    if excluded:
        with st.expander(f"{len(excluded)} profiles hidden by your deal-breakers"):
            for row in excluded:
                st.write(f"{row['person']['name']}: {', '.join(row['blocked'])}.")


def show_saved(eligible, excluded, method_label, importance):
    st.subheader("Your saved profiles")
    saved = st.session_state.demo_saved
    if not saved:
        st.info("Save someone from Your matches to find them here.")
    for row in eligible:
        if row["person"]["name"] in saved:
            profile_card(row, method_label, importance, "saved")
    hidden = saved.intersection(row["person"]["name"] for row in excluded)
    if hidden:
        st.caption(f"Saved but currently excluded by your preferences: {', '.join(sorted(hidden))}.")


def soften_preference(feature):
    key = f"demo_imp_{feature}"
    st.session_state[key] -= 1
    level = data.LEVELS[st.session_state[key]]
    st.session_state.demo_message = f"{data.LABELS[feature]} is now {level.lower()}. Your matches have updated."


def show_revisit(importance):
    st.subheader("Feelings change. Your dials can too.")
    st.write("After a few dates, check whether your original preferences still feel right.")
    if st.button("Simulate three dates"):
        st.session_state.demo_dates = 3
    if st.session_state.demo_dates < 3:
        return

    st.caption("Demo check-in · after three dates")
    feature = st.selectbox("Which preference would you like to revisit?", ["smoking", *data.DEFAULT_PREFERENCES],
                           format_func=data.LABELS.get, key="demo_review")
    level = importance[feature]
    st.write(f"**{data.LABELS[feature]} is {data.LEVELS[level].lower()} for you. Still true?**")
    keep, change = st.columns(2)
    if keep.button("Keep my preference", width="stretch"):
        st.session_state.demo_message = "Kept. Your current preference stays in place."
    next_level = data.LEVELS[max(0, level - 1)].lower()
    change.button(f"Soften to {next_level}", on_click=soften_preference, args=(feature,),
                  disabled=level == 0, width="stretch")
    if st.session_state.demo_message:
        st.success(st.session_state.demo_message)


if __name__ == "__main__":
    main()
