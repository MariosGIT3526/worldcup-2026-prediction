"""Score the 104-match forecast against the actual 2026 World Cup results.

Usage (from the repo root): python src/score_forecast.py path/to/results.csv

results.csv is the international football results dataset, downloaded after the
tournament ended. Predictions are read from the saved output of notebook 05.
"""
import csv
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

NOTEBOOK = "notebooks/05_full_bracket_forecast.ipynb"
RATINGS = "notebooks/team_ratings.csv"
NAMES = {"Cape Verde": "Cabo Verde", "Czech Republic": "Czechia",
         "Ivory Coast": "Côte d'Ivoire", "Turkey": "Türkiye", "United States": "USA"}
# round -> number of matches, in the order they were played
ROUNDS = {"Round of 32": 16, "Round of 16": 8, "Quarter-final": 4,
          "Semi-final": 2, "Third-place playoff": 1, "Final": 1}


def sign(x):
    return (x > 0) - (x < 0)


def printed_output(marker):
    """Printed output of the notebook cell whose code contains `marker`."""
    with open(NOTEBOOK, encoding="utf-8") as f:
        cells = json.load(f)["cells"]
    cell = next(c for c in cells if marker in "".join(c["source"]) and c["cell_type"] == "code")
    return "".join("".join(o.get("text", [])) for o in cell["outputs"])


def load_actual(path):
    with open(path, encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f)
                if r["tournament"] == "FIFA World Cup" and r["date"] >= "2026-06-01"]
    matches = [(NAMES.get(r["home_team"], r["home_team"]), NAMES.get(r["away_team"], r["away_team"]),
                int(r["home_score"]), int(r["away_score"])) for r in rows]
    assert len(matches) == 104, f"expected 104 matches, got {len(matches)}"
    return matches[:72], matches[72:]


def group_winner(teams, matches):
    """Points, then head-to-head points, then goal difference, then goals."""
    games = [m for m in matches if m[0] in teams]

    def points(team, pool):
        return sum(3 * (f > a) + (f == a) for h, w, x, y in pool
                   for t, f, a in ((h, x, y), (w, y, x)) if t == team)

    def key(team):
        tied = {t for t in teams if points(t, games) == points(team, games)}
        gf = sum(x if h == team else y for h, w, x, y in games if team in (h, w))
        ga = sum(y if h == team else x for h, w, x, y in games if team in (h, w))
        h2h = [m for m in games if {m[0], m[1]} <= tied]
        return points(team, games), points(team, h2h), gf - ga, gf

    return max(teams, key=key)


def main(path):
    groups, knockouts = load_actual(path)
    with open(RATINGS, encoding="utf-8") as f:
        elo = {r["team"]: float(r["elo"]) for r in csv.DictReader(f)}

    text = printed_output("def print_group_stage")
    pred = {frozenset((h, a)): {h: int(x), a: int(y)} for h, x, y, a in
            re.findall(r"^\s+(\S.*?) (\d+)-(\d+) (.+?)\s+\[.+?\]\s*$", text, re.M)}
    assert len(pred) == 72

    result = exact = baseline = 0
    for h, a, x, y in groups:
        p = pred[frozenset((h, a))]
        result += sign(p[h] - p[a]) == sign(x - y)
        exact += (p[h], p[a]) == (x, y)
        baseline += sign(elo[h] - elo[a]) == sign(x - y)
    print(f"Group match results: {result}/72 | higher Elo: {baseline}/72")
    print(f"Exact group scores:  {exact}/72")

    winners = elo_winners = 0
    for block in re.findall(r"GROUP [A-L]\n=+\n(.*?)(?=\n=+\n|\Z)", text, re.S):
        teams = {t for m in re.findall(r"^\s+(\S.*?) \d+-\d+ (.+?)\s+\[", block, re.M) for t in m}
        predicted = re.search(r"^\s+1\s+(.+?)\s{2,}", block, re.M).group(1)
        actual = group_winner(teams, groups)
        winners += predicted == actual
        elo_winners += max(teams, key=elo.get) == actual
    print(f"Group winners:       {winners}/12 | highest Elo: {elo_winners}/12")

    bracket, current = {r: set() for r in ROUNDS}, None
    for line in printed_output("# === Predicted bracket summary").splitlines():
        if line.strip() in ROUNDS:
            current = line.strip()
        m = re.match(r"\s+M\d+: (.+?) \d+-\d+ (.+?)\s+->", line)
        if m:
            bracket[current] |= set(m.groups())
    ranked, start = sorted(elo, key=elo.get, reverse=True), 0
    for name, n in ROUNDS.items():
        actual = {t for m in knockouts[start:start + n] for t in m[:2]}
        start += n
        if name != "Third-place playoff":
            print(f"{name + ' teams:':<21}{len(actual & bracket[name])}/{2 * n} | "
                  f"top {2 * n} by Elo: {len(actual & set(ranked[:2 * n]))}/{2 * n}")


if __name__ == "__main__":
    main(sys.argv[1])
