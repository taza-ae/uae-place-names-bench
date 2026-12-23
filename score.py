#!/usr/bin/env python3
"""Score a predictions file against the benchmark.

    python score.py predictions.json

The file holds {"retrieval": {"ara-eng": {query id: [doc ids, best first]}, "eng-ara": {...}},
"pairs": {pair id: similarity}}. Any part may be left out. Prints nDCG@10 and the other figures as JSON.
"""
import json, sys

import bench

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.dumps(bench.score(json.load(f)), indent=2))
