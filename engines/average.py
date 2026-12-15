"""The simple engine treats all five fit ratings equally."""


def simple_score(ratings):
    """Noah's five fits give (10 + 8.95 + 8 + 10 + 10) / 5 = 9.39."""
    return sum(ratings.values()) / 5
