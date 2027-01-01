"""How often did a release that changed an example come from each size of jump? Counts and 95% intervals."""
from pathlib import Path

from lib import record
from lib.figures import ACCENT, INK, MUTED, new_figure, save

HERE = Path(__file__).resolve().parent
rows = record.load_updates(HERE / "data" / "record" / "updates.csv")
table = record.release_table(rows)

shares = {}
for jump, counts in table.items():
    n, k = counts["releases"], counts["example_changed"]
    low, high = record.wilson(k, n)
    shares[jump] = (k, n, low, high)
    print(f"{jump} releases: {n}")
    print(f"{jump} changed an example: {k}")
    print(f"{jump} share: {k / n:.1%}")
    print(f"{jump} interval low: {low:.1%}")
    print(f"{jump} interval high: {high:.1%}")

total_k = sum(counts["example_changed"] for counts in table.values())
total_n = sum(counts["releases"] for counts in table.values())
print(f"all releases: {total_n}")
print(f"all changed an example: {total_k}")
print("patch releases that changed an example on a patch jump:", record.changed_on_filed_jump(rows, "patch"))

overlap = shares["patch"][2] <= shares["minor"][3] and shares["minor"][2] <= shares["patch"][3]
assert overlap  # the prose rests on it: this record can't tell patch from minor

fig, ax = new_figure()
jumps = list(shares)
for x, jump in enumerate(jumps):
    k, n, low, high = shares[jump]
    share = k / n
    ax.errorbar(x, share * 100, yerr=[[(share - low) * 100], [(high - share) * 100]], fmt="s", color=ACCENT,
                ecolor=ACCENT, capsize=5, markersize=8, clip_on=False)
    ax.annotate(f"{k} of {n}", (x, high * 100), textcoords="offset points", xytext=(0, 8), ha="center",
                color=INK, fontsize=11)
ax.set_xticks(range(len(jumps)), jumps, color=INK, fontsize=12)
ax.set_xlabel("smallest jump to the release", color=MUTED, fontsize=12)
ax.set_ylabel("changed an example (%)", color=MUTED, fontsize=12)
ax.set_ylim(0, 35)
ax.set_xlim(-0.5, len(jumps) - 0.5)
ax.grid(axis="y", color=MUTED, alpha=0.25)
save(fig, "share-by-jump")
