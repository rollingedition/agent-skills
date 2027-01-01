"""Codes read with a mean that they weren't made with. The second mean is taken from the largest field alone, as a job that
reads only part of the collection would. Three cases: the codes with their own mean; the same codes after faiss trains again,
which replaces the mean alone; and every paper encoded again with the second mean. The distance says how far the mean moved; the fingerprint says
only whether it is the same one."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import binary, codes, exact, store

queries = store.load_queries()
vectors, titles, own_rows = store.load_vectors(), queries["titles"], queries["title_rows"]
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]
fields = store.load_papers().group
largest = (fields == fields.value_counts().idxmax()).to_numpy()
mean, other = binary.centre_of(vectors), binary.centre_of(vectors[largest])      # what faiss trains, as an array
print("papers_in_largest_field:", int(largest.sum()))
print("distance_between_means:", f"{np.linalg.norm(mean - other):.0f}")
changed = np.bitwise_count(binary.sign_bits(vectors, mean) ^ binary.sign_bits(vectors, other)).sum() / vectors.size
print("bits_that_would_change_percent:", f"{100 * changed:.1f}")
print("same_fingerprint:", "yes" if codes.fingerprint(mean) == codes.fingerprint(other) else "no")


def report(label, index):
    """Recall at ten and titles found for the codes alone, then the recall after rescoring the best 100."""
    candidates = index.search(titles, 100)[1]
    rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]
    for name, rows in (("alone", candidates[:, :10]), ("rescored_100", rescored[:, :10])):
        recall = exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()
        print(f"{label}_recall_{name}_titles: {recall:.3f}")
    print(f"{label}_rescored_100_titles_found: {int(exact.titles_found(rescored[:, :10], own_rows).sum()):,}")


index = binary.faiss_rabitq(vectors)
report("own_mean", index)
index.train(vectors[largest])                        # replaces the mean, keeps the 100,000 codes, and raises no error
assert index.ntotal == len(vectors)
report("only_mean_replaced", index)
index.reset()                                        # drops the codes and keeps the centre
index.add(vectors)                                   # every paper again, from the second mean
report("mean_and_codes_replaced", index)
