# make_passages.py
# Goal: cut each article into small passages with stable ids.

import json
import re
from urllib.parse import quote

from tqdm import tqdm

INPUT = "data/hi_articles.jsonl"
OUTPUT = "data/hi_passages.jsonl"
MAX_CHARS = 500        # a passage is at most about this long
MIN_PARAGRAPH = 30     # ignore very short lines (headings, junk)
MIN_PASSAGE = 50       # drop passages that are too tiny

# Headings that start the "links and references" part at the end of an article
END_HEADINGS = {
    "सन्दर्भ", "संदर्भ", "बाहरी कड़ियाँ", "बाहरी कड़ियां",
    "इन्हें भी देखें", "टिप्पणियाँ", "आगे पढ़ें", "ग्रन्थसूची",
}


def chop(sentence):
    # Cut a very long "sentence" into pieces of at most MAX_CHARS, at spaces
    pieces = []
    while len(sentence) > MAX_CHARS:
        cut = sentence.rfind(" ", 0, MAX_CHARS)
        if cut <= 0:
            cut = MAX_CHARS
        pieces.append(sentence[:cut].strip())
        sentence = sentence[cut:].strip()
    if sentence:
        pieces.append(sentence)
    return pieces


def split_sentences(paragraph):
    # Split after the Hindi full stop (।), double danda (॥), "?", "!" or "."
    parts = re.split(r"(?<=[।॥?!])\s+|(?<=\.)\s+", paragraph)
    sentences = []
    for part in parts:
        part = part.strip()
        if part:
            sentences.extend(chop(part))
    return sentences


def make_passages(text):
    passages = []
    current = ""
    for paragraph in text.split("\n"):
        paragraph = paragraph.strip()
        if paragraph in END_HEADINGS:
            break
        if len(paragraph) < MIN_PARAGRAPH:
            continue
        for sentence in split_sentences(paragraph):
            if current and len(current) + 1 + len(sentence) > MAX_CHARS:
                passages.append(current)
                current = sentence
            else:
                current = (current + " " + sentence).strip()
    if current:
        passages.append(current)
    return passages


def main():
    total_articles = 0
    total_passages = 0

    with open(INPUT, encoding="utf-8") as f, open(OUTPUT, "w", encoding="utf-8") as out:
        for line in tqdm(f):
            article = json.loads(line)
            total_articles += 1

            for n, passage in enumerate(make_passages(article["text"]), start=1):
                if len(passage) < MIN_PASSAGE:
                    continue
                record = {
                    "id": f"{article['id']}-p{n}",
                    "article_id": article["id"],
                    "title": article["title"],
                    "url": "https://hi.wikipedia.org/wiki/"
                    + quote(article["title"].replace(" ", "_")),
                    "text": passage,
                }
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                total_passages += 1

    print("Articles:", total_articles)
    print("Passages:", total_passages)


main()