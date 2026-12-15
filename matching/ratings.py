"""Turn a person's facts into the five fit ratings used by both engines."""

from matching import profiles

# These are demo choices. Both penalties can be changed in the sidebar.
AGE_PENALTY = 2.0       # Points lost per year outside the preferred range.
DISTANCE_PENALTY = 0.2  # Points lost per km beyond the distance limit.

# We chose these scores for Lea's default preference, "Special occasions".
SPECIAL_OCCASION_FITS = {
    profiles.NO_ALCOHOL: 2,
    profiles.NEWLY_TEETOTAL: 3,
    profiles.SOBER_CURIOUS: 5,
    profiles.SPECIAL_OCCASIONS: 10,
    profiles.WEEKENDS: 7,
    profiles.MOST_NIGHTS: 1,
}


def drinking_fit(habit, preference):
    """Compare two drinking choices. For Lea, weekends give a fit of 7/10."""
    if preference == profiles.SPECIAL_OCCASIONS:
        return SPECIAL_OCCASION_FITS[habit]

    # For any other preference, each step away on the form costs three points.
    return max(0, 10 - 3 * abs(habit - preference))


def fit_ratings(person, preferences, age_penalty, distance_penalty):
    """Return five raw fits and the years/km outside Lea's limits.
    Noah is 31. With a 25–30 range he is one year outside, so age fit is 8.
    """
    youngest, oldest = preferences["age"]
    # Inside the range both differences are zero or negative, so the gap is 0.
    years_outside = max(0, youngest - person["age"], person["age"] - oldest)
    km_over = max(0, person["distance"] - preferences["distance"])

    fits = {
        "children": 10 - abs(person["children"] - preferences["children"]),
        "drinking": drinking_fit(person["drinking"], preferences["drinking"]),
        "age": max(0, 10 - age_penalty * years_outside),
        "distance": max(0, 10 - distance_penalty * km_over),
        "activity": 10 - abs(person["activity"] - preferences["activity"]),
    }
    return fits, {"age": years_outside, "distance": km_over}


def missed_deal_breakers(fits, gaps, smoker, importance):
    """Return the reasons to hide a profile, e.g. ["Smoking"] or an empty list."""
    reasons = []
    for feature, fit in fits.items():
        if importance[feature] != profiles.DEAL_BREAKER:
            continue
        # An age or distance limit still applies with a zero point penalty.
        outside = gaps[feature] > 0 if feature in gaps else fit < 10
        if outside:
            reasons.append(profiles.LABELS[feature])
    if smoker and importance["smoking"] == profiles.DEAL_BREAKER:
        reasons.append("Smoking")
    return reasons


def adjust_for_importance(fits, importance):
    """Return the five ratings that go into both engines.
    A nice-to-have keeps 35% of the gap. Noah's drinking fit goes from
    7 to 10 - 0.35 × (10 - 7) = 8.95. Important fits stay unchanged.
    """
    ratings = fits.copy()
    for feature, fit in fits.items():
        if importance[feature] == profiles.IGNORE:
            ratings[feature] = 10
        elif importance[feature] == profiles.NICE_TO_HAVE:
            ratings[feature] = 10 - 0.35 * (10 - fit)
    return ratings
