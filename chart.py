"""Draws chart.png from results/results.json."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
INK, QUIET, PAPER = "#141214", "#0c6340", "#27c281"
STAGES = {"d_traveller": "Nobody has filed the claim yet", "d_payment": "Approved, waiting to be paid",
          "d_approval": "Waiting for someone to approve it", "d_rework": "Sent back, being fixed"}
plt.rcParams.update({"font.family": ["Segoe UI", "Arial", "DejaVu Sans"], "text.color": INK})

data = json.loads((HERE / "results/results.json").read_text())
waits = sorted(data["waits"], key=lambda w: -w["mean_days"])

fig = plt.figure(figsize=(12, 7), facecolor=PAPER)
fig.text(.05, .865, "Most of the wait is before anyone files the claim", size=32, weight="bold")
fig.text(.05, .795, f"Average days a claim spends at each stage, {data['totals']['claims_timed']:,} travel claims", size=19)

ax = fig.add_axes([.05, .06, .9, .68])
ax.set_axis_off()
ax.set_xlim(0, waits[0]["mean_days"] * 1.16)
ax.set_ylim(-3.45, .75)
for row, w in enumerate(waits):
    ax.text(0, -row + .24, STAGES[w["stage"]], size=20)
    ax.barh(-row, w["mean_days"], height=.21, color=INK if row == 0 else QUIET)     # one bar is the story, the rest are context
    ax.text(w["mean_days"] + .25, -row, f"{w['mean_days']:.0f} days", size=20, weight="bold", va="center_baseline")

fig.savefig(HERE / "chart.png", dpi=200)
