# script_count.py
# Goal: for each sentence, count how many characters are
# Devanagari (Hindi), Kannada, or Latin (English letters).

sentences = [
    "Hello, how are you?",
    "नमस्ते, आप कैसे हैं?",
    "ನಮಸ್ಕಾರ, ನೀವು ಹೇಗಿದ್ದೀರಿ?",
    "Namaskara, neevu hegiddiri?",
]


def count_scripts(text):
    counts = {"devanagari": 0, "kannada": 0, "latin": 0, "other": 0}

    for ch in text:
        code = ord(ch)
        if 0x0900 <= code <= 0x097F:
            counts["devanagari"] += 1
        elif 0x0C80 <= code <= 0x0CFF:
            counts["kannada"] += 1
        elif ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            counts["latin"] += 1
        else:
            counts["other"] += 1

    return counts


for s in sentences:
    print(s)
    print(count_scripts(s))
    print()