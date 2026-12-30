"""Cross-check the editorial download against the full per-query outcome table."""
from collections import Counter
import csv
from pathlib import Path
import subprocess
import sys
import unittest

FOLDER = Path(__file__).resolve().parents[1] / "analysis/paper"


class ChangedQueries(unittest.TestCase):
    def test_export(self):
        subprocess.run([sys.executable, str(FOLDER / "changes.py"), "--check"], check=True)
        with (FOLDER / "query_outcomes.csv").open(encoding="utf-8") as f:
            expected = {(r["direction"], r["query"]): int(r["hybrid_2"]) - int(r["model_2"])
                        for r in csv.DictReader(f)
                        if r["model"] == "BAAI__bge-m3" and r["model_2"] != r["hybrid_2"]}
        with (FOLDER / "taza-bge-m3-218-changes.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 218)
        actual = {(r["direction"], r["query_id"]): int(r["change"]) for r in rows}
        self.assertEqual(actual, expected)
        self.assertEqual(Counter((d, flip) for (d, q), flip in actual.items()),
                         {("ara-eng", 1): 49, ("ara-eng", -1): 37,
                          ("eng-ara", 1): 60, ("eng-ara", -1): 72})
