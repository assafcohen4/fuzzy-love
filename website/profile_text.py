"""Explain the calculated fits on each profile card."""

from matching import profiles as demo


def describe_fit(feature, fit, person, gaps):
    if feature == "age":
        if gaps["age"] == 0:
            return "inside your age range"
        return f"outside your age range, with {fit:.1f}/10 closeness"
    if feature == "distance":
        where = "within your distance" if gaps["distance"] == 0 else "beyond your preferred distance"
        return f"{person['distance']} km away; {where}"
    if fit == 10:
        return "same preference"
    if fit >= 7:
        return "close to your preference"
    if fit >= 5:
        return "partly aligned"
    return "quite different"


def explanation(row, importance):
    """Describe the profile comparisons shown under 'Why you see this person'."""
    person = row["person"]
    lines = []
    for feature, fit in row["raw"].items():
        label = demo.LABELS[feature]
        level = importance[feature]
        if level == demo.IGNORE:
            lines.append(f"{label}: ignored, as you requested.")
        else:
            detail = describe_fit(feature, fit, person, row["gaps"])
            lines.append(f"{label}: {detail} · {demo.LEVELS[level].lower()}.")
    smoking = "smoker" if person["smoker"] else "non-smoker"
    lines.append(f"Smoking: {smoking} · {demo.LEVELS[importance['smoking']].lower()}.")
    return lines
