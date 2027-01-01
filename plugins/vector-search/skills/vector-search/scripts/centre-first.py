"""The sign code of sign-bits-by-hand, after centring: the mean of the collection is subtracted from every paper and every
title first, so each bit says whether a number is above or below the average. The recall of the first ten, and after
rescoring 100, is printed beside the uncentred code's lines in sign-bits-by-hand, over the same 100,000 papers and 2,000 titles."""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import binary, codes, exact, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
centre = binary.centre_of(vectors)                   # the mean of all 100,000 papers, float32 (384,)
paper_bits = binary.sign_bits(vectors, centre)       # each number's bit: above the centre or not
title_bits = binary.sign_bits(titles, centre)
print("code_bytes:", paper_bits.shape[1])

truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


print("recall_alone_titles:", f"{recall(binary.hamming_rank(title_bits, paper_bits, 10)):.3f}")
candidates = binary.hamming_rank(title_bits, paper_bits, 100)      # the 100 nearest by bits, nearest first
rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]   # sorted by the exact dot product
print("recall_depth_100_titles:", f"{recall(rescored[:, :10]):.3f}")
