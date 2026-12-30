# Data dictionary

Paths below refer to [the GitHub repository](https://github.com/taza-ae/uae-place-names-bench). The [Hugging Face edition](https://huggingface.co/datasets/taza-ae/uae-place-names-bench) has nine JSON Lines configurations.

| GitHub | Hugging Face | Split and field differences |
|---|---|---|
| `bench/retrieval/<direction>/` | `<direction>/` | `test` for all six. Relevance judgements are in `qrels.jsonl` with integer scores. |
| `bench/pairs/test.jsonl` | `pairs/test.jsonl` | `test`. The integer field `label` is named `labels`. |
| `data/places.csv` and `data/names.csv` | `data/places.jsonl` and `data/names.jsonl` | `train` denotes reference tables that overlap the test set. The fields `siblings` and `records` are integers. Empty counts become JSON null. |

All files are UTF-8. CSV files have a header row and Unix line ends. Empty means "not given".

## `bench/retrieval/<direction>/`: the retrieval task

Two directions: `ara-eng` (the query is an Arabic spelling, the documents are English names) and `eng-ara` (the query
is an English spelling, the documents are Arabic names). The layout is the one BEIR and MTEB read.

**`corpus.jsonl`**: one document per line.

| Field | Meaning |
|---|---|
| `_id` | Document id, `en0001`… or `ar0001`… |
| `title` | Always empty |
| `text` | The official name of a place in the document language, as its source writes it |

**`queries.jsonl`**: one query per line.

| Field | Meaning |
|---|---|
| `_id` | Query id, `qar0001`… or `qen0001`… |
| `text` | One spelling of a place in the query language, as a register writes it |

**`qrels.tsv`**: the relevance judgements, tab-separated, with a header.

| Column | Meaning |
|---|---|
| `query-id` | A query id |
| `corpus-id` | The document that names the same place |
| `score` | Always 1 |

A document that is not listed for a query is not relevant to it. One English query (`Yas Island`) has two answers:
it is the conventional name of Yās and, in the PCGN factfile, also a variant name of Sīr Banī Yās.

## `bench/pairs/test.jsonl`: the pair task

| Field | Meaning |
|---|---|
| `id` | Pair id, `p00001`… |
| `sentence1` | An Arabic spelling |
| `sentence2` | An English spelling |
| `label` | 1 if both name the same place, 0 if not |
| `kind` | `same_place`; `nearest_english`: the Arabic spelling with the official English name of the most similar other place; `nearest_arabic`: the official Arabic name of the most similar other place with the English spelling |

In the Hugging Face edition the label column is called `labels`, the name MTEB's pair task reads.

## `data/places.csv`: one row per place

| Column | Meaning |
|---|---|
| `place_id` | Our id. `dxb-` Dubai area, `ajm-` Ajman district, `uae-` a place of the PCGN factfile |
| `emirate` | `Dubai` or `Ajman`; empty for the PCGN places, which are emirates or lie in several |
| `kind` | `area`, `district`, `emirate`, `populated_place` or `island` |
| `name_en` | The official English name: the Land Department's for Dubai, the most used spelling of the land tables for Ajman, the conventional name (or the romanization where there is none) for PCGN |
| `name_ar` | The official Arabic name, chosen the same way |
| `family` | The English name in lower case without ordinals, numbers and direction words |
| `siblings` | How many other places share the family |
| `source` | `dubai-area-names`, `ajman-open-data` or `pcgn-factfile` |
| `source_id` | The publisher's id where there is one: `dld_area_id=…` for Dubai, the ISO 3166-2 code for an emirate |

## `data/names.csv`: one row per spelling of a place

| Column | Meaning |
|---|---|
| `place_id` | The place |
| `name` | The spelling as written, with outer spaces removed |
| `lang` | `en` (Latin script) or `ar` (Arabic script) |
| `role` | `official`: the name in `places.csv`; `variant`: another spelling in the registers; `romanized`: the BGN/PCGN romanization; `conventional`: the PCGN conventional English name |
| `seen_in` | Where the spelling occurs, separated by semicolons, in the words of [SOURCES.md](SOURCES.md): an open register of the Dubai Land Department or Dubai Municipality, `Ajman land tables`, or `PCGN factfile` with the field |
| `records` | Rows of those registers that use the spelling; empty for PCGN |

## `data/stats.json`

The counts quoted in the README and the dataset card, written by `tools/build.py`.

## `results/`

| File | Meaning |
|---|---|
| `top10/<run>.json` | For one run: `model`, then for each direction the ten best document ids per query, best first, and under `pairs` one similarity per pair id |
| `mteb/<model>.json` | MTEB's own output for an embedding model: every metric of both tasks, the model revision, the MTEB version and the run time in seconds |
| `summary.json` | Every run scored again by `bench.py`, with the sibling counts |
| `RESULTS.md` | The tables, made by `tools/results_table.py` |

## `sources/`

The lists the build reads, unchanged or reduced to names and counts. See [SOURCES.md](SOURCES.md).

| File | Columns |
|---|---|
| `dubai-area-names/areas.csv`, `variants.csv` | As documented in [dubai-area-names](https://github.com/taza-ae/dubai-area-names/blob/main/DATA-DICTIONARY.md) |
| `ajman/name_pairs.csv` | `table`, `sector_english`, `sector_arabic`, `district_english`, `district_arabic`, `rows`: how many rows of a table carry that combination of names |
| `pcgn/places.csv` | `pcgn_id`, `feature_type`, `recommended_name`, `conventional_name`, `name_in_native_script`, `variant_names` (separated by semicolons), `iso_3166_2` |
