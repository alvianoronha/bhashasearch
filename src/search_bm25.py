# search_bm25.py
# Goal: read questions from a file, show the top 5 passages for each.

import json

import bm25s

from textutil import tokenize

PASSAGES = "data/hi_passages.jsonl"
INDEX_DIR = "data/bm25_hi"
QUESTIONS = "eval/try_questions.txt"
OUTPUT = "data/try_results.txt"

passages = []
with open(PASSAGES, encoding="utf-8") as f:
    for line in f:
        passages.append(json.loads(line))

retriever = bm25s.BM25.load(INDEX_DIR)

with open(QUESTIONS, encoding="utf-8") as f:
    questions = [q.strip() for q in f if q.strip()]

with open(OUTPUT, "w", encoding="utf-8") as out:
    for q in questions:
        results, scores = retriever.retrieve([tokenize(q)], k=5)
        out.write("QUESTION: " + q + "\n")
        for rank, (idx, score) in enumerate(zip(results[0], scores[0]), start=1):
            p = passages[int(idx)]
            out.write(f"  {rank}. [{score:.2f}] {p['id']} | {p['title']}\n")
            out.write("     " + p["text"][:200] + "\n")
        out.write("\n")

print("Done. Open", OUTPUT)