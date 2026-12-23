#!/usr/bin/env python3
"""Make results/RESULTS.md, results/summary.json and the table in the README from the result files.

    python tools/results_table.py            # rewrites them
    python tools/results_table.py --check    # fails if they differ, or if our scorer and MTEB disagree

Reads results/top10/*.json (the ten best documents per query and a score per pair, for every run) and
results/mteb/*.json (MTEB's own scores for the embedding models). Standard library only.
"""
import csv, glob, json, os, re, sys

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, HERE)
import bench

NO_MODEL = "lexical"
START, END = "<!-- results:start -->", "<!-- results:end -->"
TOLERANCE = 0.002          # largest difference allowed between MTEB's nDCG@10 and ours (ties are ordered differently)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def places():
    with open(os.path.join(HERE, "data", "places.csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def doc_places(subset):
    """Document id -> the places that carry that official name, for one direction."""
    field = "name_en" if subset == "ara-eng" else "name_ar"
    corpus, _, _ = bench.retrieval(subset)
    by_text = {}
    for p in places():
        by_text.setdefault(p[field], []).append(p)
    return {d: by_text[text] for d, text in corpus.items()}


def siblings(subset, ranking):
    """How the first answer fails: on a sibling (same family, other ordinal, number or direction) or elsewhere."""
    _, _, qrels = bench.retrieval(subset)
    docs = doc_places(subset)
    out = {"queries_with_sibling": 0, "queries_without_sibling": 0, "hit1_with_sibling": 0, "hit1_without_sibling": 0,
           "errors": 0, "errors_on_a_sibling": 0}
    for q, relevant in qrels.items():
        mine = [p for d in relevant for p in docs[d]]
        has = any(int(p["siblings"]) for p in mine)
        families = {p["family"] for p in mine}
        top = (ranking.get(q) or [None])[0]
        right = top in relevant
        key = "with_sibling" if has else "without_sibling"
        out["queries_" + key] += 1
        out["hit1_" + key] += right
        if not right:
            out["errors"] += 1
            if top is not None and any(p["family"] in families for p in docs[top]):
                out["errors_on_a_sibling"] += 1
    return out


def runs():
    """One record per run: scores from our scorer on the kept predictions, MTEB's scores where there are any."""
    out = []
    top_dir = os.path.join(HERE, "results", "top10")
    for file in sorted(os.listdir(top_dir)):
        if not file.endswith(".json"):
            continue
        kept = load(os.path.join(top_dir, file))
        ours = bench.score({"retrieval": {s: kept[s] for s in bench.SUBSETS if s in kept}, "pairs": kept.get("pairs")})
        rec = {"file": file[:-5], "model": kept["model"], "ours": ours,
               "siblings": {s: siblings(s, kept[s]) for s in bench.SUBSETS if s in kept}}
        mteb_path = os.path.join(HERE, "results", "mteb", file)
        if os.path.exists(mteb_path):
            m = load(mteb_path)
            rec["parameters"], rec["embedding_size"], rec["mteb_version"] = m.get("parameters"), m.get("embedding_size"), m.get("mteb_version")
            rec["mteb"] = {}
            for row in m["tasks"]["UAEPlaceNamesRetrieval"]["scores"]["test"]:
                rec["mteb"][row["hf_subset"]] = {"ndcg_at_10": row["ndcg_at_10"]}
            row = m["tasks"]["UAEPlaceNamesPC"]["scores"]["test"][0]
            rec["mteb"]["pairs"] = {"max_ap": row["max_ap"], "cosine_ap": row.get("cosine_ap")}
        out.append(rec)
    out.sort(key=lambda r: (r["file"] == NO_MODEL, -(r["ours"]["ara-eng"]["ndcg_at_10"] + r["ours"]["eng-ara"]["ndcg_at_10"])))
    return out


def crosscheck(records):
    bad = []
    for r in records:
        for s in bench.SUBSETS:
            if "mteb" in r and abs(r["mteb"][s]["ndcg_at_10"] - r["ours"][s]["ndcg_at_10"]) > TOLERANCE:
                bad.append(f"{r['model']} {s}: MTEB {r['mteb'][s]['ndcg_at_10']:.4f}, ours {r['ours'][s]['ndcg_at_10']:.4f}")
    return bad


def size(n):
    return "" if not n else (f"{n / 1e6:.0f}M" if n < 1e9 else f"{n / 1e9:.1f}B")


def name(r):
    if r["file"] == NO_MODEL:
        return "No model: letter table and character trigrams"
    return f"[{r['model']}](https://huggingface.co/{r['model']})"


def main_table(records):
    lines = ["| Model | Size | Arabic → English nDCG@10 | English → Arabic nDCG@10 | Same place or not, AP |",
             "|---|---:|---:|---:|---:|"]
    for r in records:
        o = r["ours"]
        ap = r["mteb"]["pairs"]["max_ap"] if "mteb" in r else o["pairs"]["ap"]
        lines.append(f"| {name(r)} | {size(r.get('parameters'))} | {o['ara-eng']['ndcg_at_10']:.3f} | "
                     f"{o['eng-ara']['ndcg_at_10']:.3f} | {ap:.3f} |")
    return "\n".join(lines)


def sibling_table(records):
    lines = ["| Model | First answer right, places with a sibling | First answer right, places without | Wrong first answers that are a sibling |",
             "|---|---:|---:|---:|"]
    for r in records:
        tot = {k: sum(r["siblings"][s][k] for s in bench.SUBSETS) for k in r["siblings"]["ara-eng"]}
        a = tot["hit1_with_sibling"] / tot["queries_with_sibling"]
        b = tot["hit1_without_sibling"] / tot["queries_without_sibling"]
        c = tot["errors_on_a_sibling"] / tot["errors"] if tot["errors"] else 0.0
        lines.append(f"| {name(r)} | {a:.1%} | {b:.1%} | {c:.1%} ({tot['errors_on_a_sibling']} of {tot['errors']}) |")
    return "\n".join(lines)


def detail_table(records):
    lines = ["| Model | Direction | nDCG@10 | MRR@10 | First answer right | In the first ten |", "|---|---|---:|---:|---:|---:|"]
    for r in records:
        for s, label in (("ara-eng", "Arabic → English"), ("eng-ara", "English → Arabic")):
            o = r["ours"][s]
            lines.append(f"| {name(r)} | {label} | {o['ndcg_at_10']:.3f} | {o['mrr_at_10']:.3f} | {o['hit_at_1']:.1%} | {o['recall_at_10']:.1%} |")
    return "\n".join(lines)


def missed_by_all():
    """Queries that no embedding model answers right first, and how many of them the baseline does."""
    tops = {os.path.basename(f)[:-5]: load(f) for f in glob.glob(os.path.join(HERE, "results", "top10", "*.json"))}
    models = [m for m in tops if m != "lexical"]
    total, missed, by_baseline, all_right, rows = 0, 0, 0, 0, []
    for subset in bench.SUBSETS:
        corpus, queries, qrels = bench.retrieval(subset)
        for q in sorted(qrels):
            total += 1
            hits = sum(tops[m][subset][q][0] in qrels[q] for m in models)
            all_right += hits == len(models)
            if not hits:
                missed += 1
                ok = tops["lexical"][subset][q][0] in qrels[q]
                by_baseline += ok
                rows.append(f"| {queries[q]} | {' / '.join(corpus[d] for d in sorted(qrels[q]))} | {'yes' if ok else 'no'} |")
    return (f"{missed} of the {total:,} queries get no right first answer from any of the {len(models)} models; the baseline "
            f"without a model gets {by_baseline} of these {missed}. {all_right} queries are answered right first by every model.\n\n"
            "| Query | Right answer | Right first in the baseline |\n|---|---|---|\n" + "\n".join(rows))


def results_md(records):
    stats = load(os.path.join(HERE, "data", "stats.json"))
    versions = sorted({r["mteb_version"] for r in records if r.get("mteb_version")})
    return f"""# Results

Made by `tools/results_table.py` from the files in `results/top10/` and `results/mteb/`. Do not edit by hand.

{len(records) - 1} open embedding models and one baseline with no model, on {stats['retrieval']['ara-eng']['queries']} Arabic
queries, {stats['retrieval']['eng-ara']['queries']} English queries and {stats['pairs']['pairs']:,} labelled pairs. The models
were run through MTEB {', '.join(versions) or '(version in each file)'} with `mteb/run_local.py`, each with the prompts MTEB registers for it.

## Main table

nDCG@10 is the main score of the retrieval task, average precision the main score of the pair task.

{main_table(records)}

## Siblings

{stats['places_with_a_sibling']} of the {stats['places']} places have a sibling: a place whose name differs only by an ordinal, a number or a
direction (Al Barsha First, Al Barsha Second). Both directions together.

{sibling_table(records)}

## Names no model gets right first

{missed_by_all()}

## Every direction

{detail_table(records)}

## How the figures were checked

- The retrieval figures above are computed by `bench.py` from the ten best documents kept for every query. For the
  embedding models they are compared with MTEB's own nDCG@10 in `results/mteb/`; `tools/results_table.py --check`
  fails if any differs by more than {TOLERANCE}.
- Average precision of the pair task is MTEB's `max_ap` for the embedding models and `bench.py`'s for the baseline
  with no model.
- These scores show how these models rank and match the names in this set. They are not a ranking of the models in
  general.
"""


def summary(records):
    return json.dumps([{k: r[k] for k in ("model", "file", "parameters", "embedding_size", "ours", "mteb", "siblings") if k in r}
                       for r in records], ensure_ascii=False, indent=1) + "\n"


def main():
    records = runs()
    bad = crosscheck(records)
    files = {os.path.join("results", "RESULTS.md"): results_md(records),
             os.path.join("results", "summary.json"): summary(records)}
    readme_path = os.path.join(HERE, "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, encoding="utf-8") as f:
            readme = f.read()
        if START in readme and END in readme:
            files["README.md"] = re.sub(re.escape(START) + r".*?" + re.escape(END),
                                        lambda _: START + "\n" + main_table(records) + "\n" + END, readme, flags=re.S)
    if "--check" in sys.argv:
        for p, text in files.items():
            full = os.path.join(HERE, p)
            if not os.path.exists(full) or open(full, encoding="utf-8").read() != text:
                bad.append(f"{p} is out of date, run tools/results_table.py")
        if bad:
            sys.exit("\n".join(bad))
        print(f"{len(records)} runs: the published tables match the result files, and our scorer agrees with MTEB")
        return
    for p, text in files.items():
        with open(os.path.join(HERE, p), "w", encoding="utf-8") as f:
            f.write(text)
    print(main_table(records))
    print()
    print(sibling_table(records))
    if bad:
        sys.exit("scorers disagree:\n" + "\n".join(bad))


if __name__ == "__main__":
    main()
