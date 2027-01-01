"""Draw which python-dateutil releases each holidays release allows, from the requires_dist of holidays in the index.
A filled square is an allowed pair and a cross is a closed one. Both paths from the old pins to the new stop only on
allowed pairs; the step-by-step path stops on one more. The point rests on the counts of allowed cells and of cells
each path stops on."""
import csv, json
from pathlib import Path

from matplotlib.lines import Line2D
from packaging.requirements import Requirement

from lib.figures import ACCENT, INK, MUTED, new_figure, save

HERE = Path(__file__).resolve().parent
HOLIDAYS, DATEUTIL = ["0.109", "0.110", "0.111"], ["2.9.0.post0", "3.0.0", "4.0.0"]
rows = csv.DictReader((HERE / "data" / "index" / "releases.csv").read_text(encoding="utf-8").splitlines())
requires = {r["version"]: [Requirement(t) for t in json.loads(r["requires_dist"])] for r in rows if r["package"] == "holidays"}
allowed = {(h, d): all(d in req.specifier for req in requires[h] if req.name == "python-dateutil")
           for h in HOLIDAYS for d in DATEUTIL}
step_by_step = [("0.109", "2.9.0.post0"), ("0.111", "2.9.0.post0"), ("0.111", "4.0.0")]
one_command = [("0.109", "2.9.0.post0"), ("0.111", "4.0.0")]

print("cells in the grid:", len(allowed))
print("allowed cells:", sum(allowed.values()))
for h in HOLIDAYS:
    print(f"holidays {h}, python-dateutil releases allowed:", sum(allowed[(h, d)] for d in DATEUTIL))
print("step-by-step path, cells it stops on:", len(step_by_step))
print("one-command path, cells it stops on:", len(one_command))

fig, ax = new_figure(height=3.5)
for (h, d), ok in allowed.items():
    ax.scatter(DATEUTIL.index(d), HOLIDAYS.index(h), marker="s" if ok else "x", s=300 if ok else 110,
               color=ACCENT if ok else MUTED, linewidths=2.2, zorder=3)


def draw_path(cells, rad, color, dash="-"):
    """An arrow between the first and last cell, bowed by rad so it passes between marks, not through one."""
    start, end = [(DATEUTIL.index(d), HOLIDAYS.index(h)) for h, d in (cells[0], cells[-1])]
    ax.annotate("", xy=end, xytext=start, zorder=2, arrowprops=dict(
        arrowstyle="-|>", color=color, lw=1.8, shrinkA=12, shrinkB=12, linestyle=dash,
        connectionstyle=f"arc3,rad={rad}"))


draw_path(step_by_step[:2], -0.3, INK)   # holidays first: up the left column
draw_path(step_by_step[1:], -0.2, INK)   # then python-dateutil: across the top row
draw_path(one_command, 0.15, ACCENT, dash="--")  # one command: the dashed diagonal, between the crosses

ax.set(xticks=range(3), xticklabels=DATEUTIL, yticks=range(3), yticklabels=HOLIDAYS, xlim=(-0.6, 2.4), ylim=(-0.5, 2.75),
       xlabel="python-dateutil release", ylabel="holidays release")
ax.legend(handles=[Line2D([], [], marker="s", ls="", color=ACCENT, label="allowed pair"),
                   Line2D([], [], marker="x", ls="", color=MUTED, label="closed pair"),
                   Line2D([], [], color=INK, lw=1.8, label="step by step: holidays, then python-dateutil"),
                   Line2D([], [], color=ACCENT, lw=1.8, ls="--", label="one command: python-dateutil==4.0.0")],
          loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=2, frameon=False, fontsize=8)
save(fig, "allowed-steps-grid")
