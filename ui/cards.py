"""Show the ranked and saved profiles. All scores come from matching/ranking.py."""

import streamlit as st

from matching import profiles
from ui.avatars import avatar


def toggle_saved(name):
    """Click once to save a name in this session. Click again to remove it."""
    saved = st.session_state.saved
    if name in saved:
        saved.remove(name)
    else:
        saved.add(name)


def describe_fit(feature, fit, person, gaps):
    """Turn one raw fit into a short description for the profile card."""
    if feature == "age":
        if gaps["age"] == 0:
            return "inside your age range"
        return f"outside your age range, with {fit:.1f}/10 closeness"
    if feature == "distance":
        where = "within your distance" if gaps["distance"] == 0 else "beyond your preferred distance"
        return f"{person['distance']} km away · {where}"
    if fit == 10:
        return "same preference"
    if fit >= 7:
        return "close to your preference"
    if fit >= 5:
        return "partly aligned"
    return "quite different"


def show_scores(match):
    """Show the selected score first, then the two scores for comparison."""
    score = match["score"]
    if score is not None:
        st.write(f"**#{match['rank']} · {st.session_state.method}: {score:.1f} / 10**")
        st.progress(score / 10)

    fuzzy = match["fuzzy"]
    average = match["simple"]
    if average is None:
        st.write("Preferences off · explore freely")
    elif fuzzy is None:
        st.caption(f"No enabled fuzzy rule applies · Average {average:.1f}")
    else:
        st.caption(f"Fuzzy {fuzzy:.1f} · Average {average:.1f}")


def profile_card(match, importance, tab):
    """Display one person. The tab name gives each Save button a unique key."""
    person = match["person"]
    name = person["name"]
    smoking = "Smoker" if person["smoker"] else "Non-smoker"
    with st.container(border=True):
        face, title = st.columns([1, 2.6])
        face.image(avatar(person["avatar"]), width=85)
        title.subheader(f"{name}, {person['age']}")
        title.caption(f"{person['distance']} km away · {smoking}")
        st.write(person["bio"])
        st.caption(f"{profiles.CHILDREN[person['children']]} · {profiles.DRINKING[person['drinking']]} · "
                   f"{profiles.ACTIVITY[person['activity']]}")
        show_scores(match)

        with st.expander(f"Why you see {name}"):
            for feature, fit in match["fits"].items():
                label = profiles.LABELS[feature]
                level = importance[feature]
                if level == profiles.IGNORE:
                    st.write(f"{label}: ignored, as you requested.")
                else:
                    detail = describe_fit(feature, fit, person, match["gaps"])
                    st.write(f"{label}: {detail} · {profiles.LEVELS[level].lower()}.")
            st.write(f"Smoking: {smoking.lower()} · {profiles.LEVELS[importance['smoking']].lower()}.")

        label = "♥ Saved" if name in st.session_state.saved else "♡ Save"
        st.button(label, key=f"{tab}_{name}", on_click=toggle_saved, args=(name,), width="stretch")


def show_matches(matches, excluded, importance):
    """Show two cards per row, then the reasons other people were hidden."""
    st.subheader(f"{len(matches)} people to discover")
    if not any(importance.values()):
        st.info("All dials are off, so the profiles are unranked. Turn on a preference to calculate fit.")
    if not matches:
        st.info("No profiles meet all your deal-breakers. Relax a dial to see more people.")

    columns = st.columns(2)
    for position, match in enumerate(matches):
        with columns[position % 2]:
            profile_card(match, importance, "matches")
    if excluded:
        with st.expander(f"{len(excluded)} profiles hidden by your deal-breakers"):
            for name, reasons in excluded:
                st.write(f"{name}: {', '.join(reasons)}.")


def show_saved(matches, excluded, importance):
    """Reuse the current cards and flag anyone now hidden by a deal-breaker."""
    st.subheader("Your saved profiles")
    saved = st.session_state.saved
    if not saved:
        st.info("Save someone from Your matches to find them here.")
    for match in matches:
        if match["person"]["name"] in saved:
            profile_card(match, importance, "saved")
    hidden = [name for name, reasons in excluded if name in saved]
    if hidden:
        st.caption(f"Saved but currently excluded by your preferences: {', '.join(sorted(hidden))}.")
