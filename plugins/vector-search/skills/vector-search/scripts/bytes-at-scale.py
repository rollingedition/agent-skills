"""Memory and disk for each design at one, 10 and 100 million papers, by arithmetic: no index is built here. Each constant
is a value that the decision table measured at 100,000 papers. Memory and disk are printed apart, because a server runs
out of one at a time."""
import math

FULL = 384 * 4                          # one full vector: 384 numbers of 4 bytes
LINKS = 14_433_032 / 100_000            # the graph's links for one paper, from the decision table's index bytes
SQ8, RABITQ = 384, 56                   # one code: a byte a number, or 48 bytes of signs and 8 of stored numbers
ROW = 8                                 # the row number that a cluster's list keeps for each paper

for papers in (10**6, 10**7, 10**8):
    lists = round(math.sqrt(papers))    # chapter 3's starting point: 316 lists at 100,000 papers
    designs = {                         # (bytes in memory, bytes on disk)
        "exact": (papers * FULL, 0),
        "clusters": (papers * (FULL + ROW) + lists * FULL, 0),
        "graph": (papers * (FULL + LINKS), 0),
        "one_byte": (papers * SQ8 + 2 * FULL, papers * FULL),      # the range is a low and a span for each number
        "one_bit": (papers * RABITQ + FULL, papers * FULL),        # the centre is one vector
        "one_byte_in_lists": (papers * (SQ8 + ROW) + (lists + 2) * FULL, papers * FULL),
    }
    for name, (memory, disk) in designs.items():
        print(f"{papers}_papers_{name}_memory_gb: {memory / 1e9:.2f}")
        print(f"{papers}_papers_{name}_disk_gb: {disk / 1e9:.2f}")
