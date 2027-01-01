"""Draw the pair's releases uploaded between Oct 1 and Jan 1 by their upload time, with the two cutoffs as vertical lines,
read from releases.csv. A cutoff hides every release uploaded after it, so the newest holidays a lock can use changes
from 0.109 to 0.111 between the two lines, with no change to any package. The point rests on the two newest-holidays
lines printed below."""
from lib.figures import ACCENT, INK, MUTED, new_figure, save
from lib.uvrun import DATA
import csv
from datetime import datetime, timezone

import matplotlib.dates as mdates

WINDOW = (datetime(2026, 10, 1), datetime(2027, 1, 1))
CUTOFFS = {"Nov 20": datetime(2026, 11, 20), "Dec 31": datetime(2026, 12, 31)}
PACKAGES = ["holidays", "python-dateutil", "tzdata"]  # the pair and tzdata, which the Dec 31 lock brings in
with (DATA / "index" / "releases.csv").open(encoding="utf-8", newline="") as fh:
    releases = list(csv.DictReader(fh))

drawn = []  # (package, version, upload time), in the order the figure draws them
for row in releases:
    if row["package"] not in PACKAGES:
        continue
    # PyPI's upload time is UTC with a trailing Z; the cutoffs are naive dates, so both are naive UTC here.
    uploaded = datetime.fromisoformat(row["upload_time"].replace("Z", "+00:00")).astimezone(timezone.utc).replace(tzinfo=None)
    if WINDOW[0] <= uploaded < WINDOW[1]:
        drawn.append((row["package"], row["version"], uploaded))
drawn.sort(key=lambda item: (PACKAGES.index(item[0]), item[2]))

fig, ax = new_figure()
for position, (name, version, uploaded) in enumerate(drawn):
    ax.plot([uploaded], [position], "s", color=INK, markersize=5)
    # A label goes to the left of its square when a cutoff line would run through it.
    crosses = any(0 < (moment - uploaded).days < 20 or moment.date() == uploaded.date() for moment in CUTOFFS.values())
    ax.annotate(f"{name} {version}", (uploaded, position), xytext=(-6 if crosses else 6, 0),
                textcoords="offset points", ha="right" if crosses else "left", va="center", fontsize=9, color=INK)
for label, moment in CUTOFFS.items():
    ax.axvline(moment, color=ACCENT, linewidth=1.2)
    ax.annotate(f"cutoff {label}", (moment, len(drawn) - 0.4), (4, 0), textcoords="offset points", color=ACCENT,
                fontsize=9, va="bottom")  # set a few points right of the line, so the line doesn't cross it
ax.set(xlim=WINDOW, ylim=(-0.7, len(drawn) + 0.2))
ax.set_yticks([])
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
ax.tick_params(axis="x", colors=MUTED, labelsize=9)
ax.spines[["top", "right", "left"]].set_visible(False)

print("releases drawn:", len(drawn))
for label, moment in CUTOFFS.items():
    visible = [(name, version) for name, version, uploaded in drawn if name == "holidays" and uploaded < moment]
    print(f"newest holidays at {label} cutoff: {visible[-1][1]}")
print("holidays releases hidden by the Nov 20 cutoff:", sum(1 for name, version, uploaded in drawn
                                                       if name == "holidays" and uploaded >= CUTOFFS["Nov 20"]))
save(fig, "pair-uploads-and-cutoffs")
