"""Score all profiles with both engines and sort by the selected method."""

from engines.average import simple_score
from engines.fuzzy import fuzzy_score
from matching import profiles
from matching.ratings import adjust_for_importance, fit_ratings, missed_deal_breakers

# Smoking is separate from the five ratings. A smoker loses the same
# percentage of both scores. Deal-breakers are filtered out before scoring.
SMOKER_MULTIPLIER = {
    profiles.IGNORE: 1,
    profiles.NICE_TO_HAVE: 0.90,
    profiles.IMPORTANT: 0.65,
}


def match_profiles(preferences, importance, method, enabled_rules, age_penalty, distance_penalty):
    """Return ranked matches and a separate list of excluded names and reasons."""
    matches = []
    excluded = []
    for person in profiles.PROFILES:
        # 1. Compare the facts with Lea's preferences and check deal-breakers.
        fits, gaps = fit_ratings(person, preferences, age_penalty, distance_penalty)
        reasons = missed_deal_breakers(fits, gaps, person["smoker"], importance)
        if reasons:
            excluded.append((person["name"], reasons))
            continue

        # 2. Feed the SAME five ratings into each engine.
        fuzzy = None
        average = None
        if any(importance.values()):  # If every dial is off, leave everyone unranked.
            ratings = adjust_for_importance(fits, importance)
            average = simple_score(ratings)
            fuzzy = fuzzy_score(ratings, enabled_rules)

            if person["smoker"]:
                factor = SMOKER_MULTIPLIER[importance["smoking"]]
                average *= factor
                if fuzzy is not None:
                    fuzzy *= factor

        # The selected method sets the ranking. Both scores stay on the card.
        matches.append({
            "person": person, "fits": fits, "gaps": gaps,
            "fuzzy": fuzzy, "simple": average,
            "score": fuzzy if method == "fuzzy" else average,
            "rank": None,
        })

    # 3. Sort eligible people and keep excluded names separate.
    return rank_matches(matches), excluded


def rank_matches(matches):
    """Highest first. Ties share a rank (1, 1, 3). Missing scores go last."""
    scored = [match for match in matches if match["score"] is not None]
    unscored = [match for match in matches if match["score"] is None]
    scored.sort(key=lambda match: match["score"], reverse=True)

    for match in scored:
        # Rank is one plus the number of people with a higher score.
        # A tiny tolerance keeps rounding errors from breaking a tie.
        better = 0
        for other in scored:
            if other["score"] > match["score"] + 0.00000001:
                better += 1
        match["rank"] = 1 + better
    return scored + unscored
