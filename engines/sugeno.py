"""Engine 2. Caren's nine Sugeno rules, using Lea's five fit scores."""


def memberships(fit):
    """A fit from 0 to 10 goes in. For 7 we get (0 low, 0.6 medium, 0.4 high)."""
    low = max(0, (5 - fit) / 5)
    medium = 1 - abs(fit - 5) / 5
    high = max(0, (fit - 5) / 5)
    return low, medium, high


def sugeno_score(ratings):
    """Five fits go in. Noah's (10, 7, 8, 10, 10) give 7.72 out of 10."""
    family = ratings["children"]
    drinking = ratings["drinking"]
    age = ratings["age"]
    distance = ratings["distance"]
    activity = ratings["activity"]

    # Input 1: the weakest of Lea's top three fits. For Noah this is 7.
    priority = min(family, drinking, age)

    # Input 2: the weighted average. The weights add up to 15. Noah gets 8.8.
    overall = (5 * family + 4 * drinking + 3 * age + 2 * distance + activity) / 15

    p_low, p_medium, p_high = memberships(priority)
    o_low, o_medium, o_high = memberships(overall)

    # Each pair is (rule strength, points). Multiply for AND.
    # Example: IF priority is low AND overall is high THEN give 35 points.
    rules = [
        (p_low    * o_low,      0),
        (p_low    * o_medium,  15),
        (p_low    * o_high,    35),

        (p_medium * o_low,     20),
        (p_medium * o_medium,  50),
        (p_medium * o_high,    70),

        (p_high   * o_low,     40),
        (p_high   * o_medium,  80),
        (p_high   * o_high,   100),
    ]

    # The nine strengths add up to 1, so this gives the weighted average.
    score = 0
    for strength, points in rules:
        score += strength * points

    # Use the same scale as the other engines. Noah's 77.2 becomes 7.72.
    return score / 10
