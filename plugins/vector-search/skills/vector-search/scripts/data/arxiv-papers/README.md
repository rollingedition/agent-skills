# 100,000 arXiv papers and their vectors

A dated snapshot, fetched on Dec 31, 2026 through arXiv's OAI-PMH endpoint (`arXivRaw`, datestamps Sep 1 to Dec 30, 2026), at the rate arXiv asks for. It isn't fetched again for later editions. Author names were dropped at the fetch and are in none of these files.

| File | What it holds |
| --- | --- |
| `papers.parquet` | The 100,000 papers in the order they were submitted, Aug 28 to Nov 13, 2026: `id`, `title`, `primary` and `group` (the main category, and the part before its dot), `categories`, `license`, `submitted`, `updated`, `nver` (versions), `withdrawn`. Row 0 is vector 0 |
| `vectors-1.npz` to `vectors-5.npz` | Their vectors, 20,000 rows of 384 each, in order, under the key `vectors` |
| `queries.parquet` | The next 2,000 papers to arrive (Nov 13 to 15, 2026), with their abstracts. None is among the 100,000 |
| `queries.npz` | `abstracts`: the vectors of those 2,000 papers. `titles`: 2,000 of the collection's own titles, embedded as questions. `title_rows`: the row each title belongs to |
| `abstracts-sample.parquet` | The abstracts of those 2,000 titles' papers, in `title_rows` order |
| `files.json` | Each file's size and SHA-256 |

**The vectors** come from `BAAI/bge-small-en-v1.5` (MIT) at revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, from "title. abstract", cut at 256 tokens. A title used as a question carries the model's prefix, "Represent this sentence for searching relevant passages: ". Each vector is scaled to length 2,000 and rounded to whole numbers, stored in 16 bits. As 32-bit floats, their dot products are exact, so a score is the same on every machine.

**Checked when it was made:** exact search finds 1,997 of the 2,000 titles' own papers in its first ten. 94 papers were withdrawn, and are flagged.

**Licence:** arXiv's metadata, titles and abstracts included, is under CC0 1.0 (<https://info.arxiv.org/help/license/index.html>). Each paper's own licence, in `license`, covers the paper, which isn't here. Thank you to arXiv for use of its open access interoperability. arXiv hasn't reviewed or endorsed this book.
