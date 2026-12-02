"""Slide-based demo data and preference mapping. The seven-rule engine is unchanged."""
import fuzzy_engine as engine

VERSION = "3.0-preference-demo"
LABELS = {"children": "Family plans", "drinking": "Drinking", "age": "Age",
          "distance": "Distance", "activity": "Activity", "smoking": "Smoking"}
LEVELS = ["Doesn't matter", "Nice to have", "Important", "Deal-breaker"]
CHILDREN = {0: "Don't want children", 5: "Not sure yet", 10: "Want children someday"}
DRINKING = ["Not for me", "Newly teetotal", "Sober curious", "Special occasions",
            "Socially, at the weekend", "Most nights"]
ACTIVITY = {0: "Mostly relaxed", 5: "Active 2-3 times a week", 10: "Active most days"}
DEFAULT_PREFERENCES = {"children": 10, "drinking": 3, "age": (25, 30), "distance": 15, "activity": 5}
DEFAULT_IMPORTANCE = {"children": 2, "drinking": 1, "age": 2, "distance": 2,
                      "activity": 1, "smoking": 3}

# Name, age, km away, family plans, drinking category, activity, smoker, short bio.
# These people and their biographies are entirely fictional.
PROFILE_ROWS = [
    ("Noah", 31, 8, 10, 4, 5, False, "Architect. Builds excellent plans and questionable pancakes."),
    ("Alex", 29, 6, 10, 3, 5, False, "Teacher. A good walk should always end with cake."),
    ("Sam", 28, 12, 10, 1, 0, False, "Designer. Collects records and very specific coffee opinions."),
    ("Nora", 26, 4, 5, 3, 5, False, "Illustrator. Will draw your dog before learning your surname."),
    ("Milo", 30, 22, 10, 2, 10, False, "Engineer. Weekend hikes, weekday pasta experiments."),
    ("Theo", 29, 7, 10, 3, 5, True, "Chef. Dinner is sorted. Washing up is negotiable."),
    ("Luca", 31, 8, 10, 5, 5, False, "Musician. Knows a tiny venue for every occasion."),
    ("Kai", 24, 10, 0, 4, 10, False, "Photographer. Usually outside, occasionally upside down."),
    ("Arun", 28, 11, 10, 4, 5, True, "Researcher. Enjoys museums, board games and terrible puns."),
    ("Jules", 32, 35, 5, 5, 0, True, "Writer. Can recommend a book for absolutely anything."),
    ("Robin", 35, 48, 0, 0, 10, False, "Gardener. Has more houseplants than matching socks."),
    ("Eli", 27, 65, 10, 3, 5, False, "Nurse. Loves the sea and always packs too many snacks."),
]
PROFILES = [dict(zip(["name", "age", "distance", "children", "drinking", "activity", "smoker", "bio"], row), avatar=i)
            for i, row in enumerate(PROFILE_ROWS)]


def closeness(person, preferences):
    """Turn profile facts into the five 0-10 fit ratings the engine expects."""
    low, high = preferences["age"]
    age_gap = max(low - person["age"], 0, person["age"] - high)
    distance_gap = max(0, person["distance"] - preferences["distance"])
    # These six values reproduce slide 7 for 'special occasions'.
    if preferences["drinking"] == 3:
        drinking = [2, 3, 5, 10, 7, 1][person["drinking"]]
    else:
        drinking = max(0, 10 - 3 * abs(person["drinking"] - preferences["drinking"]))
    return {"children": 10 - abs(person["children"] - preferences["children"]),
            "drinking": drinking, "age": max(0, 10 - 2 * age_gap),
            "distance": max(0, 10 - distance_gap / 5),
            "activity": 10 - abs(person["activity"] - preferences["activity"])}


def importance_inputs(fits, importance):
    # Ignored criteria contribute no mismatch; nice-to-haves soften a mismatch.
    # Multipliers are demo choices, not research estimates.
    weights = [0, 0.35, 1, 1]
    return {f: 10 - weights[importance[f]] * (10 - value) for f, value in fits.items()}


def match_profiles(preferences, importance, method="fuzzy"):
    rows = []
    active = any(importance.values())
    for person in PROFILES:
        raw = closeness(person, preferences)
        adjusted = importance_inputs(raw, importance)
        blocked = [LABELS[f] for f in raw if importance[f] == 3 and raw[f] < 10]
        if person["smoker"] and importance["smoking"] == 3:
            blocked.append("Smoking")
        # Soft smoking preferences affect every compared method equally.
        factor = [1, 0.9, 0.65, 0][importance["smoking"]] if person["smoker"] else 1
        values = {"fuzzy": None, "simple": None}
        if active and not blocked:
            values = {"fuzzy": engine.fuzzy_score(adjusted) * factor,
                      "simple": engine.simple_score(adjusted) * factor}
        rows.append({"person": person, "raw": raw, "inputs": adjusted,
                     "scores": values, "blocked": blocked, "smoking_factor": factor})
    rows.sort(key=lambda r: (bool(r["blocked"]), -(r["scores"][method] or 0)))
    for row in rows:
        score = row["scores"][method]
        row["rank"] = None if score is None else 1 + sum(
            other["scores"][method] is not None and other["scores"][method] > score + 1e-8 for other in rows)
    return rows


def explanation(row, preferences, importance):
    p, fits = row["person"], row["raw"]
    lines = []
    for feature, value in fits.items():
        if importance[feature] == 0:
            lines.append(f"{LABELS[feature]}: ignored, as you requested.")
            continue
        if feature == "age":
            detail = "inside your age range" if value == 10 else f"outside your age range, with {value:.1f}/10 closeness"
        elif feature == "distance":
            detail = f"{p['distance']} km away; " + ("within your distance" if value == 10 else "beyond your preferred distance")
        else:
            detail = "same preference" if value == 10 else "close to your preference" if value >= 7 else "partly aligned" if value >= 5 else "quite different"
        lines.append(f"{LABELS[feature]}: {detail} · {LEVELS[importance[feature]].lower()}.")
    smoke = "smoker" if p["smoker"] else "non-smoker"
    lines.append(f"Smoking: {smoke} · {LEVELS[importance['smoking']].lower()}.")
    return lines
