"""The rows per level of a factor (§LXXIII.7) for the recorded projects: their live runs measured one level, so the mock
experiment adds a row per planned level next to each aggregate, its value scaled (distinct per level, never flat)."""

LEVEL_ROWS = '''


def _add_level_rows(levels: list[float], key: str) -> None:
    """A row per level of the factor next to each row of results.csv (the mock scales the measured value)."""
    with open("results.csv", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        return
    scaled = [
        {**r, "value": float(r["value"]) * (0.9 + 0.1 * i) + 0.01 * i, "setting": f"{key}={level}"}
        for r in rows for i, level in enumerate(levels)
    ]
    with open("results.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=[*rows[0].keys(), "setting"])
        writer.writeheader()
        writer.writerows([{**r, "setting": ""} for r in rows] + scaled)
'''
