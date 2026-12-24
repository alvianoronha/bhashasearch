# build_bm25.py
# Goal: build a keyword search index over all passages.

import json

import bm25s
from tqdm import tqdm

from textutil import tokenize

INPUT = "data/hi_passages.jsonl"
INDEX_DIR = "data/bm25_hi"

corpus_tokens = []
with open(INPUT, encoding="utf-8") as f:
    for line in tqdm(f, desc="Reading"):
        p = json.loads(line)
        # Index the title together with the text, because passages often
        # say "she" or "he" and only the title has the name.
        corpus_tokens.append(tokenize(p["title"] + ". " + p["text"]))

retriever = bm25s.BM25()
retriever.index(corpus_tokens)
retriever.save(INDEX_DIR)
print("Index saved in", INDEX_DIR)