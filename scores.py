"""Fetch one test result per student and plot the class scores."""
import json
import sys
from statistics import fmean
from urllib.request import urlopen

from matplotlib.figure import Figure


def fetch_scores(url):
    with urlopen(url, timeout=10) as response:
        rows = json.load(response)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a non-empty list of scores")
    scores = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Expected a score object")
        name, score = row.get("student"), row.get("score")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Missing student name")
        if name.strip() in scores:
            raise ValueError("Duplicate student in this test")
        if type(score) not in (int, float) or not 0 <= score <= 100:
            raise ValueError("Scores must be numbers from 0 to 100")
        scores[name.strip()] = score
    return scores


def plot_scores(scores, path="scores.png"):
    mean = fmean(scores.values())
    fig = Figure(figsize=(8.2, 2.65), layout="constrained")
    ax = fig.subplots()
    bars = ax.bar(list(scores), list(scores.values()), width=0.62,
                  color="#086C70")
    ax.bar_label(bars, label_type="center", color="white", weight="bold")
    ax.axhline(mean, color="#B9451F", linestyle="--", linewidth=1.8)
    ax.text(1.01, mean, f"Mean {mean:.1f}", color="#9E3212",
            transform=ax.get_yaxis_transform(), va="center", weight="bold")
    ax.set(ylim=(0, 100), ylabel="Score out of 100")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DAE2E4")
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, colors="#172E40")
    fig.savefig(path, dpi=200)
    return mean


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scores.py SCORES_URL")
    scores = fetch_scores(sys.argv[1])
    print(f"Mean of {len(scores)} scores: {plot_scores(scores):.2f}/100")
