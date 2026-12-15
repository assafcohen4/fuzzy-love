"""Follow one person through the demo, then put everyone in order."""

from engines.average import simple_score
from engines.fuzzy import fuzzy_score
from matching.profiles import PEOPLE
from matching.ratings import fit_ratings


def rank_people(engine):
    """Take the engine choice and return a list of people, scores and ranks."""
    matches = []
    for person in PEOPLE:
        if person["smoker"]:
            continue  # Smoking is my only deal-breaker. Skip this person.

        # Both engines start with the same five ratings.
        ratings = fit_ratings(person)

        # Only the way we combine the five numbers changes.
        if engine == "Simple average":
            score = simple_score(ratings)
        else:
            score = fuzzy_score(ratings)

        matches.append({"person": person, "score": score})

    # Read the lambda as "sort each match by its score". Highest goes first.
    matches.sort(key=lambda match: match["score"], reverse=True)

    # index() finds the first position with this score. Add one because
    # Python starts at zero. That gives tied scores the same rank.
    scores = [match["score"] for match in matches]
    for match in matches:
        match["rank"] = scores.index(match["score"]) + 1
    return matches
