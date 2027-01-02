---
title: "Vector Search"
chapter: "Search one bit per dimension, then rescore"
chapter_id: one-bit-codes
book: vector-search
edition: 2027.01.4
verified: 2027-01-01
edition_code: 8EY5-35ZH
canonical: https://rollingedition.com/vector-search/one-bit-codes
license: CC BY-NC 4.0
more_permissions: https://rollingedition.com/policies/reuse
attribution: "“Search one bit per dimension, then rescore,” chapter 7 of Vector Search, Edition 2027.01.4, examples passed Jan 1, 2027. By Rolling Edition, https://rollingedition.com/vector-search/one-bit-codes. Text CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/), with added permissions (https://rollingedition.com/policies/reuse). Code MIT, copyright Rolling Edition and contributors. Written with AI. Verified by people."
---
# Search one bit per dimension, then rescore

By the end of this chapter you can shorten a paper to about 50 bytes with nothing learned but an average, correct the scores that such a code gives, and choose how many candidates to rescore.

The finder's recall check has failed, and this time a deeper list doesn't repair it. For the person who looks after the index, that means a day's work. They draw a fresh sample of papers, learn 48 codebooks from it, encode the whole collection again, and switch codes and codebooks at the same moment, because [a mismatch ruins every answer](#codes-belong-to-codebooks). How large a sample? How many rounds? Nobody is sure, and the result has to be measured before anyone can trust it.

What they'd like is a code with nothing to train. Suppose that all you may take from the collection is its average, one vector that a single pass over the papers gives you. Can you still get a paper down to about 50 bytes, and does such a code rank better or worse than the product codes it replaces?

This chapter builds one, a step at a time, from the crudest code there is: one bit for each number. You'll work every step by hand on the same three small papers before you measure it on [the collection](#the-collection), choose how deep to rescore, and see what the code needs in service. On the way you'll meet a ranking that misses about four of the ten nearest papers and still loses almost no title.

## Keep only the sign {#keep-the-sign}

The least that you can keep of a number is one bit: is it above zero or not? A paper's 384 numbers become 384 bits, which is 48 bytes.

**Binary quantization** is a way to shorten a vector to one bit for each number, set when the number is above a reference value, usually zero. The result is called a sign code, or a binary code. Two sign codes of equal length can be compared by counting the bits in which they differ.

That count has a name. **Hamming distance** is the number of positions at which two sequences of equal length, such as two strings of bits, differ. A search with sign codes ranks the papers by it, smallest first.

Here are a query and three papers of four numbers each, all invented. Every one has length 1, much as the collection's vectors all have nearly the same length. The dot product in the last column is the score that [exact search](#ask-in-words) would use.

| Vector | Numbers | Bits | Hamming distance from the query | Dot product with the query |
| --- | --- | --- | --- | --- |
| query | (0.3, 0.9, 0.3, −0.1) | 1110 | | |
| A | (0.5, −0.1, 0.7, 0.5) | 1011 | 2 | 0.22 |
| B | (0.9, −0.1, −0.3, 0.3) | 1001 | 3 | 0.06 |
| C | (0.4, −0.4, 0.8, −0.2) | 1010 | 1 | 0.02 |

The right order is A, B, C. The bits put C first, and C is the worst of the three. It disagrees with the query in one place only, but that place is the second number, where the query has 0.9 and C has −0.4. To a count of bits, a disagreement over the query's largest number weighs no more than one over its smallest.

Example `sign-bits-by-hand` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""A sign code worked by hand: a paper keeps one bit for each number, whether the number is above zero, so 384 numbers take 48
bytes. One title's paper is found by counting the bits that differ; the recall of the first ten, and after rescoring 100,
are the lines the prose rests on, and faiss's binary index agrees with the count."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import binary, codes, exact, store

queries = store.load_queries()
vectors, titles, own_rows = store.load_vectors(), queries["titles"], queries["title_rows"]
paper_bits = binary.sign_bits(vectors)               # uint8 (100000, 48): one bit a number, packed
title_bits = binary.sign_bits(titles)
print("code_bytes:", paper_bits.shape[1])

# One title by hand: the bits of its code that differ from each paper's code, counted, then the ten with fewest, ties to the lower row.
differ = np.unpackbits(paper_bits ^ title_bits[0], axis=1).sum(axis=1)
by_hand = np.lexsort((np.arange(len(vectors)), differ))[:10]
print("nearest_paper_bits_differing:", differ[by_hand[0]])

# faiss's binary index counts the same bits. Each distance is the count, so the two lists agree in distance, whatever
# order a tie is given in.
index = faiss.IndexBinaryFlat(384)                   # 384 bits; the distance is the Hamming count, so it takes no metric
index.add(paper_bits)
faiss_distances = index.search(title_bits, 10)[0]
ranked = binary.hamming_rank(title_bits, paper_bits, 10)
ranked_distances = np.sort(np.stack([np.unpackbits(paper_bits[ranked[q]] ^ title_bits[q], axis=1).sum(1)
                                     for q in range(len(titles))]), axis=1)
assert (np.sort(faiss_distances, axis=1) == ranked_distances).all()
print("same_distances_as_faiss_binary_index: yes")

truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


print("recall_alone_titles:", f"{recall(ranked):.3f}")
candidates = binary.hamming_rank(title_bits, paper_bits, 100)
rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]   # the 100 nearest, sorted by exact score
print("recall_depth_100_titles:", f"{recall(rescored[:, :10]):.3f}")
```

Output:

```text
code_bytes: 48
nearest_paper_bits_differing: 49
same_distances_as_faiss_binary_index: yes
recall_alone_titles: 0.406
recall_depth_100_titles: 0.800
```

On the collection, the sign code's recall at ten for titles is 0.406. [Rescoring](#rescore-the-short-list) its best 100 papers with the full vectors lifts that to 0.800. Both fall well short of the product codes of the same size, which give 0.477 and 0.901. So far, giving up the training costs recall.

## Centre the vectors first {#centring-the-vectors}

Look at the papers' bits again. The first is 1 for all three, and the second is 0 for all three. A bit that every paper shares adds the same amount to every distance, so it can't put one paper ahead of another. Half of this small code is wasted.

The reference is at fault. All three papers lie above zero in their first number, so zero doesn't divide them. Their average does.

**Centring** a set of vectors means subtracting the set's average from each one. Each number then says how far its vector lies above or below the average, so a code that keeps only the sign can tell apart vectors that all lean one way. A query is centred with the same average, which is fixed before any query arrives.

The mean of A, B and C is (0.6, −0.2, 0.4, 0.2). Subtract it from all four vectors and take the signs again:

| Vector | Centred numbers | Bits | Hamming distance from the query |
| --- | --- | --- | --- |
| query | (−0.3, 1.1, −0.1, −0.3) | 0100 | |
| A | (−0.1, 0.1, 0.3, 0.3) | 0111 | 2 |
| B | (0.3, 0.1, −0.7, 0.1) | 1101 | 2 |
| C | (−0.2, −0.2, 0.4, −0.4) | 0010 | 2 |

Each of the four bits divides the papers, and C no longer ranks first on a false lead. But the three are tied, so the code still can't say which to show first.

Example `centre-first` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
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
```

Output:

```text
code_bytes: 48
recall_alone_titles: 0.446
recall_depth_100_titles: 0.849
```

The collection gains in the same modest way. Recall goes from 0.406 to 0.446 for the codes alone, and from 0.800 to 0.849 after rescoring 100. Better bits aren't enough.

## Keep the query whole {#keep-the-query-whole}

The papers are cut to bits because there are 100,000 of them to store. There is one query, and it isn't stored at all. Cutting it to bits saved nothing worth having, and it threw away which of its numbers are large.

So leave the query's centred numbers as they are, and let each paper's bits say only whether to add or subtract them: add where the bit is 1, subtract where it is 0.

| Paper | Bits | Sum over the query's centred numbers | Result |
| --- | --- | --- | --- |
| A | 0111 | 0.3 + 1.1 − 0.1 − 0.3 | 1.0 |
| B | 1101 | −0.3 + 1.1 + 0.1 − 0.3 | 0.6 |
| C | 0010 | 0.3 − 1.1 − 0.1 + 0.3 | −0.6 |

The tie is gone, and the order is right. The query's second number, 1.1, is far larger than its others. A and B agree with its sign and C doesn't, and that settles C's place. The papers' codes haven't changed by a single bit.

Example `query-kept-whole` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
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
```

Output:

```text
code_bytes: 48
recall_alone_titles: 0.555
recall_depth_100_titles: 0.943
```

On the collection this is a larger step than centring was. Recall rises from 0.446 to 0.555 for the codes alone, and from 0.849 to 0.943 after rescoring. With no byte added, the code has passed the product code of the same size, and all it has taken from the collection is a mean.

## Add RaBitQ's two corrections {#rabitq-by-hand}

The sum treats every centred number of a paper as plus or minus one, so it can't tell a paper close to the mean from one far away. It also leaves out part of the score. RaBitQ repairs both, with two numbers stored for each paper.

**RaBitQ** is a method that shortens vectors to one or a few bits for each number, after subtracting a centre, such as their mean, and rotating all in the same random way. Stored corrections let it estimate distances and dot products with an error bound that holds with high probability.

This section builds the one-bit form with the mean as its centre, and without the rotation. faiss leaves that step to you: its [header](https://github.com/facebookresearch/faiss/blob/v1.16.1/faiss/impl/RaBitQuantizer.h) says that the rotation "is performed externally". The error bound in [the method's paper](https://arxiv.org/html/2405.12497) depends on it, so the codes here come without that promise. On your own vectors, measure with a rotation and without.

The **first correction** is a multiplier. Divide the sum of a paper's squared centred numbers by the sum of their absolute values. For A that is 0.20 / 0.80 = 0.25, and for B it is 0.60 / 1.20 = 0.50. Multiplying by it puts the sum on the scale of a real dot product between centred vectors.

The **second correction** is an addition. Centring took something away from the score: the paper's own dot product with the mean. It doesn't depend on the query, so it can be worked out once, stored, and added back. One more part depends on the query alone. It is the same for every paper and can't change the order, so it is left out.

| Paper | Sum from the bits × multiplier | After the first correction | Product with the mean | After both |
| --- | --- | --- | --- | --- |
| A | 1.0 × 0.250 | 0.25 | 0.70 | 0.95 |
| B | 0.6 × 0.500 | 0.30 | 0.50 | 0.80 |
| C | −0.6 × 0.333 | −0.20 | 0.60 | 0.40 |

After both corrections the order is right: A, B, C. After the first alone, B has overtaken A. A step that makes each estimate more faithful has made the ranking worse. Why?

Compare the multipliers with the products. B has the largest multiplier and the smallest product with the mean, and A has the reverse. That is no accident of these three. When all the vectors have the same length, a paper far from the mean has a large multiplier, because its centred numbers are large, and a small product with the mean, because it points elsewhere. So the first correction raises exactly the papers that the second would pull down. Apply it alone, and they stay up.

Example `rabitq-two-corrections` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""RaBitQ by hand over the 100,000 papers and 2,000 titles: the first correction alone, then both. The correlation shows why
the first alone ranks worse than no correction: it is large for the papers whose product with the centre is small. faiss's
index gives the hand version's answers when it keeps the query whole, and its recall with the query cut to one bit a number
shows what the query's own precision is worth."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import binary, exact, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
centre = binary.centre_of(vectors)                   # RaBitQ's centre: the mean of the papers it encodes
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


_, scale, own = binary.rabitq_parts(vectors, centre)        # the two numbers stored with each paper's bits
print("scale_and_own_product_correlation:", f"{np.corrcoef(scale, own)[0, 1]:.3f}")

first = binary.rabitq_hand(titles, vectors, centre, corrections=1)
both = binary.rabitq_hand(titles, vectors, centre, corrections=2)
print("recall_first_correction_titles:", f"{recall(first):.3f}")
print("recall_both_titles:", f"{recall(both):.3f}")

index = binary.faiss_rabitq(vectors, nb_bits=1, qb=0)       # qb = 0: the query is not rounded
whole = index.search(titles, 10)[1]
# faiss adds in float32 and the hand version in float64, so a near-tie at the tenth place may fall the other way.
same = np.mean([set(a) == set(b) for a, b in zip(both, whole)])
assert same >= 0.99, "the hand version and faiss disagree on more than one title in a hundred"
print("recall_faiss_query_whole_titles:", f"{recall(whole):.3f}")
index.qb = 1                                                # a setting of the search: the papers' codes stay as they are
print("recall_faiss_query_cut_to_one_bit_titles:", f"{recall(index.search(titles, 10)[1]):.3f}")
```

Output:

```text
scale_and_own_product_correlation: -0.980
recall_first_correction_titles: 0.433
recall_both_titles: 0.609
recall_faiss_query_whole_titles: 0.609
recall_faiss_query_cut_to_one_bit_titles: 0.417
```

The collection's vectors are tied together in the same way. Over the 100,000 papers, the correlation between the two stored numbers is -0.980, where −1 would mean that one falls in exact step as the other rises. The recall follows:

| What the code uses | Recall at ten, titles |
| --- | --- |
| Signs of the paper and the query | 0.406 |
| The same, centred on the mean | 0.446 |
| The query kept whole | 0.555 |
| With the first correction alone | 0.433 |
| With both corrections | 0.609 |

The corrections are one repair in two parts, and half of it is worse than none. If you write this code yourself, test it against exact search after both are in.

faiss's index agrees with the hand version: with the query kept whole, its recall is 0.609, and the example checks that at least 99% of titles get the same ten papers. By default, though, faiss rounds the query to four bits a number, a setting called `qb`. That costs little here, as the next section's 0.603 shows. Cut the query to one bit, and recall falls to 0.417. The query's numbers were worth keeping.

## See what each byte buys {#what-each-byte-buys}

The two stored numbers take 8 bytes, so a one-bit RaBitQ code is 56 bytes a paper. That is more than the 48 of chapter 6's product code, and a larger code ought to win. To be fair to product codes, give them more: 64 parts, and so 64 bytes. RaBitQ can also keep more than one bit for each number, so the table includes its 2-bit and 4-bit forms. (Above one bit, faiss stores 20 bytes of corrections for each paper, not 8.)

Example `recall-for-bytes` (Python 3.13.16 · faiss-cpu 1.16.1 · matplotlib 3.11.2 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""What each byte buys: the recall at ten of the title queries for each code, by the bytes a paper takes, alone and after the
best 100 candidates are rescored with the full vectors. Product codes at 48 and 64 parts, trained on 10,000 papers for 10
rounds, against RaBitQ at 1, 2 and 4 bits. The figure draws the same points."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import binary, codes, exact, figures, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]
rng = np.random.default_rng(0)
sample = vectors[rng.choice(len(vectors), 10_000, replace=False)]    # the codebooks' training papers, drawn with seed 0


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


def alone_and_rescored(candidates):
    """Recall of the first ten candidates, and of the first ten after the best 100 are sorted by their exact score."""
    rescored = codes.rescore_depths(titles, vectors, candidates[:, :100], [100])[100][0]
    return recall(candidates[:, :10]), recall(rescored[:, :10])


def show(label, size, alone, rescored):
    """The bytes a paper takes beside the recall of the code, alone and after rescoring."""
    print(f"{label}_bytes: {size}")
    print(f"{label}_recall_alone_titles: {alone:.3f}")
    print(f"{label}_recall_rescored_100_titles: {rescored:.3f}")


points = {"product codes": [], "RaBitQ codes": []}
for parts in (48, 64):
    books = codes.pq_train(sample, parts, rounds=10)  # 64 parts of 6 numbers each; 48 parts of 8
    product = codes.pq_encode(vectors, books)         # one byte a part: the codes take `parts` bytes a paper
    alone, rescored = alone_and_rescored(codes.pq_candidates(titles, books, product, 100))
    show(f"product_{parts}", product.shape[1], alone, rescored)
    points["product codes"].append((product.shape[1], alone, rescored))
for bits in (1, 2, 4):
    index = binary.faiss_rabitq(vectors, nb_bits=bits, qb=4)     # faiss's default query quantization
    alone, rescored = alone_and_rescored(index.search(titles, 100)[1])
    show(f"rabitq_{bits}bit", index.sa_code_size(), alone, rescored)
    points["RaBitQ codes"].append((index.sa_code_size(), alone, rescored))

figures.save(binary.bytes_figure(points), "recall-against-bytes")
```

Output:

```text
product_48_bytes: 48
product_48_recall_alone_titles: 0.477
product_48_recall_rescored_100_titles: 0.901
product_64_bytes: 64
product_64_recall_alone_titles: 0.563
product_64_recall_rescored_100_titles: 0.961
rabitq_1bit_bytes: 56
rabitq_1bit_recall_alone_titles: 0.603
rabitq_1bit_recall_rescored_100_titles: 0.974
rabitq_2bit_bytes: 116
rabitq_2bit_recall_alone_titles: 0.786
rabitq_2bit_recall_rescored_100_titles: 1.000
rabitq_4bit_bytes: 212
rabitq_4bit_recall_alone_titles: 0.928
rabitq_4bit_recall_rescored_100_titles: 1.000
figure: figures/recall-against-bytes.svg
```

| Code | Bytes a paper | Recall at ten, titles | After rescoring 100 |
| --- | --- | --- | --- |
| Product code, 48 parts | 48 | 0.477 | 0.901 |
| Product code, 64 parts | 64 | 0.563 | 0.961 |
| RaBitQ, 1 bit | 56 | 0.603 | 0.974 |
| RaBitQ, 2 bits | 116 | 0.786 | 1.000 |
| RaBitQ, 4 bits | 212 | 0.928 | 1.000 |

The code with no training beats the trained one that is larger than it, alone and after rescoring. That answers the opening's question for plain product codes like chapter 6's.

*Figure 7.1. Recall at ten against the bytes a paper takes, for product codes and RaBitQ codes, alone and after rescoring 100.*

![Recall at ten on title queries for the one-bit RaBitQ code at 56 bytes is above the 64-byte product code, alone and after rescoring 100; the two- and four-bit codes reach higher at more bytes.](https://rollingedition.ai/books/vector-search/2027.01.4/figures/recall-against-bytes.svg)

Figure 7.1 also shows where to stop. Without rescoring, every extra byte raises RaBitQ's recall. With it, the one-bit code already reaches 0.974, and the second bit adds the little that is left for about twice the memory. Among these codes, if you will rescore, start with one bit. Where memory allows a byte a number, the [one-byte codes](#one-byte-per-number) come first.

Would a better-trained product code win? It depends on what the training learns. The next example trains the 64-byte code in two other ways: with three times the papers, and with a rotation learned first. The rotation turns all the vectors together, so that the directions in which papers vary most are shared out among the parts. It comes from [*Optimized Product Quantization*](https://www.microsoft.com/en-us/research/publication/optimized-product-quantization-for-approximate-nearest-neighbor-search/), whose parametric solution computes it in one step from the covariance of a sample. faiss has an OPQ of its own, which alternates the rotation with the codebooks.

Example `train-it-better` (Python 3.13.16 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""Two ways to train the 64-byte product code of recall-for-bytes better. The first learns its codebooks from 30,000
papers, three times as many. The second keeps the 10,000 papers and first learns a rotation, which shares the variation
out among the parts. The recall of each is printed alone and after rescoring 100, over the same 2,000 titles."""
import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import codes, exact, store

queries = store.load_queries()
vectors, titles = store.load_vectors(), queries["titles"]
truth_tenth = exact.exact_top(titles, vectors)[1][:, 9]
PARTS = 64


def draw(count):
    """Training papers drawn at random with seed 0: at 10,000, the same ones as in recall-for-bytes."""
    return vectors[np.random.default_rng(0).choice(len(vectors), count, replace=False)]


def recall(rows):
    """Recall at ten of the titles, for rows that hold each title's returned papers."""
    return exact.score_recall(exact.returned_scores(titles, vectors, rows), truth_tenth, 10).mean()


def show(label, sample, stored, asked):
    """Train on the sample, encode the stored vectors, and print the recall for the asked ones."""
    books = codes.pq_train(sample, PARTS, rounds=10)
    candidates = codes.pq_candidates(asked, books, codes.pq_encode(stored, books), 100)
    rescored = codes.rescore_depths(titles, vectors, candidates, [100])[100][0]      # always with the full vectors
    print(f"{label}_recall_alone_titles: {recall(candidates[:, :10]):.3f}")
    print(f"{label}_recall_rescored_100_titles: {recall(rescored[:, :10]):.3f}")


show("three_times_the_papers", draw(30_000), vectors, titles)
rotation = codes.learn_rotation(draw(10_000), PARTS)
# The papers and the titles turn together, so every dot product between them stays what it was.
show("learned_rotation", codes.rotate(draw(10_000), rotation), codes.rotate(vectors, rotation), codes.rotate(titles, rotation))
```

Output:

```text
three_times_the_papers_recall_alone_titles: 0.559
three_times_the_papers_recall_rescored_100_titles: 0.961
learned_rotation_recall_alone_titles: 0.669
learned_rotation_recall_rescored_100_titles: 0.992
```

| 64-byte product code | Recall at ten, titles | After rescoring 100 |
| --- | --- | --- |
| Trained on three times the papers | 0.559 | 0.961 |
| With a learned rotation | 0.669 | 0.992 |

More papers change almost nothing. The learned rotation changes the winner: this product code ranks better than one-bit RaBitQ, for 8 more bytes a paper. RaBitQ's advantage is that it gets this close with no sample to draw, no rounds to choose and no codebooks to keep. We recommend RaBitQ as the first code to try at about 50 bytes. Choose a product code with a learned rotation when those last points of recall are worth a training run each time the collection changes.

Every recall here comes from a flat index, which compares the query with all 100,000 codes. One-bit codes don't require that. faiss's [`IndexIVFRaBitQ`](https://github.com/facebookresearch/faiss/blob/v1.16.1/faiss/IndexIVFRaBitQ.h) keeps them inside the lists of [chapter 3](#inverted-file). A query then reads only the lists that it opens, and the papers in the others are missed, as they are with [product codes inside lists](#rescore-the-short-list). Before you train one with the inner product, set `cp.spherical = False`, unless your vectors have length 1. By default [faiss scales the lists' centres to length 1](https://github.com/facebookresearch/faiss/blob/v1.16.1/faiss/IndexIVF.cpp), and subtracting such a short centre from a long vector hardly centres it.

## Choose the depth on tuning queries {#the-depth-to-rescore}

Depth 100 has served for comparing codes. Depth is how many of the codes' best candidates are rescored with the full vectors to give the final ten. To serve people, choose it as [chapter 6](#a-depth-for-your-size) did: on the book's [target](#nprobe-dial), recall at ten of 0.97 on the 1,000 tuning abstracts, and then report the 1,000 judging queries, which had no part in the choice. The target is set on abstracts, the harder test of a code: no abstract has a paper of its own in the collection, so most have a first paper that is not far ahead of the second.

Example `choose-a-depth` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""The rescoring depth for one-bit codes, chosen on the tuning half and judged on the judging half: the smallest depth in the
sweep 10, 20, 50, 100 and 200 whose recall at ten on the even abstract queries reaches 0.97. The odd queries, abstracts and
titles, then give the judged recall that the choice is reported with."""
import lib                                           # fixes threads and seeds before any numerical library loads

from lib import binary, codes, exact, store

TARGET = 0.97
DEPTHS = (10, 20, 50, 100, 200)
queries = store.load_queries()
vectors, titles, own_rows, abstracts = store.load_vectors(), queries["titles"], queries["title_rows"], queries["abstracts"]
tuning, judging = store.tune_judge(len(abstracts))   # even and odd query numbers, the same for both sets
index = binary.faiss_rabitq(vectors, nb_bits=1, qb=4)
abstract_tenth = exact.exact_top(abstracts, vectors)[1][:, 9]
title_tenth = exact.exact_top(titles, vectors)[1][:, 9]


def recall(query_set, tenth, rows, half):
    """Recall at ten on one half of a query set, where rows holds the papers each query returned, first ten used."""
    scores = exact.returned_scores(query_set[half], vectors, rows[half, :10])
    return exact.score_recall(scores, tenth[half], 10).mean()


abstract_rows = codes.rescore_depths(abstracts, vectors, index.search(abstracts, 200)[1], DEPTHS)
title_rows = codes.rescore_depths(titles, vectors, index.search(titles, 200)[1], DEPTHS)
tuning_recall = {depth: recall(abstracts, abstract_tenth, abstract_rows[depth][0], tuning) for depth in DEPTHS}
for depth in DEPTHS:
    print(f"tuning_abstracts_depth_{depth}: {tuning_recall[depth]:.3f}")
chosen = next(depth for depth in DEPTHS if tuning_recall[depth] >= TARGET)   # the smallest depth that reaches the target
print("chosen_depth:", chosen)

print("judged_recall_abstracts:", f"{recall(abstracts, abstract_tenth, abstract_rows[chosen][0], judging):.3f}")
print("judged_recall_titles:", f"{recall(titles, title_tenth, title_rows[chosen][0], judging):.3f}")
print("judged_titles_found:", f"{int(exact.titles_found(title_rows[chosen][0][judging, :10], own_rows[judging]).sum()):,}")
```

Output:

```text
tuning_abstracts_depth_10: 0.608
tuning_abstracts_depth_20: 0.805
tuning_abstracts_depth_50: 0.948
tuning_abstracts_depth_100: 0.985
tuning_abstracts_depth_200: 0.997
chosen_depth: 100
judged_recall_abstracts: 0.985
judged_recall_titles: 0.976
judged_titles_found: 999
```

| Depth | Recall at ten, tuning abstracts |
| --- | --- |
| 10 | 0.608 |
| 20 | 0.805 |
| 50 | 0.948 |
| 100 | 0.985 |
| 200 | 0.997 |

Past depth 50 the gains flatten, and every step deeper reads more full vectors for less recall.

The smallest of these depths that reaches the target is 100, where chapter 6's product codes, tried in steps of 50, needed 300.

It holds on the judging half, with recall of 0.985 on abstracts and 0.976 on titles, and 999 of the 1,000 judging titles find their own paper.

This depth was measured at 100,000 papers. [Product codes needed a deeper list as the collection grew](#a-depth-for-your-size), and we haven't measured how fast one-bit codes do. Choose yours at the size that you'll serve.

## Blurred, not lost {#blurred-not-lost}

Take the rescoring away for a moment. Alone, the one-bit codes (faiss's RaBitQ, with its default four-bit query) return about six of the true ten. [Chapter 1's graph](#find-a-title), with faiss's default settings, returns more than nine. Suppose that you had to serve one of them as it is, to people who type a title and expect that paper. Which would turn more of them away? Decide before you read on.

Example `blurred-or-lost` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
"""Blurred or lost: one-bit codes with no rescoring, against two graphs, on the title queries. For each search, the share of
the true ten that it returns at each place, where the true ten is exact search's, and the comparisons it makes per query.
The lines for the title's own paper in true first place show which titles each search loses. The last
three set the lead of the first and the tenth paper beside the spread of the codes' error, as rescore-depth does."""
import lib                                           # fixes threads and seeds before any numerical library loads

import faiss
import numpy as np

from lib import binary, exact, graph, store

queries = store.load_queries()
vectors, titles, own_rows = store.load_vectors(), queries["titles"], queries["title_rows"]
truth_rows, truth_scores = exact.exact_top(titles, vectors)
own_is_first = truth_rows[:, 0] == own_rows          # the title's own paper is in first place in exact search
exact_finds = exact.titles_found(truth_rows, own_rows)
print(f"titles_found_exact: {int(exact_finds.sum()):,}")


def report(label, found, work):
    """Titles found, recall at ten, the share of the true ten returned at each place, and the work per query."""
    recall = exact.score_recall(exact.returned_scores(titles, vectors, found), truth_scores[:, 9], 10).mean()
    print(f"titles_found_{label}: {int(exact.titles_found(found, own_rows).sum()):,}")
    print(f"recall_{label}_titles: {recall:.3f}")
    lost = exact_finds & ~exact.titles_found(found, own_rows)            # exact search finds the title, this search doesn't
    print(f"titles_lost_{label}: {int(lost.sum()):,}")
    print(f"own_first_among_lost_{label}: {int((lost & own_is_first).sum()):,}")
    returned = (found[:, None, :] == truth_rows[:, :, None]).any(2)      # (2000, 10): is each true place returned?
    for place in (1, 2, 5, 10):
        # Place 1 is column 0: the column of true place p is p - 1, so the share counts the titles whose true p-th paper came back.
        print(f"{label}_returned_at_place_{place}: {returned[:, place - 1].mean():.3f}")
    print(f"work_{label}_per_query: {work:,.0f}")


def graph_search(index, width):
    """The ten rows a graph returns for each title at one search width, and the comparisons per query that faiss counts.
    The counter is reset first, so the count is this search alone."""
    index.hnsw.efSearch = width
    faiss.cvar.hnsw_stats.reset()
    rows = index.search(titles, 10)[1]
    return rows, faiss.cvar.hnsw_stats.ndis / len(titles)


# Every code is compared with the query, so the codes' work is the whole collection, whatever the bytes.
codes_index = binary.faiss_rabitq(vectors, nb_bits=1, qb=4)
report("codes", codes_index.search(titles, 10)[1], len(vectors))

# faiss's defaults: 32 links, efConstruction 40, searched at width 16.
report("default_graph", *graph_search(graph.faiss_hnsw(vectors, 32, 40), 16))

# The book's graph: 16 links, efConstruction 80, searched at width 64.
report("book_graph", *graph_search(graph.faiss_hnsw(vectors, 16, 80), 64))

# The error is measured with the query kept whole, on each title's best 100 papers.
best_rows, best_scores = exact.exact_top(titles, vectors, k=100)
for place in (1, 10):
    lead = np.median(best_scores[:, place - 1] - best_scores[:, place])      # place p is column p - 1
    print(f"place_{place}_leads_{place + 1}_thousands: {lead / 1000:.0f}")
error = binary.rabitq_estimates(titles, vectors, binary.centre_of(vectors), best_rows) - best_scores
print(f"codes_error_spread_thousands: {np.median(error.std(axis=1)) / 1000:.0f}")      # within one query
```

Output:

```text
titles_found_exact: 1,997
titles_found_codes: 1,994
recall_codes_titles: 0.603
titles_lost_codes: 3
own_first_among_lost_codes: 0
codes_returned_at_place_1: 1.000
codes_returned_at_place_2: 0.895
codes_returned_at_place_5: 0.604
codes_returned_at_place_10: 0.319
work_codes_per_query: 100,000
titles_found_default_graph: 1,882
recall_default_graph_titles: 0.917
titles_lost_default_graph: 115
own_first_among_lost_default_graph: 113
default_graph_returned_at_place_1: 0.943
default_graph_returned_at_place_2: 0.947
default_graph_returned_at_place_5: 0.920
default_graph_returned_at_place_10: 0.891
work_default_graph_per_query: 588
titles_found_book_graph: 1,946
recall_book_graph_titles: 0.964
titles_lost_book_graph: 51
own_first_among_lost_book_graph: 48
book_graph_returned_at_place_1: 0.976
book_graph_returned_at_place_2: 0.978
book_graph_returned_at_place_5: 0.969
book_graph_returned_at_place_10: 0.948
work_book_graph_per_query: 978
place_1_leads_2_thousands: 359
place_10_leads_11_thousands: 4
codes_error_spread_thousands: 54
```

| Search | Recall at ten, titles | Titles found, of 2,000 | Work per query |
| --- | --- | --- | --- |
| One-bit codes, no rescoring | 0.603 | 1,994 | 100,000 |
| Default graph | 0.917 | 1,882 | 588 |
| Book's graph, width 64 | 0.964 | 1,946 | 978 |

The graph turns away far more. Of the 1,997 titles that exact search finds, it loses 115, and the codes lose 3.

Read the last column before you draw a lesson from that. The codes were compared with the query 100,000 times, once for every paper, and the graph made 588 comparisons. So this isn't a contest between two equal efforts, and bits have no special gift for finding titles. The same codes inside clusters would lose the papers in every list left unopened. What the table compares is two ways to be wrong: to score every paper a little wrongly, or to score a few exactly and never see the rest.

The difference shows when you ask which of the true ten come back:

| Place in the true ten | One-bit codes | Default graph | Book's graph, width 64 |
| --- | --- | --- | --- |
| 1 | 1.000 | 0.943 | 0.976 |
| 2 | 0.895 | 0.947 | 0.978 |
| 5 | 0.604 | 0.920 | 0.969 |
| 10 | 0.319 | 0.891 | 0.948 |

The codes keep the first place and lose more the further down you look. [Chapter 6](#product-codes) gave the reason, and it holds here too: an error does harm only where it is larger than the lead. Each paper is about 2,000 long, so a paper scored against itself gives about 4 million. For the median title, the first paper leads the second by 359 thousand. The one-bit codes' error, with the query kept whole, has a spread of about 54 thousand. The tenth paper leads the eleventh by 4 thousand, and can't survive that.

A skip follows no such rule. The graph misses papers because its walk never reached them, and a paper that was never scored gains nothing from a clear lead. It loses the lower places somewhat more often, but the first isn't safe: in 113 of the 115 titles that it lost, the missing paper was the true first.

The two mistakes also differ in what you can do about them. A blurred paper is usually still near the top, so rescoring a longer list brings it back. A skipped paper is on no list, and rescoring can't help it. Only more search can: the book's graph, which compares more papers, loses 51.

None of this makes a blurred ranking good enough for every question. Someone who pastes in an abstract wants all ten of the nearest papers, and there the codes' lower places are most of the answer.

**Working rule:** When people look for one paper that should stand clear of the rest, judge a search by titles found as well as recall, and prefer a blurred score for every paper to an exact score for some, if you can afford the work. When all ten places matter, rescore, and judge by recall.

## Keep the codes with their mean {#codes-belong-to-the-mean}

A code with nothing to train still has something to lose. Each bit says "above the mean" or "below the mean", and it is true only of the mean that it was made with.

Suppose that a weekly job refreshes the index's settings and, by mistake, calls faiss's `train()` on the index that is already full, with only the papers from the largest field. faiss replaces the mean and keeps the old codes. It raises no error.

Example `move-the-mean` (Python 3.13.16 · faiss-cpu 1.16.1 · numpy 2.6.0 · pandas 3.1.2 · pyarrow 27.0.0), passing in Edition 2027.01.4:

```python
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
```

Output:

```text
papers_in_largest_field: 46011
distance_between_means: 364
bits_that_would_change_percent: 8.5
same_fingerprint: no
own_mean_recall_alone_titles: 0.603
own_mean_recall_rescored_100_titles: 0.974
own_mean_rescored_100_titles_found: 1,997
only_mean_replaced_recall_alone_titles: 0.519
only_mean_replaced_recall_rescored_100_titles: 0.918
only_mean_replaced_rescored_100_titles_found: 1,996
mean_and_codes_replaced_recall_alone_titles: 0.594
mean_and_codes_replaced_recall_rescored_100_titles: 0.968
mean_and_codes_replaced_rescored_100_titles_found: 1,996
```

| Mean and codes | Recall at ten, titles | After rescoring 100 | Titles found after rescoring, of 2,000 |
| --- | --- | --- | --- |
| The collection's mean, its own codes | 0.603 | 0.974 | 1,997 |
| The largest field's mean, the old codes | 0.519 | 0.918 | 1,996 |
| The largest field's mean, every paper encoded again | 0.594 | 0.968 | 1,996 |

When [codebooks were replaced under their codes](#codes-belong-to-codebooks), recall fell to 0.000, and anyone who tried a search would have seen it. This mistake is quieter. Only 8.5% of the bits would be different under the other mean, so recall sags and doesn't collapse. People who search by title notice nothing, because titles found barely moves. You can't catch it by looking at answers.

The last row is a comfort. That mean describes one field and sits 364 away from the collection's. With codes of its own, it still gives nearly the recall of the right one. So an old mean isn't an emergency. As the collection grows, encode each new paper with the stored mean and leave the other codes alone. What does the damage is a mean and codes that don't match.

That calls for two checks, and they answer different questions. A fingerprint of the mean, stored with the codes, says whether the two belong together, yes or no. It says nothing about drift, since the stored mean is the one the codes were made with, however far the collection has moved from it. For drift, measure the distance between the stored mean and the collection's mean as it is today.

## Run one-bit codes in service {#one-bit-in-service}

Five things belong in the index's record, each with what to do when it changes.

1. **The mean and its fingerprint.** Store both with the codes, and compare the fingerprint each time the index is loaded or its settings are refreshed. If it doesn't match, don't serve: put the old mean back, or encode every paper with the new one and switch both together.

2. **How far the mean has drifted.** Once a month, record the distance from the stored mean to the current one, beside the month's recall. When recall at your depth falls and that distance has grown, encode a copy of the collection with the current mean and compare the two. Switch only if the copy's recall is better.

3. **Recall on both query sets, and titles found on titles.** Titles found alone hides a wrong mean, and recall alone hides missing first papers. If titles found drops, papers are being skipped, so look at the index around the codes: the lists opened, or the graph. If only recall drops, look at the mean first and then the depth.

4. **The depth, with its target and the number of papers.** Here that is 100, for 0.97 on tuning abstracts at 100,000 papers. Measure it again when the collection has grown by half. In a flat index the work grows in step with the collection, so record the codes compared for each query too. When that takes too long, put the codes inside clusters and measure the pair.

5. **The query's bits, and where the full vectors are.** `qb` belongs to the search and not to the codes, so a change of configuration can lower recall with no paper touched. Record it, and measure recall again if it changes. Rescoring and encoding both need the full vectors, which [can wait on disk](#full-vectors-on-disk). Alert when the file is missing, and don't fall back to the codes' own ranking without saying so.

**The decisions this chapter made:**

- At about 50 bytes a paper, start with one-bit RaBitQ codes: both corrections, the query at faiss's default of four bits, and no training beyond the mean.
- Use a product code with a learned rotation when its extra recall is worth repeating the training.
- Rescore to a depth chosen on tuning abstracts, 100 here.
- Replace a mean and its codes together, or leave both alone.
- Report titles found beside recall, because a blurred paper can be rescored and a skipped one can't.
