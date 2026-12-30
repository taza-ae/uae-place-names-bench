"""Check the working paper against archived ranking files and query IDs."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "analysis/paper"


class Paper(unittest.TestCase):
    def test_offline_explorer(self):
        subprocess.run([sys.executable, str(HERE / "explorer.py"), "--check"], check=True)

    def test_published_tables(self):
        subprocess.run([sys.executable, str(HERE / "sensitivity.py"), "--check"], check=True)

    def test_capacity_from_ranks(self):
        # Independent check using the first relevant rank, with no list construction.
        with (HERE / "capacity.csv").open(encoding="utf-8") as f:
            summary = list(csv.DictReader(f))
        self.assertEqual(len(summary), 90)
        folder = ROOT / "results/top10"
        letters = json.loads((folder / "lexical.json").read_text(encoding="utf-8"))
        for name in sorted({row["model"] for row in summary}):
            runs = json.loads((folder / (name + ".json")).read_text(encoding="utf-8"))
            ranks = []
            for direction in ["ara-eng", "eng-ara"]:
                gold = {}
                with (ROOT / "bench/retrieval" / direction / "qrels.tsv").open() as f:
                    for row in csv.DictReader(f, delimiter="\t"):
                        if int(row["score"]) > 0:
                            gold.setdefault(row["query-id"], set()).add(row["corpus-id"])
                for q, valid in gold.items():
                    sequence = runs[direction][q]
                    lex = letters[direction][q]
                    rank = min([sequence.index(d) + 1 for d in valid if d in sequence] or [11])
                    lex_rank = min([lex.index(d) + 1 for d in valid if d in lex] or [11])
                    position = sequence.index(lex[0]) + 1 if lex[0] in sequence else 11
                    ranks.append((rank, lex_rank, position))
            self.assertEqual(len(ranks), 1207)
            for row in (row for row in summary if row["model"] == name):
                k = int(row["slots"])
                before = sum(rank <= k for rank, _, _ in ranks)
                rescued = sum(rank > k and lex == 1 for rank, lex, _ in ranks)
                lost = sum(rank == k and lex != 1 and pos > k for rank, lex, pos in ranks)
                self.assertEqual(before, int(row["original"]))
                self.assertEqual(sum(lex <= k for _, lex, _ in ranks), int(row["letters"]))
                self.assertEqual(rescued, int(row["gain"]))
                self.assertEqual(lost, int(row["loss"]))
                self.assertEqual(before + rescued - lost, int(row["mixed"]))

    def test_editorial_figure(self):
        sys.path.insert(0, str(HERE))
        try:
            import figure
            self.assertEqual(figure.generate(), (HERE / "last-slot.svg").read_text(encoding="utf-8"))
        finally:
            sys.path.pop(0)


if __name__ == "__main__":
    unittest.main()
