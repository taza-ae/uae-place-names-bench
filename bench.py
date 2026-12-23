"""Loaders and metrics of uae-place-names-bench. Standard library only.

    import bench
    corpus, queries, qrels = bench.retrieval("ara-eng")     # {id: text}, {id: text}, {query id: {doc id, ...}}
    pairs = bench.pairs()                                   # [{"id", "sentence1", "sentence2", "label", "kind"}, ...]
    bench.score_retrieval(ranking, qrels)                   # ranking: {query id: [doc ids, best first]}
    bench.score_pairs(scores, pairs)                        # scores: {pair id: similarity, higher = same place}

Source: Taza (https://taza.ae), uae-place-names-bench. Code MIT.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
SUBSETS = ("ara-eng", "eng-ara")


def _jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def retrieval(subset, root=HERE):
    """Corpus, queries and relevance judgements of one direction: 'ara-eng' (Arabic spelling, find the English
    name) or 'eng-ara' (English spelling, find the Arabic name)."""
    base = os.path.join(root, "bench", "retrieval", subset)
    corpus = {r["_id"]: r["text"] for r in _jsonl(os.path.join(base, "corpus.jsonl"))}
    queries = {r["_id"]: r["text"] for r in _jsonl(os.path.join(base, "queries.jsonl"))}
    qrels = {}
    with open(os.path.join(base, "qrels.tsv"), encoding="utf-8") as f:
        next(f)
        for line in f:
            q, d, s = line.rstrip("\n").split("\t")
            if int(s) > 0:
                qrels.setdefault(q, set()).add(d)
    return corpus, queries, qrels


def pairs(root=HERE):
    return _jsonl(os.path.join(root, "bench", "pairs", "test.jsonl"))


def score_retrieval(ranking, qrels, k=10):
    """nDCG@k, MRR@k, hit@1 and recall@k, averaged over every query that has an answer.
    A query missing from `ranking` scores zero."""
    ndcg = mrr = hit1 = recall = 0.0
    for q, relevant in qrels.items():
        top = list(ranking.get(q, []))[:k]
        gains = [1.0 if d in relevant else 0.0 for d in top]
        dcg = sum(g / math.log2(i + 2) for i, g in enumerate(gains))
        ideal = sum(1.0 / math.log2(i + 2) for i in range(min(len(relevant), k)))
        ndcg += dcg / ideal
        mrr += next((1.0 / (i + 1) for i, g in enumerate(gains) if g), 0.0)
        hit1 += gains[0] if gains else 0.0
        recall += sum(gains) / len(relevant)
    n = len(qrels)
    return {f"ndcg_at_{k}": ndcg / n, f"mrr_at_{k}": mrr / n, "hit_at_1": hit1 / n, f"recall_at_{k}": recall / n, "queries": n}


def score_pairs(scores, pair_rows):
    """Average precision of the similarity as a detector of 'same place', and the best accuracy any single
    threshold reaches. A pair missing from `scores` gets the lowest similarity."""
    floor = min(scores.values(), default=0.0) - 1.0
    rows = sorted(((scores.get(r["id"], floor), r["label"]) for r in pair_rows), key=lambda x: -x[0])
    positives = sum(label for _, label in rows)
    hits, ap, i = 0, 0.0, 0
    best_acc = (len(rows) - positives) / len(rows)          # threshold above every score: all called different
    while i < len(rows):                                    # ties are taken together, so the order inside a tie cannot matter
        j = i
        while j < len(rows) and rows[j][0] == rows[i][0]:
            j += 1
        tie_pos = sum(label for _, label in rows[i:j])
        if tie_pos:
            ap += tie_pos * (hits + tie_pos) / j
        hits += tie_pos
        best_acc = max(best_acc, (hits + (len(rows) - j) - (positives - hits)) / len(rows))
        i = j
    return {"ap": ap / positives, "best_accuracy": best_acc, "pairs": len(rows), "same_place": positives}


def score(predictions, root=HERE):
    """Score a predictions object: {"retrieval": {subset: {query id: [doc ids]}}, "pairs": {pair id: similarity}}."""
    out = {}
    for subset in SUBSETS:
        if subset in predictions.get("retrieval", {}):
            _, _, qrels = retrieval(subset, root)
            out[subset] = score_retrieval(predictions["retrieval"][subset], qrels)
    if predictions.get("pairs"):
        out["pairs"] = score_pairs(predictions["pairs"], pairs(root))
    return out
