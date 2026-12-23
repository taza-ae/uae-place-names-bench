#!/usr/bin/env python3
"""Read the district and sector names of Ajman from the emirate's open data portal.

Seven tables of the Department of Land and Real Estate Regulation on https://data.ajman.ae (CC BY 4.0) carry a sector
and a district in English and in Arabic on every row. Only those four name fields are read, grouped, with the number
of rows that use each combination. No value, count of deals or project name is read.

    python tools/fetch_ajman.py        # rewrites sources/ajman/name_pairs.csv and sources/ajman/FETCHED.json
"""
import csv, datetime, json, os, urllib.parse, urllib.request

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
API = "https://data.ajman.ae/api/explore/v2.1/catalog/datasets/"
TABLES = ["lands-sales", "lands-transactions", "lands-mortgage", "real-estate-units-sales",
          "real-estate-units-transactions", "real-estate-units-mortgage", "real-estate-units-registration"]
FIELDS = ["sector_english", "sector_arabic", "district_english", "district_arabic"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "uae-place-names-bench (https://github.com/taza-ae)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    rows, seen = [], {}
    for table in TABLES:
        meta = get(API + table)["metas"]["default"]
        seen[table] = {"title": meta.get("title"), "license": meta.get("license"), "publisher": meta.get("publisher"),
                       "modified": (meta.get("modified") or "")[:10], "records": meta.get("records_count")}
        offset = 0
        while True:
            q = urllib.parse.urlencode({"select": ",".join(FIELDS) + ",count(*) as n", "group_by": ",".join(FIELDS),
                                        "limit": 100, "offset": offset})
            part = get(f"{API}{table}/records?{q}")["results"]
            rows += [{"table": table, **{f: (r.get(f) or "") for f in FIELDS}, "rows": r["n"]} for r in part]
            if len(part) < 100:
                break
            offset += 100
    rows.sort(key=lambda r: (r["table"], r["district_arabic"], r["district_english"], r["sector_english"], r["sector_arabic"]))
    out = os.path.join(HERE, "sources", "ajman")
    with open(os.path.join(out, "name_pairs.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["table", *FIELDS, "rows"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    json.dump({"fetched": datetime.date.today().isoformat(), "portal": "https://data.ajman.ae", "tables": seen},
              open(os.path.join(out, "FETCHED.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(len(rows), "name combinations from", len(TABLES), "tables")


if __name__ == "__main__":
    main()
