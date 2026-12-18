# extract_articles.py
# Goal: read the big Wikipedia file and save each article's
# title and clean text, one article per line, in a new file.
import re
import bz2
import json
import xml.etree.ElementTree as ET

import mwparserfromhell
from tqdm import tqdm

INPUT = "data/hiwiki-latest-pages-articles.xml.bz2"
OUTPUT = "data/hi_articles.jsonl"
MIN_CHARS = 200      # skip very short articles
LIMIT = None        # stop after this many (use None for everything)


def local(tag):
    # XML tags look like "{http://...}title". Keep only "title".
    return tag.rsplit("}", 1)[-1]


IMAGE_PREFIXES = ("file:", "image:", "चित्र:", "संचिका:", "category:", "श्रेणी:")


def clean(wikitext):
    code = mwparserfromhell.parse(wikitext)

    # 1. Remove picture and category links completely
    for link in code.filter_wikilinks():
        title = str(link.title).strip().lower()
        if title.startswith(IMAGE_PREFIXES):
            try:
                code.remove(link)
            except ValueError:
                pass  # already removed together with its parent

    # 2. Remove the remaining wiki markup
    text = code.strip_code().strip()

    # 3. Drop lines that still contain "|" (leftover captions and tables)
    lines = [ln for ln in text.split("\n") if "|" not in ln]
    text = "\n".join(lines)

    # 4. Tidy up: empty brackets, extra spaces, extra blank lines
    text = re.sub(r"\(\s*\)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def main():
    kept = 0
    title = ns = text = None
    is_redirect = False

    with bz2.open(INPUT, "rb") as f, open(OUTPUT, "w", encoding="utf-8") as out:
        for event, elem in tqdm(ET.iterparse(f, events=("end",))):
            tag = local(elem.tag)

            if tag == "title":
                title = elem.text
            elif tag == "ns":
                ns = elem.text
            elif tag == "redirect":
                is_redirect = True
            elif tag == "text":
                text = elem.text
            elif tag == "page":
                # We reached the end of one page: decide whether to keep it
                if ns == "0" and not is_redirect and text:
                    cleaned = clean(text)
                    if len(cleaned) >= MIN_CHARS:
                        record = {
                            "id": f"hi-wiki-{kept:06d}",
                            "title": title,
                            "text": cleaned,
                        }
                        out.write(json.dumps(record, ensure_ascii=False) + "\n")
                        kept += 1
                        if LIMIT and kept >= LIMIT:
                            break
                # Reset for the next page and free memory
                title = ns = text = None
                is_redirect = False
                elem.clear()

    print("Saved articles:", kept)


main()
