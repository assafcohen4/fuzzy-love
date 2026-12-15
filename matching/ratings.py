"""How well does one person fit my preferences? Give each feature 0 to 10."""

from matching.profiles import ME

# These are our design choices for Lea. Her preferred answers get 10.
FAMILY_FIT = {ME["children"]: 10, "Unsure about children": 5, "Doesn't want children": 0}
ACTIVITY_FIT = {ME["activity"]: 10, "Mostly relaxed": 5, "Most days": 5}
DRINKING_FIT = {
    ME["drinking"]: 10,
    "Weekends": 7,
    "Sober curious": 5,
    "Newly teetotal": 3,
    "Not at all": 2,
    "Most nights": 1,
}


def nice_to_have(fit):
    """I only count 35% of the gap for drinking and activity.
    Noah drinks on weekends. His 7 becomes 10 - 0.35 × 3 = 8.95.
    """
    gap = 10 - fit
    return 10 - 0.35 * gap


def fit_ratings(person):
    """Turn one profile into five numbers. Noah gets 10, 8.95, 8, 10, 10."""
    min_age, max_age = ME["age_range"]
    years_outside = 0
    if person["age"] < min_age:
        years_outside = min_age - person["age"]
    if person["age"] > max_age:
        years_outside = person["age"] - max_age

    # Living closer than 15 km costs nothing.
    extra_km = max(0, person["km"] - ME["max_km"])

    # Noah is 31, one year above my limit. His age fit is 10 - 2 = 8.
    # Each extra km costs 0.2 points. Neither fit can fall below zero.
    return {
        "children": FAMILY_FIT[person["children"]],
        "drinking": nice_to_have(DRINKING_FIT[person["drinking"]]),
        "age": max(0, 10 - 2 * years_outside),
        "distance": max(0, 10 - 0.2 * extra_km),
        "activity": nice_to_have(ACTIVITY_FIT[person["activity"]]),
    }
