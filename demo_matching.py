"""Turn a profile and Lea's preferences into five fit ratings, then rank the matches."""

import demo_profiles as demo
from average_engine import simple_score
from fuzzy_engine import ALL_RULES, fuzzy_score
from ranking import ranked

DEFAULT_AGE_PENALTY = 2.0       # Fit points lost per year outside the range.
DEFAULT_DISTANCE_PENALTY = 0.2  # Fit points lost per km beyond the limit.

# Slide 7 assigns these fits when Lea chooses "Special occasions".
SPECIAL_OCCASION_FITS = {
    demo.NO_ALCOHOL: 2,
    demo.NEWLY_TEETOTAL: 3,
    demo.SOBER_CURIOUS: 5,
    demo.SPECIAL_OCCASIONS: 10,
    demo.WEEKENDS: 7,
    demo.MOST_NIGHTS: 1,
}


def drinking_fit(habit, preferred_habit):
    if preferred_habit == demo.SPECIAL_OCCASIONS:
        return SPECIAL_OCCASION_FITS[habit]

    # For the other preferences, each step away on the form costs three points.
    steps_apart = abs(habit - preferred_habit)
    return max(0, 10 - 3 * steps_apart)


def range_gaps(person, preferences):
    """Measure actual years and km outside the limits, before any scoring."""
    youngest, oldest = preferences["age"]
    return {
        "age": max(0, youngest - person["age"], person["age"] - oldest),
        "distance": max(0, person["distance"] - preferences["distance"]),
    }


def fit_ratings(person, preferences, gaps, age_penalty, distance_penalty):
    """Start each fit at 10. Subtract points only for the years or km outside."""
    return {
        "children": 10 - abs(person["children"] - preferences["children"]),
        "drinking": drinking_fit(person["drinking"], preferences["drinking"]),
        "age": max(0, 10 - age_penalty * gaps["age"]),
        "distance": max(0, 10 - distance_penalty * gaps["distance"]),
        "activity": 10 - abs(person["activity"] - preferences["activity"]),
    }


# Lea can forgive some or all of the gap between the raw fit and 10.
MISMATCH_WEIGHT = {
    demo.IGNORE: 0, demo.NICE_TO_HAVE: 0.35, demo.IMPORTANT: 1, demo.DEAL_BREAKER: 1,
}


def importance_inputs(fits, importance):
    """Produce the five numbers both scoring methods will receive."""
    adjusted = {}
    for feature, fit in fits.items():
        gap = 10 - fit
        weight = MISMATCH_WEIGHT[importance[feature]]
        adjusted[feature] = 10 - weight * gap
    return adjusted


def missed_deal_breakers(fits, gaps, smoker, importance):
    reasons = []
    for feature, fit in fits.items():
        # Even a zero-point penalty must respect an explicit age or distance limit.
        outside_preference = gaps[feature] > 0 if feature in gaps else fit < 10
        if importance[feature] == demo.DEAL_BREAKER and outside_preference:
            reasons.append(demo.LABELS[feature])
    if importance["smoking"] == demo.DEAL_BREAKER and smoker:
        reasons.append("Smoking")
    return reasons


# Smoking is handled separately from the five fuzzy inputs, the same way for both rankers.
SMOKER_MULTIPLIER = {
    demo.IGNORE: 1, demo.NICE_TO_HAVE: 0.90, demo.IMPORTANT: 0.65, demo.DEAL_BREAKER: 0,
}


def match_profiles(preferences, importance, method="fuzzy", *, enabled_rules=ALL_RULES,
                   age_penalty=DEFAULT_AGE_PENALTY, distance_penalty=DEFAULT_DISTANCE_PENALTY):
    """Score each eligible person, then rank by the method selected on the website."""
    rows = []
    scoring_enabled = any(importance.values())
    for person in demo.PROFILES:
        gaps = range_gaps(person, preferences)
        fits = fit_ratings(person, preferences, gaps, age_penalty, distance_penalty)
        inputs = importance_inputs(fits, importance)
        blocked = missed_deal_breakers(fits, gaps, person["smoker"], importance)
        factor = SMOKER_MULTIPLIER[importance["smoking"]] if person["smoker"] else 1

        scores = {"fuzzy": None, "simple": None}
        if scoring_enabled and not blocked:
            scores["simple"] = simple_score(inputs) * factor
            fuzzy = fuzzy_score(inputs, enabled_rules)
            if fuzzy is not None:  # At least one enabled rule supports a score.
                scores["fuzzy"] = fuzzy * factor

        rows.append({
            "person": person,
            "raw": fits,
            "gaps": gaps,
            "inputs": inputs,
            "blocked": blocked,
            "smoking_factor": factor,
            "scores": scores,
        })

    return ranked(rows, lambda row: row["scores"][method])


def describe_fit(feature, fit, person, gaps):
    if feature == "age":
        if gaps["age"] == 0:
            return "inside your age range"
        return f"outside your age range, with {fit:.1f}/10 closeness"
    if feature == "distance":
        where = "within your distance" if gaps["distance"] == 0 else "beyond your preferred distance"
        return f"{person['distance']} km away; {where}"
    if fit == 10:
        return "same preference"
    if fit >= 7:
        return "close to your preference"
    if fit >= 5:
        return "partly aligned"
    return "quite different"


def explanation(row, importance):
    """Describe the profile comparisons shown under 'Why you see this person'."""
    person = row["person"]
    lines = []
    for feature, fit in row["raw"].items():
        label = demo.LABELS[feature]
        level = importance[feature]
        if level == demo.IGNORE:
            lines.append(f"{label}: ignored, as you requested.")
        else:
            detail = describe_fit(feature, fit, person, row["gaps"])
            lines.append(f"{label}: {detail} · {demo.LEVELS[level].lower()}.")
    smoking = "smoker" if person["smoker"] else "non-smoker"
    lines.append(f"Smoking: {smoking} · {demo.LEVELS[importance['smoking']].lower()}.")
    return lines
