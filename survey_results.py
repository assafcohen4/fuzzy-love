"""Calculate survey statistics locally, without network access."""
import csv
import io
import json


def analyse(rows):
    groups = {}
    for row in rows:
        # Canonical JSON groups identical examples even if key order differs.
        scenario = json.loads(row["scenario_json"])
        key = (row["model_version"], json.dumps(scenario, sort_keys=True))
        groups.setdefault(key, []).append(row)
    results = []
    for (version, scenario_json), group in groups.items():
        scenario = json.loads(scenario_json)
        counts = {method: sum(r["preferred_method"] == method for r in group)
                  for method in ("fuzzy", "simple", "equal", "neither")}
        means = {method: sum(int(r[f"fit_{method}_1_to_5"]) for r in group) / len(group)
                 for method in ("fuzzy", "simple")}
        orders = {method: [p["name"] for p in scenario[method] if not p["excluded"]]
                  for method in ("fuzzy", "simple")}
        initial = []
        for row in group:
            order = row.get("initial_order")
            if isinstance(order, str):
                order = json.loads(order) if order else None
            if isinstance(order, list) and len(order) == len(orders["fuzzy"]) and set(order) == set(orders["fuzzy"]):
                initial.append(order)
        matches = {method: sum(order == orders[method] for order in initial)
                   for method in ("fuzzy", "simple")}
        neither = sum(order not in orders.values() for order in initial)
        results.append({"version": version, "n": len(group), "counts": counts, "means": means,
                        "initial_n": len(initial), "matches": matches, "neither": neither})
    return results


def report_text(rows):
    lines = [f"Total saved responses: {len(rows)}"]
    if not rows:
        return "\n".join(lines + ["No responses yet."])
    for number, result in enumerate(analyse(rows), 1):
        n = result["n"]
        lines += ["", f"Example {number} ({result['version']}): {n} responses"]
        for method, title in (("fuzzy", "Fuzzy preferred"), ("simple", "Average preferred"),
                              ("equal", "Both equally"), ("neither", "Neither")):
            count = result["counts"][method]
            lines.append(f"{title}: {count} ({100 * count / n:.1f}%)")
        for method in ("fuzzy", "simple"):
            lines.append(f"Mean sensibility rating, {method}: {result['means'][method]:.2f}/5")
        difference = result["means"]["fuzzy"] - result["means"]["simple"]
        lines.append(f"Mean difference (fuzzy minus average): {difference:+.2f} points")
        initial_n = result["initial_n"]
        lines.append(f"Independent initial rankings collected: {initial_n}")
        if initial_n:
            for method in ("fuzzy", "simple"):
                count = result["matches"][method]
                lines.append(f"Complete order matches {method}: {count}/{initial_n} ({100 * count / initial_n:.1f}%)")
            lines.append(f"Initial order matches neither: {result['neither']}/{initial_n}")
    lines += ["", "These results describe perceived suitability and preference for the tested model.",
              "They do not establish general ranking accuracy or relationship success."]
    return "\n".join(lines)


def export_csv(rows):
    fields = ["response_id", "study_id", "time", "model_version", "system_a", "choice",
              "preferred_method", "fit_fuzzy_1_to_5", "fit_simple_1_to_5", "reason",
              "initial_order", "scenario_json"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fields, extrasaction="ignore")
    writer.writeheader()
    for original in rows:
        row = dict(original)
        row["initial_order"] = json.dumps(row.get("initial_order")) if isinstance(row.get("initial_order"), list) else row.get("initial_order", "")
        reason = row.get("reason", "")
        if reason.lstrip().startswith(("=", "+", "-", "@")):
            row["reason"] = "'" + reason
        writer.writerow(row)
    return "\ufeff" + output.getvalue()
