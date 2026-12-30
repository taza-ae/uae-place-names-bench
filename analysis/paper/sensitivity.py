"""Recompute the Taza working paper's paired comparisons from published ranks.
Run in the repository under analysis/paper. Python 3.9+, standard library only.
"""
import argparse
import collections
import csv
import hashlib
import json
import math
from pathlib import Path
import random
from statistics import fmean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
B = 10000
SEED = 20261230


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def results(filename, table, check):
    target = HERE / filename
    if check:
        expected = [{k: str(v) for k, v in row.items()} for row in table]
        if rows(target) != expected:
            raise ValueError(f"Different data in {filename}")
    else:
        with target.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=table[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)


def group(data, field):
    grouped = collections.defaultdict(list)
    for row in data:
        grouped[row[field]].append(row)
    return grouped


def observations():
    for direction, lang in (("ara-eng", "ar"), ("eng-ara", "en")):
        folder = ROOT / "bench/retrieval" / direction
        with (folder / "qrels.tsv").open(encoding="utf-8") as f:
            gold = collections.defaultdict(set)
            for row in csv.DictReader(f, delimiter="\t"):
                if int(row["score"]) > 0:
                    gold[row["query-id"]].add(row["corpus-id"])
        names = group([r for r in rows(ROOT / "data/names.csv") if r["lang"] == lang], "name")
        for line in (folder / "queries.jsonl").read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            qid, text = item["_id"], item["text"]
            place_ids = {r["place_id"] for r in names[text]}
            if not gold[qid] or not place_ids:
                raise ValueError(qid)
            yield (direction, qid, text, gold[qid], place_ids)


def coverage(data, field):
    return round(100 * fmean(r[field] for r in data), 5)


def sensitivity(model, slots, label, data, key=None):
    units = [data] if key is None else list(group(data, key).values())
    def score(field):
        return round(100 * fmean(fmean(r[field] for r in u) for u in units), 5)
    return dict(model=model, slots=slots, sample=label, queries=len(data),
                units=len(data) if key is None else len(units),
                original_pct=score("standard"), mixed_pct=score("mixed"),
                change_pp=score("difference"))


def bootstrap(model, data, slots, field):
    families = group(data, "family")
    groups = [(sum(r[field] for r in f), len(f)) for _, f in sorted(families.items())]
    rng = random.Random(SEED)
    estimates = []
    for _ in range(B):
        total, count = map(sum, zip(*rng.choices(groups, k=len(groups))))
        estimates.append(100 * total / count)
    estimates.sort()
    return dict(model=model, slots=slots, clusters=len(groups), queries=len(data),
                change_pp=coverage(data, field),
                lower_pp=round(estimates[math.ceil(B * .025) - 1], 5),
                upper_pp=round(estimates[math.ceil(B * .975) - 1], 5))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for line in (HERE / "paper-inputs.sha256").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Input differs from the archived snapshot: {name}")
    places = {r["place_id"]: r for r in rows(ROOT / "data/places.csv")}
    records = list(observations())
    pred = {p.stem: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((ROOT / "results/top10").glob("*.json"))}
    letters = pred.pop("lexical")
    earlier = {(r["model"], r["direction"], r["query"]): r
               for r in rows(ROOT / "analysis/shortlist/decisions.csv")}
    comparisons, intervals, capacities, influence = [], [], [], []
    outcomes = []
    for model, ranking in pred.items():
        data = []
        for direction, qid, text, gold, ids in records:
            first, second, third = ranking[direction][qid][:3]
            spelling = letters[direction][qid][0]
            standard = int(first in gold or second in gold)
            mixed = int(first in gold or (second if spelling == first else spelling) in gold)
            original3 = int(standard or third in gold)
            mixed3 = int(standard or (third if spelling in (first, second) else spelling) in gold)
            detail = dict(model=model, direction=direction, query=qid)
            top = ranking[direction][qid]
            if len(set(top)) != 10 or len(top) != 10:
                raise ValueError("Need ten distinct candidates")
            for k in range(2, 11):
                kept = set(top[:k - 1])
                replacement = top[k - 1] if spelling in kept else spelling
                detail[f"model_{k}"] = int(bool(gold.intersection(top[:k])))
                detail[f"hybrid_{k}"] = int(bool(gold.intersection(kept | {replacement})))
                detail[f"letters_{k}"] = int(bool(gold.intersection(letters[direction][qid][:k])))
            if (standard, mixed, original3, mixed3) != tuple(detail[key] for key in
                    ("model_2", "hybrid_2", "model_3", "hybrid_3")):
                raise ValueError("Cutoff mismatch")
            outcomes.append(detail)
            old = earlier[model, direction, qid]
            if (int(old["standard"]), int(old["mixed"])) != (standard, mixed):
                raise ValueError(f"Mismatch in {model}, {qid}")
            place = places[next(iter(ids))] if len(ids) == 1 else {}
            data.append(dict(direction=direction, query=qid, key=(direction, text.casefold()),
                             place=place.get("place_id"), family=place.get("family"),
                             source=place.get("source"), standard=standard, mixed=mixed,
                             difference=mixed-standard, difference3=mixed3-original3,
                             original3=original3, mixed3=mixed3))
        for k in (2, 3):
            scored = data if k == 2 else [
                dict(r, standard=r["original3"], mixed=r["mixed3"], difference=r["difference3"])
                for r in data
            ]
            unique = [r for r in scored if r["place"]]
            for label, sample, key in [
                ("full", scored, None), ("casefold_groups", scored, "key"),
                ("unambiguous", unique, None), ("equal_place", unique, "place"),
                ("equal_family", unique, "family")
            ]:
                comparisons.append(sensitivity(model, k, label, sample, key))
            for source, sample in sorted(group(unique, "source").items()):
                comparisons.append(sensitivity(model, k, source, sample))
                for direction, subset in sorted(group(sample, "direction").items()):
                    comparisons.append(sensitivity(model, k, source + "/" + direction, subset))
            for direction, sample in sorted(group(unique, "direction").items()):
                comparisons.append(sensitivity(model, k, "equal_place/" + direction, sample, "place"))
            intervals.append(bootstrap(model, unique, k, "difference"))
            total = sum(r["difference"] for r in unique)
            for family, sample in sorted(group(unique, "family").items()):
                delta = sum(r["difference"] for r in sample)
                influence.append(dict(model=model, slots=k, excluded_family=family,
                                      omitted_queries=len(sample), remaining_delta=total-delta))
        sample = [r for r in outcomes if r["model"] == model]
        for k in range(2, 11):
            left, right = f"model_{k}", f"hybrid_{k}"
            gain = sum(r[right] > r[left] for r in sample)
            loss = sum(r[left] > r[right] for r in sample)
            capacities.append(dict(model=model, slots=k, queries=len(sample),
                                   original=sum(r[left] for r in sample),
                                   mixed=sum(r[right] for r in sample),
                                   letters=sum(r[f"letters_{k}"] for r in sample),
                                   gain=gain, loss=loss, net=gain-loss))
    results("query_outcomes.csv", outcomes, args.check)
    if len(earlier) != 12070 or len(intervals) != 20 or len(influence) != 4760:
        raise ValueError("Unexpected input size")
    results("weighting.csv", comparisons, args.check)
    results("intervals.csv", intervals, args.check)
    results("capacity.csv", capacities, args.check)
    results("leave_one_family_out.csv", influence, args.check)
    print("Verified 12,070 paired decisions and 4,760 family omissions.")


if __name__ == "__main__":
    main()
