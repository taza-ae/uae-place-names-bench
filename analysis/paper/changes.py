"""Export every two-suggestion BGE-M3 flip, in query order within direction."""
import argparse
import csv
from collections import defaultdict
from io import StringIO
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = HERE / "taza-bge-m3-218-changes.csv"
HEADER = ["direction", "query_id", "input", "first_suggestion", "old_second",
          "new_second", "change", "source", "credit_url", "analysis_license"]


def names(path):
    rows = map(json.loads, path.read_text(encoding="utf-8").splitlines())
    return {r["_id"]: r["text"] for r in rows}


def changes():
    folder = ROOT / "results/top10"
    model = json.loads((folder / "BAAI__bge-m3.json").read_text(encoding="utf-8"))
    spelling = json.loads((folder / "lexical.json").read_text(encoding="utf-8"))
    for direction in ("ara-eng", "eng-ara"):
        source = ROOT / "bench/retrieval" / direction
        corpus = names(source / "corpus.jsonl")
        gold = defaultdict(set)
        with (source / "qrels.tsv").open(encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                if int(row["score"]) > 0:
                    gold[row["query-id"]].add(row["corpus-id"])
        for query, text in names(source / "queries.jsonl").items():
            first, second = model[direction][query][:2]
            proposed = spelling[direction][query][0]
            if first in gold[query] or proposed == first:
                continue
            delta = int(proposed in gold[query]) - int(second in gold[query])
            if delta:
                yield [direction, query, text, corpus[first], corpus[second],
                       corpus[proposed], delta, "Taza Research",
                       "https://taza.ae/research/", "CC BY 4.0"]


def export():
    out = StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(changes())
    return out.getvalue().encode("utf-8-sig")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if OUTPUT.read_bytes() != export():
            raise SystemExit("Published queries differ from the rankings.")
    else:
        OUTPUT.write_bytes(export())
