"""Score five fit ratings, each from 0 to 10. Start reading at explain_score()."""

import numpy as np
import skfuzzy as fuzz

from ranking import FEATURES

VERSION = "2.0-direct-fit-ratings"  # Identifies the model in saved survey responses.

# A triangle is defined by three positions: left end, peak, right end.
# All five inputs use the same meanings of low, medium and high.
SCALE = np.linspace(0, 10, 301)
INPUT_SHAPES = {
    "low":    fuzz.trimf(SCALE, [0, 0, 5]),
    "medium": fuzz.trimf(SCALE, [0, 5, 10]),
    "high":   fuzz.trimf(SCALE, [5, 10, 10]),
}
OUTPUT_SHAPES = {
    "poor":   fuzz.trimf(SCALE, [0, 0, 10 / 3]),
    "fair":   fuzz.trimf(SCALE, [0, 10 / 3, 20 / 3]),
    "good":   fuzz.trimf(SCALE, [10 / 3, 20 / 3, 10]),
    "strong": fuzz.trimf(SCALE, [20 / 3, 10, 10]),
}


# The rule book supplies the same wording to the settings panel and score explanation.
# Each entry has a condition (IF) and an output word (THEN).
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


def explain_score(ratings, enabled_rules=ALL_RULES):
    """Follow one person from five fit ratings through the Mamdani calculation."""
    # 1. Read the height of each input shape at the person's rating.
    # For example, an age fit of 8 gives low=0, medium=0.4 and high=0.6.
    memberships = {}
    for feature in FEATURES:
        memberships[feature] = {}
        for word, shape in INPUT_SHAPES.items():
            height = fuzz.interp_membership(SCALE, shape, ratings[feature], zero_outside_x=False)
            memberships[feature][word] = float(height)

    # 2. Evaluate the seven rules. Several rules can apply to the same person.
    strengths = apply_rules(memberships)

    # 3. If two rules say "good", keep the stronger support for "good".
    output_levels = dict.fromkeys(OUTPUT_SHAPES, 0.0)
    firings = []
    for number, (condition, word) in enumerate(RULES, start=1):
        # An unticked rule contributes zero, even when its condition is true.
        strength = strengths[number] if number in enabled_rules else 0.0
        output_levels[word] = max(output_levels[word], strength)
        firings.append((RULE_LABELS[number - 1], strength))

    # 4. Combine the four output shapes and find their balance point.
    # A profile with no firing rule has no shaded area and therefore no centroid.
    score = centroid_score(output_levels) if any(output_levels.values()) else None
    return {
        "score": score,
        "inputs": {feature: ratings[feature] for feature in FEATURES},
        "memberships": memberships,
        "firings": firings,
        "output_levels": output_levels,
    }


def apply_rules(memberships):
    """Calculate a strength from 0 to 1 for each numbered condition in RULES."""
    family = memberships["children"]
    drink = memberships["drinking"]
    age = memberships["age"]
    distance = memberships["distance"]
    activity = memberships["activity"]

    # AND = the weakest required condition. OR = the strongest alternative.
    drinking_medium_or_high = max(drink["medium"], drink["high"])
    other_four_high = min(family["high"], age["high"], distance["high"], activity["high"])
    age_distance_or_activity_medium = max(age["medium"], distance["medium"], activity["medium"])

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
    """Clip each triangle, keep the tallest piece at each position, then balance the area."""
    # Include the exact corners where a cut meets a triangle, even between grid points.
    corners = []
    for word, shape in OUTPUT_SHAPES.items():
        corners.extend(fuzz.interp_universe(SCALE, shape, output_levels[word]))
    positions = np.union1d(SCALE, corners)

    combined = np.zeros_like(positions)
    for word, shape in OUTPUT_SHAPES.items():
        heights = fuzz.interp_membership(SCALE, shape, positions)
        clipped = np.minimum(heights, output_levels[word])
        combined = np.maximum(combined, clipped)
    return float(fuzz.defuzz(positions, combined, "centroid"))


def fuzzy_score(ratings, enabled_rules=ALL_RULES):
    return explain_score(ratings, enabled_rules)["score"]
