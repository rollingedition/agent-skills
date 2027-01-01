"""How often a harmless change passes the titles clause, by the number of title queries. Harmless means that it loses as
many titles as it gains in the long run, with as many changing hands as the gate counted for the clusters at nprobe 24.
The formula is checked against 20,000 simulated changes."""
import lib                                            # fixes threads and seeds before any numerical library loads

from statistics import NormalDist

import numpy as np

MARGIN = 0.01                           # the gate's margin for titles found
HANDS = (25 + 16) / 1000                # the share of titles lost or gained at nprobe 24
rng = np.random.default_rng(0)


def half_width(titles):
    """Half of a 95% interval on the average change: each title scores -1, 0 or +1, so its variance is HANDS."""
    return 1.96 * (HANDS / titles) ** 0.5


print(f"titles_changing_hands_of_1000: {1000 * HANDS:.0f}")
for titles in (1000, 2000, 3000, 4000, 5000):
    passes = NormalDist().cdf(MARGIN / (HANDS / titles) ** 0.5 - 1.96)
    lost, gained, _ = rng.multinomial(titles, [HANDS / 2, HANDS / 2, 1 - HANDS], size=20_000).T
    simulated = ((gained - lost) / titles - half_width(titles) > -MARGIN).mean()
    assert abs(simulated - passes) < 0.03, (titles, simulated, passes)
    print(f"{titles}_titles_half_width: {half_width(titles):.4f}")
    print(f"{titles}_titles_harmless_passes: {100 * passes:.0f}%")
