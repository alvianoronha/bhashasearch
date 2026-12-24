# inspect_passages.py
# Goal: see how long the passages are and read some random ones.

import json
import random

passages = []
with open("data/hi_passages.jsonl", encoding="utf-8") as f:
    for line in f:
        passages.append(json.loads(line))

lengths = [len(p["text"]) for p in passages]
print("Passages:", len(passages))
print("Shortest:", min(lengths), "characters")
print("Longest:", max(lengths), "characters")
print("Average:", sum(lengths) // len(lengths), "characters")

random.seed(1)  # same random choice every time
sample = random.sample(passages, 10)

with open("data/sample.txt", "w", encoding="utf-8") as out:
    for p in sample:
        out.write(p["id"] + " | " + p["title"] + "\n")
        out.write(p["text"] + "\n\n")

print("Wrote 10 random passages to data/sample.txt")