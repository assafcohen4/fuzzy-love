"""The baseline gives each of the five fit ratings equal weight."""


def simple_score(ratings):
    """Five fits in, one score out. For Person 2, (10 + 4 + 8 + 7 + 8) / 5 = 7.4."""
    total = (ratings["children"] + ratings["drinking"] + ratings["age"]
             + ratings["distance"] + ratings["activity"])
    return total / 5
