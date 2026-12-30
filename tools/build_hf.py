#!/usr/bin/env python3
"""Lay the benchmark out as a Hugging Face dataset repository, in the form MTEB loads.

    python tools/build_hf.py            # writes hf/build/

Configs: `<subset>-corpus`, `<subset>-queries`, `<subset>-qrels` for the two retrieval directions (split `test`),
`pairs` (split `test`, columns sentence1, sentence2, labels), and the two tables `places` and `names`.
The card is hf/card.md with the figures of data/stats.json and the table of tools/results_table.py filled in. Nothing is uploaded.
"""
import csv, json, os, re, shutil, sys

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(HERE, "hf", "build")
SUBSETS = ("ara-eng", "eng-ara")


def jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def write_jsonl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def link_repository_files(text):
    """Resolve documentation targets that only ship in the GitHub repository."""
    root = "https://github.com/taza-ae/uae-place-names-bench/"
    def replace(match):
        path = match.group(1)
        kind = "tree" if path.endswith("/") else "blob"
        return "](" + root + kind + "/main/" + path + ")"
    return re.sub(r"\]\((LICENSE|(?:sources|tools|analysis)/[^() ]+)\)", replace, text)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    configs = []
    for s in SUBSETS:
        base = os.path.join(HERE, "bench", "retrieval", s)
        write_jsonl(os.path.join(OUT, s, "corpus.jsonl"), jsonl(os.path.join(base, "corpus.jsonl")))
        write_jsonl(os.path.join(OUT, s, "queries.jsonl"), jsonl(os.path.join(base, "queries.jsonl")))
        with open(os.path.join(base, "qrels.tsv"), encoding="utf-8") as f:
            qrels = [{"query-id": r["query-id"], "corpus-id": r["corpus-id"], "score": int(r["score"])}
                     for r in csv.DictReader(f, delimiter="\t")]
        write_jsonl(os.path.join(OUT, s, "qrels.jsonl"), qrels)
        for part in ("corpus", "queries", "qrels"):
            configs.append((f"{s}-{part}", "test", f"{s}/{part}.jsonl"))
    pairs = [{"id": r["id"], "sentence1": r["sentence1"], "sentence2": r["sentence2"], "labels": r["label"], "kind": r["kind"]}
             for r in jsonl(os.path.join(HERE, "bench", "pairs", "test.jsonl"))]
    write_jsonl(os.path.join(OUT, "pairs", "test.jsonl"), pairs)
    configs.append(("pairs", "test", "pairs/test.jsonl"))
    for name, numbers in (("places", ("siblings",)), ("names", ("records",))):
        # JSON lines like every other config: the loader takes one format for the whole repository, and with CSV here
        # it read these two tables as JSON and failed
        with open(os.path.join(HERE, "data", f"{name}.csv"), encoding="utf-8", newline="") as f:
            rows = [{k: (int(v) if v else None) if k in numbers else v for k, v in r.items()} for r in csv.DictReader(f)]
        write_jsonl(os.path.join(OUT, "data", f"{name}.jsonl"), rows)
        configs.append((name, "train", f"data/{name}.jsonl"))
    for f in ("LICENSE-DATA.md", "NOTICE", "CITATION.cff", "SOURCES.md", "DATA-DICTIONARY.md", "CHANGELOG.md", "llms.txt"):
        if os.path.exists(os.path.join(HERE, f)):
            src, dst = os.path.join(HERE, f), os.path.join(OUT, f)
            if f.endswith(".md"):
                with open(src, encoding="utf-8") as source:
                    text = link_repository_files(source.read())
                with open(dst, "w", encoding="utf-8", newline="") as target:
                    target.write(text)
            else:
                shutil.copy(src, dst)
    for f in ("cover.webp", "results.webp"):
        shutil.copy(os.path.join(HERE, "img", f), os.path.join(OUT, f))

    stats = json.load(open(os.path.join(HERE, "data", "stats.json"), encoding="utf-8"))
    card = open(os.path.join(HERE, "hf", "card.md"), encoding="utf-8").read()
    yaml = ["configs:"]
    for name, split, path in configs:
        yaml += [f"- config_name: {name}", "  data_files:", f"  - split: {split}", f"    path: {path}"]
    card = card.replace("{{CONFIGS}}", "\n".join(yaml))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import results_table
    results = results_table.main_table(results_table.runs())
    card = card.replace("{{RESULTS}}", results)
    with open(os.path.join(HERE, "CITATION.cff"), encoding="utf-8") as f:
        version = re.search(r'^version: "(.+)"', f.read(), re.M).group(1)
    flat = {"version": version, "places": stats["places"], "dubai": stats["places_by_source"]["dubai-area-names"],
            "ajman": stats["places_by_source"]["ajman-open-data"], "pcgn": stats["places_by_source"]["pcgn-factfile"],
            "spellings_en": stats["spellings"]["en"], "spellings_ar": stats["spellings"]["ar"],
            "siblings": stats["places_with_a_sibling"], "q_ara_eng": stats["retrieval"]["ara-eng"]["queries"],
            "q_eng_ara": stats["retrieval"]["eng-ara"]["queries"], "docs": stats["retrieval"]["ara-eng"]["documents"],
            "pairs": stats["pairs"]["pairs"], "pairs_same": stats["pairs"]["same_place"]}
    for k, v in flat.items():
        card = card.replace("{{" + k + "}}", f"{v:,}" if isinstance(v, int) else str(v))
    left = re.findall(r"\{\{(?:[a-z_]+|[A-Z_]+)\}\}", card)      # {{Taza}} in the BibTeX entry is not a field
    if left:
        raise SystemExit(f"card has unfilled fields: {left}")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write(card)
    print("hf/build:", len(configs), "configs")


if __name__ == "__main__":
    main()
