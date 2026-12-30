"""Recompute the two-slot address lookup comparison from the archived rankings."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
import bench


def verify_inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        expected, filename = line.split("  ", 1)
        if hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Input changed: {filename}. See the pinned source in README.md.")


def compare(direction, model, rankings, letters, examples):
    corpus, queries, relevant = bench.retrieval(direction)
    if set(queries) != set(relevant) or set(queries) != set(rankings) or set(queries) != set(letters):
        raise ValueError(f"Query mismatch for {model}, {direction}")
    for q, answers in relevant.items():
        first, next_model = rankings[q][:2]
        by_letters = letters[q][:2]
        if len({first, next_model}) < 2 or len(set(by_letters)) != 2:
            raise ValueError(f"Duplicate candidate for {q}")
        if not {first, next_model, *by_letters}.issubset(corpus):
            raise ValueError(f"Unknown document for {q}")
        same = by_letters[0] == first
        alternative = next_model if same else by_letters[0]
        standard = bool({first, next_model} & answers)
        mixed = bool({first, alternative} & answers)
        gain, loss = int(mixed and not standard), int(standard and not mixed)
        if model == "Snowflake__snowflake-arctic-embed-l-v2.0":
            examples.append(dict(direction=direction, query_id=q, query=queries[q],
                                 first=corpus[first], second=corpus[next_model],
                                 alternative=corpus[alternative],
                                 target=" | ".join(corpus[k] for k in sorted(answers)),
                                 gain=gain, loss=loss))
        yield dict(direction=direction, model=model, query=q, first=int(first in answers),
                   lexical=int(bool(set(by_letters) & answers)), standard=int(standard),
                   mixed=int(mixed), gain=gain, loss=loss, shared_first=int(same))


def save(filename, rows, check):
    path = HERE / filename
    if check:
        with path.open(encoding="utf-8-sig", newline="") as f:
            actual = list(csv.DictReader(f))
        if actual != [{k: str(v) for k, v in row.items()} for row in rows]:
            raise ValueError(f"Reproduction failed for {filename}")
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without rewriting files")
    args = parser.parse_args()
    verify_inputs()
    models = {p.stem: json.loads(p.read_text(encoding="utf-8"))
              for p in sorted((ROOT / "results/top10").glob("*.json"))}
    letters = models.pop("lexical")
    decisions, examples, summary = [], [], []
    fields = ("first", "lexical", "standard", "mixed", "gain", "loss", "shared_first")
    for model, ranks in models.items():
        for direction in bench.SUBSETS:
            decisions.extend(compare(direction, model, ranks[direction], letters[direction], examples))
    for model in models:
        for direction in (*bench.SUBSETS, "both"):
            rows = [r for r in decisions if r["model"] == model
                    and direction in ("both", r["direction"])]
            totals = {field: sum(r[field] for r in rows) for field in fields}
            if totals["mixed"] - totals["standard"] != totals["gain"] - totals["loss"]:
                raise ValueError("Inconsistent paired differences")
            summary.append(dict(model=model, direction=direction, n=len(rows), **totals))
    if len(examples) != 1207 or len(decisions) != 12070:
        raise ValueError("Unexpected input size")
    for filename, rows in (("scores.csv", summary), ("decisions.csv", decisions),
                           ("examples.csv", examples)):
        save(filename, rows, args.check)
    print("Verified 10 models, 1,207 queries per model and 30 summary rows.")


if __name__ == "__main__":
    main()
