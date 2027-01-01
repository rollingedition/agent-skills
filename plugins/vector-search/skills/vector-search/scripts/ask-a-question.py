"""A typed question, embedded live with the pinned model, then its ten nearest papers by exact search. The live vector is
checked against the shipped vectors for 20 titles: a title is embedded with the model's query prefix, as the book's title
queries were."""
import json
from pathlib import Path

import lib                                           # fixes threads and seeds before any numerical library loads

import numpy as np

from lib import store
from lib.question import SCALE, embed_question

QUESTIONS = json.loads((Path(__file__).resolve().parent / "data" / "questions.json").read_text())
text = next(q["text"] for q in QUESTIONS if q["id"] == "q5")       # the question the chapter uses

papers = store.load_papers()
vectors = store.load_vectors()
query_sets = store.load_queries()

question_vector = embed_question(text)               # live, on this machine, with the pinned model
scores = vectors @ question_vector                   # the dot product with every paper: exact in float32
top = np.lexsort((np.arange(len(vectors)), -scores))[:10]   # best first; a tie goes to the lower row
assert not papers.withdrawn.to_numpy()[top].any()    # none of the ten is withdrawn
print("question:", text)
for rank, row in enumerate(top, 1):
    paper = papers.iloc[row]
    # Dividing by SCALE squared gives the cosine, the dot product of the two vectors with their lengths taken out.
    print(rank, paper.id, f"[{paper.group}]", paper.title, f"{scores[row] / SCALE ** 2:.2f}")

# The first 20 title queries, embedded again from their titles, against the shipped copies: the largest gap in any number.
title_texts = papers.title.to_numpy()[query_sets["title_rows"][:20]]
live = np.array([embed_question(t) for t in title_texts])
print("live_vs_shipped_max_difference:", int(np.abs(live - query_sets["titles"][:20]).max()))
