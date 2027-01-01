"""The full vectors on disk, read only for the candidates: one-byte codes pick the twenty best papers for each title, and only
those twenty full vectors are asked for from a memory-mapped file. The system is told that the reads jump about, so that it
has no reason to read ahead. The ten match those rescored from memory, and the file is removed when the example ends."""
import lib                                           # fixes threads and seeds before any numerical library loads

import mmap
import tempfile
from pathlib import Path

import numpy as np

from lib import codes, store

DEPTH = 20           # candidates rescored per query; chapter 10 tunes its own depths, 10 for one-byte codes and 100 for one-bit
FLOAT_BYTES = 4      # float32

vectors, titles = store.load_vectors(), store.load_queries()["titles"]
lowest, span = codes.sq8_range(vectors)
one_byte = codes.sq8_encode(vectors, lowest, span)
candidates = codes.sq8_candidates(titles, one_byte, lowest, span, DEPTH)     # from the codes only, no full vector read

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "full-vectors.f32"
    written = np.memmap(path, dtype=np.float32, mode="w+", shape=vectors.shape)
    written[:] = vectors                             # the full vectors, one row each, in row order
    written.flush()
    del written
    raw_file = path.stat().st_size == vectors.size * FLOAT_BYTES     # no header: exactly the numbers, row after row
    assert raw_file, "the file must hold the vectors and nothing else"
    with path.open("rb") as file:
        mapped = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
    if hasattr(mmap, "MADV_RANDOM"):                 # Linux and macOS have this advice; Windows doesn't
        mapped.madvise(mmap.MADV_RANDOM)             # without it, one cold vector can bring in many pages around it
    on_disk = np.frombuffer(mapped, dtype=np.float32).reshape(vectors.shape)
    rows_from_disk, _ = codes.rerank(titles, on_disk, candidates)   # touches only the candidates' rows
    del on_disk                                      # the array holds the mapping open
    mapped.close()

rows_from_memory, _ = codes.rerank(titles, vectors, candidates)
same = np.array_equal(rows_from_disk[:, :10], rows_from_memory[:, :10])
print("rows_asked_for_per_query:", DEPTH)
print("bytes_asked_for_per_query:", f"{DEPTH * vectors.shape[1] * FLOAT_BYTES:,}")
print("page_bytes:", codes.PAGE_BYTES)
print("file_has_no_header:", "yes" if raw_file else "no")
print("pages_touched_per_vector_average:", f"{codes.pages_touched(vectors.shape[1] * FLOAT_BYTES, len(vectors)):.3f}")
print("same_top_ten_as_memory:", "yes" if same else "no")
assert same, "rescoring from disk must give the same ten as rescoring from memory"
