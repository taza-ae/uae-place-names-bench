#!/usr/bin/env python3
"""Build the tables and the benchmark files from sources/.

    python tools/build.py            # rewrites data/ and bench/
    python tools/build.py --check    # builds in memory and fails if data/ or bench/ differ

Standard library only. Everything is sorted, so two runs give the same bytes.
"""
import csv, io, json, os, re, sys, unicodedata
from collections import Counter, defaultdict

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src = lambda *p: os.path.join(HERE, "sources", *p)
AREA_NAMES_RELEASE = "v1.1.1"

ARABIC = re.compile(r"[\u0600-\u06FF]")
LATIN = re.compile(r"[A-Za-z]")


def squeeze(s):
    """A name as written, with outer spaces removed and inner runs of spaces made one."""
    return re.sub(r"\s+", " ", (s or "")).strip()


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def slugify(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def fold_en(s):
    """Lower case, accents and marks removed, letters and digits only. For similarity and families, not for output."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def fold_ar(s):
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    s = re.sub("[أإآٱ]", "ا", s).replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"\s+", " ", s).strip()


# ---------- places and names ----------

# The registers in words a reader of data/names.csv knows from SOURCES.md, in place of the table names of the portals.
REGISTERS = {
    "lkp_areas": "Dubai Land Department area list",
    "land_registry": "Dubai Land Department land register",
    "buildings": "Dubai Land Department buildings",
    "units": "Dubai Land Department units",
    "projects": "Dubai Land Department projects",
    "transactions": "Dubai Land Department transactions",
    "valuation": "Dubai Land Department valuations",
    "rent_contracts": "Dubai Land Department rent contracts",
    "dm_buildings": "Dubai Municipality buildings",
    "dm_communities": "Dubai Municipality communities",
    "ajman_land_tables": "Ajman land tables",
}


def in_words(register):
    if register.startswith("pcgn_factfile:"):
        return "PCGN factfile, " + register.split(":")[1].replace("_", " ")
    return REGISTERS[register]

def dubai(places, names):
    """Areas of the Dubai Land Department list with every spelling the open registers use (dubai-area-names)."""
    areas = read(src("dubai-area-names", "areas.csv"))
    official = {}
    for a in areas:
        pid = "dxb-" + a["slug"]
        official[a["slug"]] = (squeeze(a["name_en"]), squeeze(a["name_ar"]))
        places.append({"place_id": pid, "emirate": "Dubai", "kind": "area", "name_en": squeeze(a["name_en"]),
                       "name_ar": squeeze(a["name_ar"]), "source": "dubai-area-names",
                       "source_id": "dld_area_id=" + a["dld_area_id"]})
    grouped = defaultdict(lambda: defaultdict(lambda: [0, set()]))
    for v in read(src("dubai-area-names", "variants.csv")):
        if v["kind"] != "area":
            continue
        name = squeeze(v["variant"])
        cell = grouped[(v["slug"], v["lang"])][name]
        cell[0] += int(v["records"] or 0)
        cell[1].add("pcgn_factfile:" + v["field"] if v["register"] == "pcgn_factfile" else v["register"])
    for (slug, lang), spellings in grouped.items():
        en, ar = official[slug]
        for name, (records, registers) in spellings.items():
            if name == (en if lang == "en" else ar):
                role = "official"
            elif registers == {"pcgn_factfile:recommended_name"}:
                role = "romanized"
            elif registers == {"pcgn_factfile:conventional_name"}:
                role = "conventional"
            else:
                role = "variant"
            names.append({"place_id": "dxb-" + slug, "name": name, "lang": lang, "role": role,
                          "seen_in": "; ".join(sorted(map(in_words, registers))), "records": records or ""})


def ajman(places, names):
    """Districts of Ajman, from the name fields of the emirate's open land tables.

    The sector names of the same tables are left out: most are words for a direction (East, Mid, Northern), written
    in two ways in two families of tables, and not names of places.
    """
    rows = read(src("ajman", "name_pairs.csv"))
    for level in ("district",):
        pair = Counter()
        for r in rows:
            en, ar = squeeze(r[level + "_english"]), squeeze(r[level + "_arabic"])
            if en and ar and LATIN.search(en) and not ARABIC.search(en) and ARABIC.search(ar) and not LATIN.search(ar):
                pair[(en, ar)] += int(r["rows"])
        by_ar = Counter()
        for (en, ar), n in pair.items():
            by_ar[ar] += n
        # a pairing used on one row, or on under 5% of the rows of its Arabic name, is taken as a slip of the register
        kept = {k: n for k, n in pair.items() if n >= 2 and n >= 0.05 * by_ar[k[1]]}
        parent = {}

        def find(x):
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for en, ar in kept:
            parent[find(("en", en))] = find(("ar", ar))
        groups = defaultdict(lambda: {"en": Counter(), "ar": Counter()})
        for (en, ar), n in kept.items():
            g = groups[find(("en", en))]
            g["en"][en] += n
            g["ar"][ar] += n
        for g in groups.values():
            digits = {tuple(re.findall(r"\d+", s)) for s in list(g["en"]) + list(g["ar"])}
            if len(digits) > 1:
                sys.exit(f"Ajman {level}: spellings with different numbers fell into one place: {dict(g['en'])} {dict(g['ar'])}")
            top = lambda c: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            en, ar = top(g["en"]), top(g["ar"])
            pid = "ajm-" + slugify(en)
            places.append({"place_id": pid, "emirate": "Ajman", "kind": level, "name_en": en, "name_ar": ar,
                           "source": "ajman-open-data", "source_id": ""})
            for lang, official in (("en", en), ("ar", ar)):
                for name, n in g[lang].items():
                    names.append({"place_id": pid, "name": name, "lang": lang,
                                  "role": "official" if name == official else "variant",
                                  "seen_in": in_words("ajman_land_tables"), "records": n})


def pcgn(places, names):
    """The seven emirates and other places of the PCGN factfile."""
    for r in read(src("pcgn", "places.csv")):
        pid = "uae-" + r["pcgn_id"]
        en = r["conventional_name"] or r["recommended_name"]
        places.append({"place_id": pid, "emirate": "", "kind": r["feature_type"].replace(" ", "_"), "name_en": en,
                       "name_ar": r["name_in_native_script"], "source": "pcgn-factfile",
                       "source_id": r["iso_3166_2"]})
        seen = set()

        def add(name, lang, role, field):
            name = squeeze(name)
            if name and (name, lang) not in seen:
                seen.add((name, lang))
                names.append({"place_id": pid, "name": name, "lang": lang, "role": role,
                              "seen_in": in_words("pcgn_factfile:" + field), "records": ""})

        add(en, "en", "official", "conventional_name" if r["conventional_name"] else "recommended_name")
        add(r["recommended_name"], "en", "romanized", "recommended_name")
        for v in r["variant_names"].split(";"):
            add(v, "en", "variant", "variant_names")
        add(r["name_in_native_script"], "ar", "official", "name_in_native_script")


# ---------- benchmark files ----------

def trigrams(s):
    s = f"  {s} "
    return {s[i:i + 3] for i in range(len(s) - 2)}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


ORDINALS = ("first second third fourth fifth sixth seventh eighth ninth tenth north south east west northern southern "
            "eastern western new old").split()


def family(name_en):
    """The name without its number, ordinal or direction: Al Barsha South Fourth and Al Barsha First share a family."""
    words = [w for w in fold_en(name_en).split() if w not in ORDINALS and not w.isdigit()]
    return " ".join(words) or fold_en(name_en)


def retrieval(places, names, q_lang, d_lang):
    """Queries: every distinct spelling in q_lang. Documents: every distinct official name in d_lang."""
    doc_field = "name_" + d_lang
    docs = defaultdict(set)
    for p in places:
        docs[p[doc_field]].add(p["place_id"])
    doc_ids = {text: f"{d_lang}{i:04d}" for i, text in enumerate(sorted(docs), 1)}
    place_docs = defaultdict(set)
    for text, pids in docs.items():
        for pid in pids:
            place_docs[pid].add(doc_ids[text])
    queries = defaultdict(set)
    for n in names:
        if n["lang"] == q_lang:
            queries[n["name"]].add(n["place_id"])
    q_ids = {text: f"q{q_lang}{i:04d}" for i, text in enumerate(sorted(queries), 1)}
    corpus = [{"_id": doc_ids[t], "title": "", "text": t} for t in sorted(docs)]
    qs = [{"_id": q_ids[t], "text": t} for t in sorted(queries)]
    qrels = sorted((q_ids[t], d, 1) for t, pids in queries.items() for d in sorted({d for p in pids for d in place_docs[p]}))
    return corpus, qs, qrels


def pairs(places, names):
    """Arabic and English spellings, labelled 1 when they name the same place.

    Every positive gets two hard negatives where they exist: the Arabic spelling with the official English name of
    the most similar other place, and the English spelling with the official Arabic name of the most similar other place.
    """
    by_place = defaultdict(lambda: {"en": [], "ar": []})
    owners = defaultdict(set)
    for n in names:
        by_place[n["place_id"]][n["lang"]].append(n["name"])
        owners[(n["lang"], n["name"])].add(n["place_id"])
    tri_en = {p["place_id"]: trigrams(fold_en(p["name_en"])) for p in places}
    tri_ar = {p["place_id"]: trigrams(fold_ar(p["name_ar"])) for p in places}
    official = {p["place_id"]: p for p in places}
    strings = {pid: {("en", s) for s in v["en"]} | {("ar", s) for s in v["ar"]} for pid, v in by_place.items()}

    def nearest(pid, tri):
        best = None
        for other in sorted(tri):
            if other == pid or strings[other] & strings[pid]:
                continue
            # a place whose official name is also a spelling of pid would make a false negative
            if owners[("en", official[other]["name_en"])] & {pid} or owners[("ar", official[other]["name_ar"])] & {pid}:
                continue
            score = jaccard(tri[pid], tri[other])
            if best is None or score > best[0]:
                best = (score, other)
        return best[1] if best else None

    out, seen = [], set()

    def add(ar, en, label, kind):
        if (ar, en) not in seen:
            seen.add((ar, en))
            out.append({"sentence1": ar, "sentence2": en, "label": label, "kind": kind})

    positives = []
    for pid in sorted(by_place):
        if len(owners[("en", official[pid]["name_en"])]) > 1 or len(owners[("ar", official[pid]["name_ar"])]) > 1:
            continue                                         # a name shared by two places cannot be labelled
        folded = {}
        for en in sorted(by_place[pid]["en"]):               # one English spelling per case-insensitive form
            folded.setdefault(en.casefold(), en)
        for ar in sorted(by_place[pid]["ar"]):
            for en in folded.values():
                if len(owners[("ar", ar)]) == 1 and len(owners[("en", en)]) == 1:
                    positives.append((pid, ar, en))
    for pid, ar, en in positives:
        add(ar, en, 1, "same_place")
    truth = {(ar, en) for _, ar, en in positives}
    for pid, ar, en in positives:
        q = nearest(pid, tri_en)
        if q and (ar, official[q]["name_en"]) not in truth:
            add(ar, official[q]["name_en"], 0, "nearest_english")
        r = nearest(pid, tri_ar)
        if r and (official[r]["name_ar"], en) not in truth:
            add(official[r]["name_ar"], en, 0, "nearest_arabic")
    out.sort(key=lambda r: (r["sentence1"], r["sentence2"]))
    for i, r in enumerate(out, 1):
        r["id"] = f"p{i:05d}"
    return [{"id": r["id"], "sentence1": r["sentence1"], "sentence2": r["sentence2"], "label": r["label"], "kind": r["kind"]} for r in out]


# ---------- output ----------

def to_csv(rows, fields):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def to_jsonl(rows):
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def build():
    places, names = [], []
    dubai(places, names)
    ajman(places, names)
    pcgn(places, names)
    places.sort(key=lambda p: p["place_id"])
    names.sort(key=lambda n: (n["place_id"], n["lang"], n["role"] != "official", n["name"]))
    ids = [p["place_id"] for p in places]
    if len(ids) != len(set(ids)):
        sys.exit("place ids are not unique: " + str([i for i, c in Counter(ids).items() if c > 1]))
    for p in places:
        if not (p["name_en"] and p["name_ar"] and ARABIC.search(p["name_ar"]) and not ARABIC.search(p["name_en"])):
            sys.exit(f"bad official names: {p}")
    fam = Counter(family(p["name_en"]) for p in places)
    for p in places:
        p["family"] = family(p["name_en"])
        p["siblings"] = fam[p["family"]] - 1

    files = {
        "data/places.csv": to_csv(places, ["place_id", "emirate", "kind", "name_en", "name_ar", "family", "siblings", "source", "source_id"]),
        "data/names.csv": to_csv(names, ["place_id", "name", "lang", "role", "seen_in", "records"]),
    }
    stats = {"places": len(places), "places_by_source": dict(sorted(Counter(p["source"] for p in places).items())),
             "places_by_kind": dict(sorted(Counter(p["kind"] for p in places).items())),
             "spellings": {"en": len({(n["place_id"], n["name"]) for n in names if n["lang"] == "en"}),
                           "ar": len({(n["place_id"], n["name"]) for n in names if n["lang"] == "ar"})},
             "places_with_a_sibling": sum(1 for p in places if p["siblings"]),
             "dubai_area_names_release": AREA_NAMES_RELEASE, "retrieval": {}}
    for q_lang, d_lang, subset in (("ar", "en", "ara-eng"), ("en", "ar", "eng-ara")):
        corpus, qs, qrels = retrieval(places, names, q_lang, d_lang)
        files[f"bench/retrieval/{subset}/corpus.jsonl"] = to_jsonl(corpus)
        files[f"bench/retrieval/{subset}/queries.jsonl"] = to_jsonl(qs)
        files[f"bench/retrieval/{subset}/qrels.tsv"] = "query-id\tcorpus-id\tscore\n" + "".join(f"{q}\t{d}\t{s}\n" for q, d, s in qrels)
        stats["retrieval"][subset] = {"queries": len(qs), "documents": len(corpus), "judgements": len(qrels),
                                      "queries_with_two_or_more_answers": sum(1 for c in Counter(q for q, _, _ in qrels).values() if c > 1)}
    pr = pairs(places, names)
    files["bench/pairs/test.jsonl"] = to_jsonl(pr)
    stats["pairs"] = {"pairs": len(pr), "same_place": sum(r["label"] for r in pr),
                      "by_kind": dict(sorted(Counter(r["kind"] for r in pr).items()))}
    files["data/stats.json"] = json.dumps(stats, ensure_ascii=False, indent=2) + "\n"
    return files, stats


def main():
    files, stats = build()
    if "--check" in sys.argv:
        bad = [p for p, text in files.items()
               if not os.path.exists(os.path.join(HERE, p)) or open(os.path.join(HERE, p), encoding="utf-8").read() != text]
        if bad:
            sys.exit("out of date, run tools/build.py: " + ", ".join(bad))
        print("data/ and bench/ match the sources")
        return
    for p, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(HERE, p)), exist_ok=True)
        with open(os.path.join(HERE, p), "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
