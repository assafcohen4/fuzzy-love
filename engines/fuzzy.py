"""Mamdani scoring for one person. Start at fuzzy_score() at the bottom.

All examples use Person 2 from the survey. An age fit of 8 means 8/10
for suitability. The engine never needs to know the person's actual age.
"""

import numpy as np
import skfuzzy as fuzz

# Each triangle has 301 heights, one at each mark on the 0–10 scale.
# The three numbers in trimf are [left end, peak, right end].
SCALE = np.linspace(0, 10, 301)

# Input triangles describe ONE fit, such as drinking.
INPUT_SHAPES = {
    "low":    fuzz.trimf(SCALE, [0, 0, 5]),
    "medium": fuzz.trimf(SCALE, [0, 5, 10]),
    "high":   fuzz.trimf(SCALE, [5, 10, 10]),
}

# Output triangles describe the WHOLE match.
OUTPUT_SHAPES = {
    "poor":   fuzz.trimf(SCALE, [0, 0, 10 / 3]),
    "fair":   fuzz.trimf(SCALE, [0, 10 / 3, 20 / 3]),
    "good":   fuzz.trimf(SCALE, [10 / 3, 20 / 3, 10]),
    "strong": fuzz.trimf(SCALE, [20 / 3, 10, 10]),
}

# Rule number: (IF condition shown on the website, THEN output triangle).
# If you change an IF condition, edit its wording here and the calculation
# with the same number in apply_rules(). To change THEN, edit the output here.
RULES = {
    1: ("children, age OR distance fit is low", "poor"),
    2: ("children fit is medium AND drinking fit is low", "poor"),
    3: ("children fit is medium AND (drinking fit is medium OR high)", "fair"),
    4: ("children fit is high AND (drinking OR activity fit is low)", "fair"),
    5: ("drinking fit is medium AND the other four fits are high", "good"),
    6: ("all five fits are high", "strong"),
    7: ("children fit is high AND (drinking fit is medium OR high) AND "
        "(age, distance OR activity fit is medium)", "good"),
}


def memberships_for(rating):
    """Read the height of each input triangle at one fit rating.
    Example: 4 → {"low": 0.2, "medium": 0.8, "high": 0.0}.
    """
    degrees = {}
    for label, triangle in INPUT_SHAPES.items():
        degrees[label] = float(fuzz.interp_membership(SCALE, triangle, rating))
    return degrees


def apply_rules(ratings):
    """Five fits in, seven rule strengths out. Person 2 gives
    {1: 0.0, 2: 0.0, 3: 0.0, 4: 0.2, 5: 0.4, 6: 0.0, 7: 0.6}.
    """
    family = memberships_for(ratings["children"])
    drink = memberships_for(ratings["drinking"])
    age = memberships_for(ratings["age"])
    distance = memberships_for(ratings["distance"])
    activity = memberships_for(ratings["activity"])

    # OR takes the larger degree. AND takes the smaller degree.
    drink_medium_or_high = max(drink["medium"], drink["high"])
    other_four_high = min(family["high"], age["high"], distance["high"], activity["high"])
    age_distance_or_activity_medium = max(age["medium"], distance["medium"], activity["medium"])

    # Rule 4 for Person 2: low drinking OR low activity gives max(0.2, 0).
    # Combine that with high family fit using AND: min(1, 0.2) = 0.2.
    return {
        1: max(family["low"], age["low"], distance["low"]),
        2: min(family["medium"], drink["low"]),
        3: min(family["medium"], drink_medium_or_high),
        4: min(family["high"], max(drink["low"], activity["low"])),
        5: min(drink["medium"], other_four_high),
        6: min(drink["high"], other_four_high),
        7: min(family["high"], drink_medium_or_high, age_distance_or_activity_medium),
    }


def combine_shapes(levels):
    """Four cut heights in, one combined outline out.
    For Person 2, fair is cut at 0.2 and good at 0.6. The returned arrays
    pair each possible score with its height, e.g. 6.0 → 0.6.
    """
    # Include the exact points where the cuts meet the sloping sides.
    positions = SCALE
    for label, triangle in OUTPUT_SHAPES.items():
        corners = fuzz.interp_universe(SCALE, triangle, levels[label])
        positions = np.union1d(positions, corners)

    combined = np.zeros_like(positions)
    for label, triangle in OUTPUT_SHAPES.items():
        heights = fuzz.interp_membership(SCALE, triangle, positions)
        clipped = np.minimum(heights, levels[label])  # Cut off the top.
        combined = np.maximum(combined, clipped)      # Keep the taller outline.
    return positions, combined


def fuzzy_score(ratings, enabled_rules=RULES):
    """Return a score out of 10. By default all seven rules are enabled.
    Example: {"children": 10, "drinking": 4, "age": 8, "distance": 7, "activity": 8}
    gives about 5.77. Pass a list such as [4, 7] to use only those rules.
    """
    # 1. Turn the five ratings into memberships and evaluate the seven rules.
    strengths = apply_rules(ratings)

    # 2. Use the strongest enabled rule for each output.
    # Rules 5 and 7 both say "good", so good gets max(0.4, 0.6) = 0.6.
    levels = {"poor": 0, "fair": 0, "good": 0, "strong": 0}
    # Looping over RULES by default gives its keys, the numbers 1 to 7.
    for number in enabled_rules:
        outcome = RULES[number][1]  # Second item in the pair, e.g. "fair".
        levels[outcome] = max(levels[outcome], strengths[number])

    if max(levels.values()) == 0:
        return None  # No enabled rule fired, so there is no area to balance.

    # 3. Combine the cut triangles. Defuzzify by finding the balance point.
    positions, heights = combine_shapes(levels)
    return float(fuzz.centroid(positions, heights))
