#!/usr/bin/env python3
"""A baseline with no model: write the Arabic name in Latin letters with a fixed letter table, then compare
character trigrams.

    python baselines/lexical.py            # prints the scores and writes results/top10/lexical.json

The table is one Latin string per Arabic letter (ق as q, ج as j, ة dropped, the article ال as "al "). It knows no
vowels, no words and no numbers-as-words, which is the point: it shows how far letters alone go.
Standard library only.
"""
import json, math, os, re, sys, unicodedata
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bench

LETTERS = {
    "ا": "a", "أ": "a", "إ": "i", "آ": "a", "ٱ": "a", "ء": "", "ؤ": "u", "ئ": "i", "ب": "b", "ت": "t", "ث": "th",
    "ج": "j", "ح": "h", "خ": "kh", "د": "d", "ذ": "dh", "ر": "r", "ز": "z", "س": "s", "ش": "sh", "ص": "s", "ض": "d",
    "ط": "t", "ظ": "z", "ع": "a", "غ": "gh", "ف": "f", "ق": "q", "ك": "k", "ل": "l", "م": "m", "ن": "n", "ه": "h",
    "ة": "a", "و": "w", "ي": "y", "ى": "a", "پ": "p", "چ": "ch", "ڤ": "v", "گ": "g",
}
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def romanize(arabic):
    out = []
    for word in arabic.translate(DIGITS).split():
        word = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", word)
        if word.startswith("ال") and len(word) > 3:
            out.append("al")
            word = word[2:]
        out.append("".join(LETTERS.get(c, c if c.isascii() else "") for c in word))
    return " ".join(out)


def fold(latin):
    latin = unicodedata.normalize("NFKD", latin)
    latin = "".join(c for c in latin if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", latin).strip()


def grams(text):
    text = f"  {text} "
    return Counter(text[i:i + 3] for i in range(len(text) - 2))


class Space:
    """Trigram vectors weighted by how rare a trigram is among the strings given."""

    def __init__(self, texts):
        df = Counter(g for t in set(texts) for g in grams(t))
        n = len(set(texts))
        self.idf = {g: math.log(1 + n / c) for g, c in df.items()}
        self.default = math.log(1 + n)

    def vector(self, text):
        v = {g: c * self.idf.get(g, self.default) for g, c in grams(text).items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {g: x / norm for g, x in v.items()}


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(g, 0.0) for g, x in a.items())


def latin(text):
    return fold(romanize(text)) if re.search(r"[\u0600-\u06FF]", text) else fold(text)


def predict():
    pred = {"retrieval": {}, "pairs": {}}
    for subset in bench.SUBSETS:
        corpus, queries, _ = bench.retrieval(subset)
        space = Space([latin(t) for t in corpus.values()])
        docs = {d: space.vector(latin(t)) for d, t in corpus.items()}
        pred["retrieval"][subset] = {}
        for q, text in queries.items():
            qv = space.vector(latin(text))
            ranked = sorted(docs, key=lambda d: (-cosine(qv, docs[d]), d))
            pred["retrieval"][subset][q] = ranked[:10]
    rows = bench.pairs()
    space = Space([latin(r["sentence2"]) for r in rows])
    for r in rows:
        pred["pairs"][r["id"]] = round(cosine(space.vector(latin(r["sentence1"])), space.vector(latin(r["sentence2"]))), 5)
    return pred


if __name__ == "__main__":
    pred = predict()
    scores = bench.score(pred)
    kept = {"model": "letter table + character trigrams", **pred["retrieval"],
            "pairs": pred["pairs"]}
    os.makedirs(os.path.join(bench.HERE, "results", "top10"), exist_ok=True)
    with open(os.path.join(bench.HERE, "results", "top10", "lexical.json"), "w", encoding="utf-8") as f:
        json.dump(kept, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(json.dumps(scores, indent=2))
