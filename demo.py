"""Mixed Signals: local Set -> Match -> Explain -> Revisit demonstration."""
from copy import deepcopy
import streamlit as st
import fuzzy_engine as engine
import demo_matching as model
from avatars import avatar

st.set_page_config(page_title="Mixed Signals", page_icon="♡", layout="wide")
st.markdown("""<style>
.stApp{background:#f3eee4} h1{letter-spacing:-1.5px}
[data-testid="stSidebar"]{background:#e9e3d7}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:18px}
.block-container{max-width:1250px;padding-top:2rem}
</style>""", unsafe_allow_html=True)


def reset_demo():
    # Set widget values explicitly, so browser controls reset with the data.
    for feature, value in model.DEFAULT_PREFERENCES.items():
        st.session_state[f"demo_pref_{feature}"] = deepcopy(value)
    for feature, value in model.DEFAULT_IMPORTANCE.items():
        st.session_state[f"demo_imp_{feature}"] = value
    st.session_state.demo_saved = set()
    st.session_state.demo_dates = 0
    st.session_state.demo_message = ""
    st.session_state.demo_method = "Fuzzy logic"
    st.session_state.demo_explain = "Noah"
    st.session_state.demo_review = "smoking"
    st.session_state.demo_version = model.VERSION


def save_person(name):
    st.session_state.demo_saved.symmetric_difference_update({name})


def soften():
    feature = st.session_state.demo_review
    key = f"demo_imp_{feature}"
    st.session_state[key] = max(0, st.session_state[key] - 1)
    st.session_state.demo_message = f"{model.LABELS[feature]} is now {model.LEVELS[st.session_state[key]].lower()}. Your matches have updated."


def dial(feature):
    st.select_slider(f"{model.LABELS[feature]} importance", options=[0, 1, 2, 3],
                     format_func=lambda n: model.LEVELS[n], key=f"demo_imp_{feature}")


if st.session_state.get("demo_version") != model.VERSION:
    reset_demo()

# 01 SET: choose a preference, then say how much it matters.
with st.sidebar:
    st.header("Lea's preferences")
    st.caption("Lea, 27 · Change your mind whenever you like.")
    st.button("Reset example", on_click=reset_demo, width="stretch")
    with st.expander("Family & lifestyle", expanded=True):
        st.selectbox("Family plans", list(model.CHILDREN), format_func=model.CHILDREN.get, key="demo_pref_children")
        dial("children")
        st.selectbox("Preferred drinking habits", range(len(model.DRINKING)), format_func=lambda n: model.DRINKING[n], key="demo_pref_drinking")
        dial("drinking")
        st.write("**Prefer a non-smoker**")
        dial("smoking")
    with st.expander("Age, distance & activity"):
        st.slider("Preferred age range", 18, 65, key="demo_pref_age")
        dial("age")
        st.slider("Preferred distance (km)", 5, 100, step=5, key="demo_pref_distance")
        dial("distance")
        st.selectbox("Preferred activity", list(model.ACTIVITY), format_func=model.ACTIVITY.get, key="demo_pref_activity")
        dial("activity")
    st.caption("Ignored = no mismatch penalty. Nice-to-have = a small nudge. Important = full fit rating. Deal-breaker = must meet your preference.")

preferences = {f: st.session_state[f"demo_pref_{f}"] for f in model.DEFAULT_PREFERENCES}
importance = {f: st.session_state[f"demo_imp_{f}"] for f in model.LABELS}

st.title("Mixed Signals")
st.write("Close answers count. Your preferences can change.")
st.caption("01 Set your dials → 02 Find a match → 03 See why → 04 Revisit")
discover, saved, revisit, explain = st.tabs(["Your matches", "Saved profiles", "Revisit preferences", "How it works"])

methods = {"Fuzzy logic": "fuzzy", "Simple average": "simple"}
# An open session may still have the removed comparison selected.
if st.session_state.demo_method not in methods:
    st.session_state.demo_method = "Fuzzy logic"
with discover:
    selected_method = st.radio("Compare rankings", list(methods), horizontal=True, key="demo_method")
method = methods[selected_method]
rows = model.match_profiles(preferences, importance, method)
eligible = [r for r in rows if not r["blocked"]]


def profile_card(row, area):
    person = row["person"]
    with st.container(border=True):
        face, title = st.columns([1, 2.6])
        face.image(avatar(person["avatar"]), width=85)
        title.subheader(f"{person['name']}, {person['age']}")
        title.caption(f"{person['distance']} km away · {'Smoker' if person['smoker'] else 'Non-smoker'}")
        st.write(person["bio"])
        st.caption(f"{model.CHILDREN[person['children']]} · {model.DRINKING[person['drinking']]} · {model.ACTIVITY[person['activity']]}")
        score = row["scores"][method]
        if score is None:
            st.write("Preferences off · explore freely")
        else:
            st.write(f"**#{row['rank']} · {selected_method}: {score:.1f} / 10**")
            st.progress(score / 10)
            st.caption(f"Fuzzy {row['scores']['fuzzy']:.1f} · Average {row['scores']['simple']:.1f}")
        with st.expander(f"Why you see {person['name']}"):
            for reason in model.explanation(row, preferences, importance):
                st.write(reason)
        is_saved = person["name"] in st.session_state.demo_saved
        st.button("♥ Saved" if is_saved else "♡ Save", key=f"{area}_{person['name']}",
                  on_click=save_person, args=(person["name"],), width="stretch")


# 02 MATCH and 03 EXPLAIN: profile cards use actual model results.
with discover:
    st.subheader(f"{len(eligible)} people to discover")
    if not any(importance.values()):
        st.info("All dials are off, so the profiles are unranked. Turn on a preference to calculate fit.")
    if not eligible:
        st.info("No profiles meet all your deal-breakers. Relax a dial to see more people.")
    columns = st.columns(2)
    for i, row in enumerate(eligible):
        with columns[i % 2]:
            profile_card(row, "matches")
    blocked = [r for r in rows if r["blocked"]]
    if blocked:
        with st.expander(f"{len(blocked)} profiles hidden by your deal-breakers"):
            for row in blocked:
                st.write(f"{row['person']['name']}: {', '.join(row['blocked'])}.")

with saved:
    liked = [r for r in eligible if r["person"]["name"] in st.session_state.demo_saved]
    st.subheader("Your saved profiles")
    if not st.session_state.demo_saved:
        st.info("Save someone from Your matches to find them here.")
    for row in liked:
        profile_card(row, "saved")
    hidden_saved = st.session_state.demo_saved - {r["person"]["name"] for r in liked}
    if hidden_saved:
        st.caption(f"Saved but currently excluded by your preferences: {', '.join(sorted(hidden_saved))}.")

# 04 REVISIT: simulated check-in, not a real notification or scheduled task.
with revisit:
    st.subheader("Feelings change. Your dials can too.")
    st.write("After a few dates, check whether your original preferences still feel right.")
    if st.button("Simulate three dates"):
        st.session_state.demo_dates = 3
    if st.session_state.demo_dates >= 3:
        st.caption("Demo check-in · after three dates")
        feature = st.selectbox("Which preference would you like to revisit?", ["smoking", *engine.FEATURES], format_func=model.LABELS.get, key="demo_review")
        level = importance[feature]
        st.write(f"**{model.LABELS[feature]} is {model.LEVELS[level].lower()} for you. Still true?**")
        keep, change = st.columns(2)
        if keep.button("Keep my preference", width="stretch"):
            st.session_state.demo_message = "Kept. Your current preference stays in place."
        change.button(f"Soften to {model.LEVELS[max(0, level - 1)].lower()}",
                      on_click=soften, disabled=level == 0, width="stretch")
    if st.session_state.demo_message:
        st.success(st.session_state.demo_message)

with explain:
    st.subheader("From a preference to a recommendation")
    st.write("Profile facts → closeness from 0 to 10 → importance adjustment → the original seven Mamdani rules → fit score.")
    name = st.selectbox("Explore a profile", [p["name"] for p in model.PROFILES], key="demo_explain")
    row = next(r for r in rows if r["person"]["name"] == name)
    st.dataframe([{"Preference": model.LABELS[f], "Closeness / 10": row["raw"][f],
                   "Importance": model.LEVELS[importance[f]], "Engine input / 10": row["inputs"][f]}
                  for f in engine.FEATURES], hide_index=True)
    if row["blocked"]:
        st.info(f"Excluded before scoring: {', '.join(row['blocked'])}.")
    elif row["scores"]["fuzzy"] is not None:
        trace = engine.mamdani(row["inputs"])
        st.write("**Active fuzzy rules**")
        for i, (rule, strength) in enumerate(trace["firings"], 1):
            if strength > 0:
                st.write(f"Rule {i} · {strength:.2f}: {rule}")
        st.write(f"Centroid: **{trace['score']:.2f}/10** · Smoking factor: **{row['smoking_factor']:.2f}** · Final fuzzy fit: **{row['scores']['fuzzy']:.2f}/10**")
    st.caption("Simple average averages the importance-adjusted ratings. Both methods apply the same deal-breakers and smoking factor.")
    st.caption("This is a new demo layer, not the four-profile survey condition. Weights and cutoffs are design examples. All seven original rules and the original survey app remain unchanged.")

st.caption("12 fictional people · Original brick-toy avatars · Runs on this computer · Preferences and saved profiles stay in this session")
