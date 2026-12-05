"""The baseline ranker gives each of the five fit ratings equal weight."""

from ranking import FEATURES


def simple_score(ratings):
    return sum(ratings[feature] for feature in FEATURES) / len(FEATURES)
