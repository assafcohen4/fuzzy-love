"""The Mamdani engine. Read fuzzy_score() first, then follow its steps."""

import numpy as np
import skfuzzy as fuzz

# A ruler from 0 to 10 with 301 marks. Each triangle has a height at each mark.
# The three numbers in trimf mean [left end, peak, right end].
SCALE = np.linspace(0, 10, 301)

# These triangles describe one feature, for example how well Noah's age fits.
INPUT_SHAPES = {
    "low":    fuzz.trimf(SCALE, [0, 0, 5]),
    "medium": fuzz.trimf(SCALE, [0, 5, 10]),
    "high":   fuzz.trimf(SCALE, [5, 10, 10]),
}

# These triangles describe the whole match.
OUTPUT_SHAPES = {
    "poor":   fuzz.trimf(SCALE, [0, 0, 10 / 3]),
    "fair":   fuzz.trimf(SCALE, [0, 10 / 3, 20 / 3]),
    "good":   fuzz.trimf(SCALE, [10 / 3, 20 / 3, 10]),
    "strong": fuzz.trimf(SCALE, [20 / 3, 10, 10]),
}


def fuzzy_score(ratings):
    """Noah's five fits are 10, 8.95, 8, 10, 10. His final score is about 7.25."""
    rules = apply_rules(ratings)
    combined = combine_shapes(rules)
    # Defuzzification: where would the area under this shape balance?
    return float(fuzz.centroid(SCALE, combined))


def memberships_for(rating):
    """Turn one fit into three degrees. Noah's age fit of 8 gives
    {"low": 0.0, "medium": 0.4, "high": 0.6}.
    """
    degrees = {}
    for word, triangle in INPUT_SHAPES.items():
        degrees[word] = float(fuzz.interp_membership(SCALE, triangle, rating))
    return degrees


def apply_rules(ratings):
    """Five fits go in. Each rule returns a pair like (0.6, "strong")."""
    family = memberships_for(ratings["children"])
    drink = memberships_for(ratings["drinking"])
    age = memberships_for(ratings["age"])
    distance = memberships_for(ratings["distance"])
    activity = memberships_for(ratings["activity"])

    # OR takes the larger degree. AND takes the smaller degree.
    drink_medium_or_high = max(drink["medium"], drink["high"])
    other_four_high = min(family["high"], age["high"], distance["high"], activity["high"])
    age_distance_or_activity_medium = max(age["medium"], distance["medium"], activity["medium"])

    # 1. If family plans, age OR distance fit poorly, the match is poor.
    rule1 = (max(family["low"], age["low"], distance["low"]), "poor")
    # 2. If family fit is medium AND drinking fit is low, the match is poor.
    rule2 = (min(family["medium"], drink["low"]), "poor")
    # 3. If family fit is medium AND drinking fit is medium or high, it's fair.
    rule3 = (min(family["medium"], drink_medium_or_high), "fair")
    # 4. If family fit is high AND drinking or activity fit is low, it's fair.
    rule4 = (min(family["high"], max(drink["low"], activity["low"])), "fair")
    # 5. If drinking fit is medium AND the other four fits are high, it's good.
    rule5 = (min(drink["medium"], other_four_high), "good")
    # 6. If all five fits are high, it's strong. Noah's lowest high degree is 0.6.
    rule6 = (min(drink["high"], other_four_high), "strong")
    # 7. High family fit, medium or high drinking fit, and at least one
    # medium fit for age, distance or activity also give a good match.
    rule7 = (min(family["high"], drink_medium_or_high, age_distance_or_activity_medium), "good")

    return [rule1, rule2, rule3, rule4, rule5, rule6, rule7]


def combine_shapes(rules):
    """Turn the seven rule results into 301 heights, one per mark on the ruler."""
    combined = np.zeros_like(SCALE)
    for strength, word in rules:
        # Cut this triangle at the rule's strength. Keep the higher outline
        # wherever two shapes overlap. Noah's two "good" rules give 0.21
        # and 0.4, so the "good" triangle reaches 0.4.
        clipped = np.minimum(OUTPUT_SHAPES[word], strength)
        combined = np.maximum(combined, clipped)
    return combined
