"""The original four profiles and fit ratings used in our survey."""

from average_engine import simple_score
from fuzzy_engine import fuzzy_score
from ranking import ranked

BRIEF = ("Imagine you are Lea, 27. You want a non-smoker who wants children one day, "
         "drinks only occasionally, is aged 25-32, lives within 15 km, and is moderately active.")

# These are compatibility judgments, not raw ages or distances.
# The twelve-person demo instead calculates its ratings from profile facts.
DEFAULT_PROFILES = [
    {"name": "Person 1", "smoker": False, "children": 5, "drinking": 10, "age": 9, "distance": 9, "activity": 10,
     "description": "Age 29; unsure about children; occasional drinking; 10 km away; active 2-3 times/week."},
    {"name": "Person 2", "smoker": False, "children": 10, "drinking": 4, "age": 8, "distance": 7, "activity": 8,
     "description": "Age 30; wants children one day; drinks 5 nights/week; 30 km away; active 5 times/week."},
    {"name": "Person 3", "smoker": False, "children": 10, "drinking": 10, "age": 10, "distance": 10, "activity": 10,
     "description": "Age 28; wants children one day; occasional drinking; 5 km away; active 2-3 times/week."},
    {"name": "Person 4", "smoker": True, "children": 10, "drinking": 10, "age": 10, "distance": 10, "activity": 10,
     "description": "Age 26; wants children one day; occasional drinking; 8 km away; active 2-3 times/week."},
]


def rank_profiles(profiles, preferences, method):
    """Apply the survey's smoking filter, then rank the entered fit ratings."""
    score_profile = fuzzy_score if method == "fuzzy" else simple_score
    rows = []
    for person in profiles:
        excluded = preferences["non_smokers_only"] and person["smoker"]
        score = None if excluded else score_profile(person)
        rows.append({"name": person["name"], "excluded": excluded, "score": score})
    return ranked(rows, lambda row: row["score"])
