#!/usr/bin/env python3
"""Run the two tasks through MTEB on the local copy of the dataset (hf/build), with no upload.

    python tools/build_hf.py
    python mteb/run_local.py intfloat/multilingual-e5-small [more model names]

For each model it writes
    results/mteb/<model>.json     MTEB's own scores for each task and subset
    results/top10/<model>.json    the ten best documents for every query and the cosine score of every pair,
                                  so that score.py and tools/results_table.py can score the run again without the model

A model whose two files exist is skipped; --again runs it anyway. Needs: pip install mteb sentence-transformers
"""
import json, os, sys, tempfile, time, traceback
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOCAL = os.path.join(ROOT, "hf", "build")
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def local(task_cls):
    task = task_cls()
    data = dict(task.metadata.dataset)
    data["path"], data["revision"] = LOCAL, None
    task.metadata = task.metadata.model_copy(update={"dataset": data})
    task.load_data()                        # read the local files now; MTEB then finds the data loaded
    data = dict(data)
    data["revision"] = "local"              # a result needs a revision string
    task.metadata = task.metadata.model_copy(update={"dataset": data})
    return task


def top10(pred_dir, pair_ids):
    """Read MTEB's prediction files and keep what a second scoring needs."""
    out = {}
    for path in Path(pred_dir).rglob("*_predictions.json"):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if path.name.startswith("UAEPlaceNamesRetrieval"):
            for subset in ("ara-eng", "eng-ara"):
                run = data[subset]["test"]
                out[subset] = {q: [d for d, _ in sorted(docs.items(), key=lambda kv: (-kv[1], kv[0]))[:10]]
                               for q, docs in sorted(run.items())}
        elif path.name.startswith("UAEPlaceNamesPC"):
            block = next(v for k, v in data.items() if k != "mteb_model_meta")["test"]
            scores = block["cosine_scores"] if isinstance(block, dict) else block
            if len(scores) != len(pair_ids):
                raise ValueError(f"{len(scores)} pair scores for {len(pair_ids)} pairs")
            out["pairs"] = {i: round(float(s), 5) for i, s in zip(pair_ids, scores)}
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    again = "--again" in sys.argv
    log("loading mteb")
    import mteb
    import bench
    from uae_place_names_pair_classification import UAEPlaceNamesPC
    from uae_place_names_retrieval import UAEPlaceNamesRetrieval
    log("mteb", mteb.__version__)

    pair_ids = [p["id"] for p in bench.pairs()]
    for sub in ("mteb", "top10"):
        os.makedirs(os.path.join(ROOT, "results", sub), exist_ok=True)
    for name in args:
        file = name.replace("/", "__") + ".json"
        p_scores = os.path.join(ROOT, "results", "mteb", file)
        p_top = os.path.join(ROOT, "results", "top10", file)
        if os.path.exists(p_scores) and os.path.exists(p_top) and not again:
            log(name, "already done")
            continue
        started = time.time()
        try:
            log(name, "loading")
            model = mteb.get_model(name)
            meta = model.mteb_model_meta
            log(name, "evaluating")
            pred_dir = os.path.join(os.environ.get("PREDICTIONS") or tempfile.mkdtemp(), name.replace("/", "__"))
            result = mteb.evaluate(model, [local(UAEPlaceNamesRetrieval), local(UAEPlaceNamesPC)], cache=None,
                                   overwrite_strategy="always", prediction_folder=Path(pred_dir),
                                   show_progress_bar=False)
            try:
                with open(os.path.join(pred_dir, "result.json"), "w", encoding="utf-8") as f:
                    json.dump([tr.to_dict() for tr in result.task_results], f, default=str)
            except Exception:
                traceback.print_exc()
            kept = top10(pred_dir, pair_ids)
            out = {"model": name, "revision": meta.revision, "parameters": meta.n_parameters,
                   "embedding_size": meta.embed_dim, "mteb_version": mteb.__version__, "tasks": {}}
            for tr in result.task_results:
                out["tasks"][tr.task_name] = {"main_score": tr.get_score(), "scores": tr.scores}
            out["seconds"] = round(time.time() - started, 1)
            with open(p_scores, "w", encoding="utf-8") as f:
                json.dump(out, f, indent=1, default=str, ensure_ascii=False)
                f.write("\n")
            with open(p_top, "w", encoding="utf-8") as f:
                json.dump({"model": name, **kept}, f, ensure_ascii=False, separators=(",", ":"))
                f.write("\n")
            log(name, {k: round(v["main_score"], 4) for k, v in out["tasks"].items()}, f"{out['seconds']} s",
                "kept:", sorted(kept))
            del model
        except Exception:
            log(name, "FAILED")
            traceback.print_exc()
            sys.stdout.flush()
    log("done")


if __name__ == "__main__":
    main()
