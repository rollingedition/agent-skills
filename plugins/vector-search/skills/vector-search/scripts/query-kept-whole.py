"""The centred sign code of centre-first, scored in another way: the papers keep only their bits, and the query keeps its
numbers. Each number of the query is added where the paper's bit is 1 and subtracted where it is 0. The recall of the first
ten, and after rescoring 100, is over the same 100,000 papers and 2,000 titles, so it compares with centre-first's."""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import binary, codes, exact, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
centre = binary.centre_of(vectors)                   # the same mean as in centre-first
print("code_bytes:", binary.sign_bits(vectors[:1], centre).shape[1])       # the paper's side hasn't changed

truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


# corrections=0 is the sum alone, before either of the numbers that RaBitQ adds.
candidates = binary.rabitq_hand(titles, vectors, centre, corrections=0, depth=100)
print("recall_alone_titles:", f"{recall(candidates[:, :10]):.3f}")
rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]   # sorted by the exact dot product
print("recall_depth_100_titles:", f"{recall(rescored[:, :10]):.3f}")
