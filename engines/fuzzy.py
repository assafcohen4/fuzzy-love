"""Calculate an overall match score from five fit ratings.

Start at explain_score() to follow one profile. Its input is already on a
0–10 fit scale: age=8 means the person's age suits Lea 8 out of 10.

How to read the examples: {"age": 8} is a dictionary (look up a value by name).
[4, 7] is a list (items in order). ("some rule", 0.2) is a tuple, used here
to keep two things together: the rule sentence and its strength.
"""

import numpy as np
import skfuzzy as fuzz

from engines import FEATURES

# SCALE is a one-dimensional NumPy array, shape (301,): 301 positions from 0 to 10.
SCALE = np.linspace(0, 10, 301)
# Each triangle is drawn using [left end, peak, right end]. Its peak is 1 high.
# All five features use these same three shapes to interpret a fit rating.
# Each trimf call takes the ruler and 3 corners. It returns an array of 301
# heights, one per position. INPUT_SHAPES holds 3 such arrays; OUTPUT_SHAPES holds 4.
INPUT_SHAPES = {
    "low":    fuzz.trimf(SCALE, [0, 0, 5]),
    "medium": fuzz.trimf(SCALE, [0, 5, 10]),
    "high":   fuzz.trimf(SCALE, [5, 10, 10]),
}
# These triangles describe the whole match. For example, "fair" peaks at 3⅓/10.
OUTPUT_SHAPES = {
    "poor":   fuzz.trimf(SCALE, [0, 0, 10 / 3]),
    "fair":   fuzz.trimf(SCALE, [0, 10 / 3, 20 / 3]),
    "good":   fuzz.trimf(SCALE, [10 / 3, 20 / 3, 10]),
    "strong": fuzz.trimf(SCALE, [20 / 3, 10, 10]),
}


# These are rules 1 to 7 in order. Each pair gives the IF condition and the THEN label.
RULES = (
    ("children, age OR distance fit is low", "poor"),
    ("children fit is medium AND drinking fit is low", "poor"),
    ("children fit is medium AND (drinking fit is medium OR high)", "fair"),
    ("children fit is high AND (drinking OR activity fit is low)", "fair"),
    ("drinking fit is medium AND the other four fits are high", "good"),
    ("all five fits are high", "strong"),
    ("children fit is high AND (drinking fit is medium OR high) AND "
     "(age, distance OR activity fit is medium)", "good"),
)
RULE_LABELS = tuple(f"IF {condition} THEN match is {word}." for condition, word in RULES)
ALL_RULES = frozenset(range(1, len(RULES) + 1))


def memberships_for(rating):
    """Input: one number (int or float, 0 to 10) for one feature.
    Output: one dictionary with 3 text keys. Each value is a float from 0 to 1.

    Call:   memberships_for(4)
    Result: {"low": 0.2, "medium": 0.8, "high": 0.0}
    """
    degrees = {}
    for label, triangle in INPUT_SHAPES.items():
        # At a drinking fit of 4, the low triangle is 0.2 high, medium is 0.8,
        # and high is 0. Each pass through the loop reads one of those heights.
        height = fuzz.interp_membership(SCALE, triangle, rating)
        degrees[label] = float(height)
    return degrees


def apply_rules(memberships):
    """Input: a dictionary with 5 feature names. Each contains another dictionary
    with 3 floats (low, medium, high). That gives us 15 heights from 0 to 1.
    Here is the entire input for Person 2:
        {
            "children": {"low": 0.0, "medium": 0.0, "high": 1.0},
            "drinking": {"low": 0.2, "medium": 0.8, "high": 0.0},
            "age":      {"low": 0.0, "medium": 0.4, "high": 0.6},
            "distance": {"low": 0.0, "medium": 0.6, "high": 0.4},
            "activity": {"low": 0.0, "medium": 0.4, "high": 0.6},
        }

    Output: one dictionary with 7 integer keys (rule numbers 1 to 7).
    Each value is that rule's strength from 0 to 1, before checking enabled_rules.
    Result for Person 2:
        {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.2, 5: 0.4, 6: 0.0, 7: 0.6}
    """
    # Each name below holds the low, medium and high degrees for one feature.
    family = memberships["children"]
    drink = memberships["drinking"]
    age = memberships["age"]
    distance = memberships["distance"]
    activity = memberships["activity"]

    # OR takes the larger degree because either condition is enough.
    # AND takes the smaller degree because both conditions must hold.
    drinking_medium_or_high = max(drink["medium"], drink["high"])
    other_four_high = min(family["high"], age["high"], distance["high"], activity["high"])
    age_distance_or_activity_medium = max(age["medium"], distance["medium"], activity["medium"])

    # The numbers on the left match the English rules above.
    # Read rule 4 from the inside out. For survey Person 2:
    # drinking low OR activity low gives max(0.2, 0) = 0.2.
    # Family high AND that result gives min(1, 0.2) = 0.2 support for "fair".
    return {
        1: max(family["low"], age["low"], distance["low"]),
        2: min(family["medium"], drink["low"]),
        3: min(family["medium"], drinking_medium_or_high),
        4: min(family["high"], max(drink["low"], activity["low"])),
        5: min(drink["medium"], other_four_high),
        6: min(drink["high"], other_four_high),
        7: min(family["high"], drinking_medium_or_high, age_distance_or_activity_medium),
    }


def centroid_score(output_levels):
    """Input: a dictionary with 4 text keys, each with one height from 0 to 1.
    Output: a single float on the 0–10 match scale, or None if every height is 0.

    Call:   centroid_score({"poor": 0.0, "fair": 0.2, "good": 0.6, "strong": 0.0})
    Result: 5.769230769230759
    """
    if max(output_levels.values()) == 0:
        return None  # No rule fired, so there is no area to balance.

    # A cut can fall between two marks on our ruler. Add the positions where
    # each triangle meets its cut so the flat top starts and ends accurately.
    positions = SCALE
    for label, triangle in OUTPUT_SHAPES.items():
        corners = fuzz.interp_universe(SCALE, triangle, output_levels[label])
        positions = np.union1d(positions, corners)

    # positions, heights, clipped and combined are each a row of N numbers.
    # N is the number of ruler marks after adding any new corners.
    combined = np.zeros_like(positions)  # Start with height zero at every mark.
    for label, triangle in OUTPUT_SHAPES.items():
        heights = fuzz.interp_membership(SCALE, triangle, positions)
        # If "fair" has support 0.2, keep its triangle only up to height 0.2.
        clipped = np.minimum(heights, output_levels[label])
        # Where shapes overlap, the taller one forms the outline at that mark.
        combined = np.maximum(combined, clipped)
    # Imagine balancing the shaded area on a finger. The score is the position
    # of your finger along the 0–10 ruler. This balance point is the centroid.
    return float(fuzz.defuzz(positions, combined, "centroid"))


def explain_score(ratings, enabled_rules=ALL_RULES):
    """Input 1, ratings: a dictionary for ONE person. The five required keys
    each hold one fit rating (int or float, 0 to 10). For Person 2:
        ratings = {"children": 10, "drinking": 4, "age": 8, "distance": 7, "activity": 8}

    Input 2, enabled_rules (optional): a collection of integer rule numbers.
    Leave it out for all seven, pass [4, 7] for just those two, or [] for none.

    Output: ONE dictionary with 5 keys. Here is the full result of explain_score(ratings):
        {
            "score": 5.769230769230759,
            "inputs": {"children": 10, "drinking": 4, "age": 8, "distance": 7, "activity": 8},
            "memberships": {
                "children": {"low": 0.0, "medium": 0.0, "high": 1.0},
                "drinking": {"low": 0.2, "medium": 0.8, "high": 0.0},
                "age":      {"low": 0.0, "medium": 0.4, "high": 0.6},
                "distance": {"low": 0.0, "medium": 0.6, "high": 0.4},
                "activity": {"low": 0.0, "medium": 0.4, "high": 0.6},
            },
            "firings": [
                ("IF children, age OR distance fit is low THEN match is poor.", 0.0),
                ("IF children fit is medium AND drinking fit is low THEN match is poor.", 0.0),
                ("IF children fit is medium AND (drinking fit is medium OR high) THEN match is fair.", 0.0),
                ("IF children fit is high AND (drinking OR activity fit is low) THEN match is fair.", 0.2),
                ("IF drinking fit is medium AND the other four fits are high THEN match is good.", 0.4),
                ("IF all five fits are high THEN match is strong.", 0.0),
                ("IF children fit is high AND (drinking fit is medium OR high) AND "
                 "(age, distance OR activity fit is medium) THEN match is good.", 0.6),
            ],
            "output_levels": {"poor": 0.0, "fair": 0.2, "good": 0.6, "strong": 0.0},
        }

    To read one value, first save result = explain_score(ratings).
    result["memberships"]["drinking"]["low"] gives 0.2, the low degree for drinking.
    result["firings"][3] gives the fourth (sentence, strength) pair. Lists start at 0.
    result["firings"][3][1] gives just that rule's strength, 0.2.
    Disabled rules keep their place in the list with strength 0.0. If no enabled
    rule fires, the dictionary still has all five keys and its score is None.
    """
    # 1. Take the five fit ratings and find the low, medium and high degrees for each.
    inputs = {feature: ratings[feature] for feature in FEATURES}
    memberships = {}
    for feature, rating in inputs.items():
        memberships[feature] = memberships_for(rating)

    # 2. Calculate one strength per rule. A rule that "fires" has strength above zero.
    strengths = apply_rules(memberships)
    # 3. Collect the strongest support for each output word. All four start at zero.
    output_levels = dict.fromkeys(OUTPUT_SHAPES, 0.0)
    firings = []
    for number, rule in enumerate(RULES, start=1):
        output_label = rule[1]  # The THEN part, for example "fair".
        strength = strengths[number] if number in enabled_rules else 0.0
        # For Person 2, rules 5 and 7 support "good" at 0.4 and 0.6. Keep 0.6.
        output_levels[output_label] = max(output_levels[output_label], strength)
        # Save the sentence and its strength for anyone reading the explanation.
        firings.append((RULE_LABELS[number - 1], strength))

    # 4. Calculate the centroid and return the intermediate values alongside it.
    return {
        "score": centroid_score(output_levels),
        "inputs": inputs,
        "memberships": memberships,
        "firings": firings,
        "output_levels": output_levels,
    }


def fuzzy_score(ratings, enabled_rules=ALL_RULES):
    """Input 1: a dictionary of 5 named fit ratings (int or float, 0 to 10).
    Input 2 (optional): the rule numbers to use, e.g. [4, 7]. Default: all seven.
    Output: one float on the 0–10 scale, or None if no enabled rule fires.

    ratings = {"children": 10, "drinking": 4, "age": 8, "distance": 7, "activity": 8}
    fuzzy_score(ratings)       returns 5.769230769230759
    fuzzy_score(ratings, [])   returns None
    """
    return explain_score(ratings, enabled_rules)["score"]
