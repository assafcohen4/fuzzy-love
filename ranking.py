"""Put scored profiles in order. Both the demo and survey use the same tie rule."""

# Both engines receive the same five inputs. Smoking is a separate preference.
FEATURES = ("children", "drinking", "age", "distance", "activity")


def ranked(rows, score_for):
    """Highest score first, unscored profiles last. Equal scores share a rank."""
    scored = []
    unscored = []
    for row in rows:
        row["rank"] = None
        if score_for(row) is None:
            unscored.append(row)
        else:
            scored.append(row)

    scored.sort(key=score_for, reverse=True)
    scores = [score_for(row) for row in scored]
    for row in scored:
        # Ignore tiny rounding differences between mathematically equal scores.
        row["rank"] = 1 + sum(score > score_for(row) + 1e-8 for score in scores)
    return scored + unscored
