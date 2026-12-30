"""The benchmark files follow from the sources, hold what they say, and the scorer computes what it claims."""
import csv, json, os, re, subprocess, sys, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
import bench

ARABIC = re.compile(r"[\u0600-\u06FF]")
LATIN = re.compile(r"[A-Za-z]")


def table(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Build(unittest.TestCase):
    def test_files_match_the_sources(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_shortlist_results(self):
        script = os.path.join(ROOT, "analysis", "shortlist", "reproduce.py")
        result = subprocess.run([sys.executable, script, "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_stats_match_the_files(self):
        with open(os.path.join(ROOT, "data", "stats.json"), encoding="utf-8") as f:
            stats = json.load(f)
        places, names = table("places.csv"), table("names.csv")
        self.assertEqual(stats["places"], len(places))
        self.assertEqual(stats["spellings"]["en"], sum(1 for n in names if n["lang"] == "en"))
        self.assertEqual(stats["spellings"]["ar"], sum(1 for n in names if n["lang"] == "ar"))
        for subset in bench.SUBSETS:
            corpus, queries, qrels = bench.retrieval(subset)
            self.assertEqual(stats["retrieval"][subset]["queries"], len(queries))
            self.assertEqual(stats["retrieval"][subset]["documents"], len(corpus))
        self.assertEqual(stats["pairs"]["pairs"], len(bench.pairs()))


class Tables(unittest.TestCase):
    def test_places(self):
        places = table("places.csv")
        ids = [p["place_id"] for p in places]
        self.assertEqual(len(ids), len(set(ids)))
        for p in places:
            self.assertRegex(p["place_id"], r"^(dxb|ajm|uae)-[a-z0-9-]+$")
            self.assertTrue(ARABIC.search(p["name_ar"]) and not LATIN.search(p["name_ar"]), p)
            self.assertTrue(LATIN.search(p["name_en"]) and not ARABIC.search(p["name_en"]), p)

    def test_names(self):
        places = {p["place_id"]: p for p in table("places.csv")}
        official = {}
        for n in table("names.csv"):
            self.assertIn(n["place_id"], places)
            self.assertIn(n["lang"], ("en", "ar"))
            self.assertIn(n["role"], ("official", "conventional", "romanized", "variant"))
            self.assertEqual(n["name"], " ".join(n["name"].split()))
            script = ARABIC if n["lang"] == "ar" else LATIN
            self.assertTrue(script.search(n["name"]), n)
            if n["role"] == "official":
                official[(n["place_id"], n["lang"])] = n["name"]
        for pid, p in places.items():                       # every place has exactly its two official names
            self.assertEqual(official[(pid, "en")], p["name_en"])
            self.assertEqual(official[(pid, "ar")], p["name_ar"])

    def test_no_columns_beyond_names(self):
        """Names, ids and counts of register rows only: nothing about prices, rents, buildings or coordinates."""
        self.assertEqual(list(table("places.csv")[0]), ["place_id", "emirate", "kind", "name_en", "name_ar", "family",
                                                        "siblings", "source", "source_id"])
        self.assertEqual(list(table("names.csv")[0]), ["place_id", "name", "lang", "role", "seen_in", "records"])


    def test_registers_are_named_in_words(self):
        for r in table("names.csv"):
            self.assertNotRegex(r["seen_in"], "_", r)


class HuggingFace(unittest.TestCase):
    def test_one_format_for_every_config(self):
        """The loader picks one reader for the whole repository: a CSV among JSON lines cannot be opened."""
        out = os.path.join(ROOT, "hf", "build")
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_hf.py")], check=True, capture_output=True)
        with open(os.path.join(out, "README.md"), encoding="utf-8") as f:
            card = f.read()
        paths = re.findall(r"^    path: (.+)$", card, re.M)
        self.assertEqual(len(paths), 9)
        self.assertEqual({os.path.splitext(p)[1] for p in paths}, {".jsonl"})
        for p in paths:
            with open(os.path.join(out, p), encoding="utf-8") as f:
                rows = [json.loads(line) for line in f]
            self.assertTrue(rows)
            self.assertEqual({tuple(r) for r in rows}, {tuple(rows[0])}, p)
        for name in ("places", "names"):
            with open(os.path.join(out, "data", name + ".jsonl"), encoding="utf-8") as f:
                self.assertEqual(sum(1 for _ in f), len(table(name + ".csv")))
            self.assertFalse(os.path.exists(os.path.join(out, "data", name + ".csv")))


class Benchmark(unittest.TestCase):
    def test_retrieval_is_cross_script_and_complete(self):
        for subset, q_script, d_script in (("ara-eng", ARABIC, LATIN), ("eng-ara", LATIN, ARABIC)):
            corpus, queries, qrels = bench.retrieval(subset)
            self.assertEqual(set(queries), set(qrels), subset)           # every query has an answer
            for q in queries.values():
                self.assertTrue(q_script.search(q), q)
            for d in corpus.values():
                self.assertTrue(d_script.search(d), d)
            for docs in qrels.values():
                self.assertTrue(docs <= set(corpus))
            self.assertEqual(len(set(corpus.values())), len(corpus))     # no two documents with the same text
            self.assertEqual(len(set(queries.values())), len(queries))

    def test_every_official_pair_is_judged(self):
        corpus, queries, qrels = bench.retrieval("ara-eng")
        text_to_q = {t: q for q, t in queries.items()}
        text_to_d = {t: d for d, t in corpus.items()}
        for p in table("places.csv"):
            self.assertIn(text_to_d[p["name_en"]], qrels[text_to_q[p["name_ar"]]], p["place_id"])

    def test_pairs(self):
        rows = bench.pairs()
        seen = set()
        names = table("names.csv")
        of = {}
        for n in names:
            of.setdefault((n["lang"], n["name"]), set()).add(n["place_id"])
        for r in rows:
            self.assertIn(r["label"], (0, 1))
            self.assertTrue(ARABIC.search(r["sentence1"]) and LATIN.search(r["sentence2"]))
            self.assertNotIn((r["sentence1"], r["sentence2"]), seen)
            seen.add((r["sentence1"], r["sentence2"]))
            same = bool(of[("ar", r["sentence1"])] & of[("en", r["sentence2"])])
            self.assertEqual(same, bool(r["label"]), r)                  # the label is what the tables say
        self.assertGreater(sum(r["label"] for r in rows), 500)


class Scorer(unittest.TestCase):
    def test_retrieval_metrics_by_hand(self):
        qrels = {"q1": {"a"}, "q2": {"b"}, "q3": {"c", "d"}}
        ranking = {"q1": ["a", "x"], "q2": ["x", "b"], "q3": ["c", "x", "d"]}
        s = bench.score_retrieval(ranking, qrels)
        self.assertAlmostEqual(s["hit_at_1"], 2 / 3)
        self.assertAlmostEqual(s["mrr_at_10"], (1 + 0.5 + 1) / 3)
        import math
        q3 = (1 + 1 / math.log2(4)) / (1 + 1 / math.log2(3))
        self.assertAlmostEqual(s["ndcg_at_10"], (1 + 1 / math.log2(3) + q3) / 3)
        self.assertAlmostEqual(s["recall_at_10"], 1.0)

    def test_perfect_and_empty_runs(self):
        for subset in bench.SUBSETS:
            _, _, qrels = bench.retrieval(subset)
            perfect = bench.score_retrieval({q: sorted(d) for q, d in qrels.items()}, qrels)
            self.assertAlmostEqual(perfect["ndcg_at_10"], 1.0)
            self.assertEqual(bench.score_retrieval({}, qrels)["ndcg_at_10"], 0.0)
        rows = bench.pairs()
        self.assertAlmostEqual(bench.score_pairs({r["id"]: r["label"] for r in rows}, rows)["ap"], 1.0)
        self.assertAlmostEqual(bench.score_pairs({r["id"]: r["label"] for r in rows}, rows)["best_accuracy"], 1.0)

    def test_average_precision_by_hand(self):
        rows = [{"id": "1", "label": 1}, {"id": "2", "label": 0}, {"id": "3", "label": 1}, {"id": "4", "label": 0}]
        s = bench.score_pairs({"1": 0.9, "2": 0.8, "3": 0.7, "4": 0.1}, rows)
        self.assertAlmostEqual(s["ap"], (1 / 1 + 2 / 3) / 2)
        self.assertAlmostEqual(s["best_accuracy"], 0.75)

    def test_published_lexical_baseline(self):
        sys.path.insert(0, os.path.join(ROOT, "baselines"))
        import lexical
        fresh = lexical.predict()
        with open(os.path.join(ROOT, "results", "top10", "lexical.json"), encoding="utf-8") as f:
            saved = json.load(f)
        for subset in bench.SUBSETS:
            self.assertEqual(fresh["retrieval"][subset], saved[subset], subset)
        self.assertEqual(fresh["pairs"], saved["pairs"])


if __name__ == "__main__":
    unittest.main()
