---
license: cc-by-4.0
pretty_name: UAE place names bench
language:
- ar
- en
multilinguality: multilingual
task_categories:
- text-retrieval
- sentence-similarity
size_categories:
- 1K<n<10K
source_datasets:
- original
tags:
- mteb
- arabic
- transliteration
- toponyms
- place-names
- cross-lingual-retrieval
- entity-matching
- dubai
- ajman
- uae
{{CONFIGS}}
---

![UAE place names bench: official names in two scripts](cover.webp)

# UAE place names bench

A benchmark of one narrow skill: matching a place name written in Arabic with the same name written in English, and
back. {{places}} places of the United Arab Emirates with spellings from the listed register snapshots, as a
retrieval task in both directions and as labelled pairs. {{siblings}} of the places have a sibling: Al Barsha First,
Al Barsha Second and Al Barsha Third differ by one word, and so do البرشاء الاولى, البرشاء الثانيه and البرشاء الثالثه.

Made by [Taza](https://taza.ae/?utm_source=huggingface&utm_medium=referral&utm_campaign=uae-place-names-bench&utm_content=card), the best map of Dubai property: open, free, with AI chat. The code, the
sources and the method are on GitHub: [taza-ae/uae-place-names-bench](https://github.com/taza-ae/uae-place-names-bench).
The paper uses [dataset v1.0.2](https://doi.org/10.5281/zenodo.25599204). The [collection DOI](https://doi.org/10.5281/zenodo.25594806) covers all releases. The paper and interactive chart were added later on GitHub.

**[Working paper](https://github.com/taza-ae/uae-place-names-bench/tree/main/analysis/paper)** · [PDF](https://raw.githubusercontent.com/taza-ae/uae-place-names-bench/fcad44b930e46d4b6c04320560c1ba833e59f430/analysis/paper/taza-uae-place-names.pdf) · [Results by list length](https://github.com/taza-ae/uae-place-names-bench/blob/main/analysis/paper/capacity.csv)

[Download the offline chart](https://raw.githubusercontent.com/taza-ae/uae-place-names-bench/0137e8466fc3070a34327ac7c3e46dd0cda7e240/analysis/paper/taza-place-search.html) and open it in a browser. Try BGE-M3 with two suggestions. Both methods cover 907 queries. In the [218 cases that changed](https://github.com/taza-ae/uae-place-names-bench/blob/main/analysis/paper/taza-bge-m3-218-changes.csv), 109 queries gain a correct answer and 109 lose one.

## Load it

```python
from datasets import load_dataset

queries = load_dataset("taza-ae/uae-place-names-bench", "ara-eng-queries", split="test")
corpus = load_dataset("taza-ae/uae-place-names-bench", "ara-eng-corpus", split="test")
qrels = load_dataset("taza-ae/uae-place-names-bench", "ara-eng-qrels", split="test")
pairs = load_dataset("taza-ae/uae-place-names-bench", "pairs", split="test")
places = load_dataset("taza-ae/uae-place-names-bench", "places", split="train")
names = load_dataset("taza-ae/uae-place-names-bench", "names", split="train")
```

| Config | Rows | What it is |
|---|---:|---|
| `ara-eng-queries` | {{q_ara_eng}} | Arabic spellings: `_id`, `text` |
| `ara-eng-corpus` | {{docs}} | Official English names: `_id`, `title` (empty), `text` |
| `ara-eng-qrels` | {{q_ara_eng}} | `query-id`, `corpus-id`, `score` (always 1) |
| `eng-ara-queries` | {{q_eng_ara}} | English spellings |
| `eng-ara-corpus` | {{docs}} | Official Arabic names |
| `eng-ara-qrels` | {{q_eng_ara}} + 1 | One query has two answers |
| `pairs` | {{pairs}} | `id`, `sentence1` (Arabic), `sentence2` (English), `labels` (1 = same place, {{pairs_same}} rows), `kind` |
| `places` | {{places}} | One row per place: ids, official names, family, number of siblings, source |
| `names` | {{spellings_en}} + {{spellings_ar}} | Every spelling of every place, with its role and where it occurs |

The 1,210 spelling records give 1,207 distinct queries because some names refer to more than one place. The `train` split on the two reference tables is a storage label. They contain the names used in the test. Keep them out of model training for a blind evaluation. In `names`, a missing `records` value denotes a PCGN name with no register count.

The layout of the retrieval configs is the one [MTEB](https://github.com/embeddings-benchmark/mteb) reads. Two MTEB
task classes, `UAEPlaceNamesRetrieval` and `UAEPlaceNamesPC`, are in the GitHub repository under `mteb/`.

## Where the names come from

Every name is copied from a list a government body published as open data. Nothing comes from GeoNames, Wikidata or
OpenStreetMap.

- **Dubai, {{dubai}} areas:** the area list of the Dubai Land Department and the spellings of the same areas in open
  registers of the Land Department and Dubai Municipality, by way of
  [dubai-area-names](https://huggingface.co/datasets/taza-ae/dubai-area-names).
- **Ajman, {{ajman}} districts:** the district names of seven open land tables of the Department of Land and Real
  Estate Regulation, from the Ajman open data portal.
- **The emirates and other places, {{pcgn}}:** the UK Permanent Committee on Geographical Names' toponymic factfile
  for the United Arab Emirates, with its romanizations next to the conventional names.

## Results

nDCG@10 for retrieval, average precision for the pairs. The embedding models were run through MTEB with the prompts
MTEB registers for each.

![nDCG@10 of ten open models and a letter-table baseline in both directions](results.webp)

{{RESULTS}}

Numbered siblings turned out to be the easy part: at most 3.2% of any model's wrong first answers are a sibling of the
right place. 82 of the 1,207 queries get no right first answer from any of the ten models; a plain letter table gets 33 of them.

These scores show how these models rank and match the names in this set. They are not a ranking of the models in
general. The split by siblings and every run's kept predictions are in the GitHub repository.

## How many suggestions should a map show?

We held the list length fixed and tried a spelling match in the last slot. If that name was already among the earlier suggestions, we kept the original list. We counted a success whenever at least one accepted name appeared.

With two suggestions, Snowflake Arctic Embed L v2.0 went from 994 successful queries to 973. With three suggestions it went from 1,038 to 1,069. The extra 31 successes came from 60 newly covered queries and 29 lost matches. The same three-slot rule improved coverage for all ten models on the 1,207 recorded spellings.

![Gains and losses for two and three map suggestions](https://raw.githubusercontent.com/taza-ae/uae-place-names-bench/fcad44b930e46d4b6c04320560c1ba833e59f430/analysis/paper/last-slot.png)

This exploratory working paper uses archived rankings. The comparison measures name coverage in a fixed collection. It cannot establish how many people would select a correct result. The paper is separate from the dataset DOI. Both task definitions run locally and remain outside the official MTEB task collection.

## Limits

- Two emirates in depth: Dubai and Ajman have district-level lists; the other five are present as emirates and main
  towns only.
- Official lists only. Everyday names that no list carries are not tested.
- The Arabic has not yet had a native speaker's review. The names are copied from the lists, not written by us.
- For a large general gazetteer of Arabic place names, see
  [Bayanat-Labs/arabic-gazetteer](https://huggingface.co/datasets/Bayanat-Labs/arabic-gazetteer). This set is small
  on purpose: register spellings, and siblings one ordinal apart.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=huggingface&utm_medium=referral&utm_campaign=uae-place-names-bench&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=huggingface&utm_medium=referral&utm_campaign=uae-place-names-bench&utm_content=about)**

## Licence and credit

The grouping of spellings, the queries, judgements, pairs and documentation are by Taza, CC BY 4.0. The names stay
under their publishers' terms: the Dubai Open Data Licence (Dubai Land Department and Dubai Municipality), CC BY 4.0
(Department of Land and Real Estate Regulation, Ajman) and the Open Government Licence v3.0 (PCGN factfile:
"Contains public sector information licensed under the Open Government Licence v3.0."). None of the publishers has
reviewed or endorsed this work.

Please credit:

> Source: Taza (https://taza.ae), uae-place-names-bench, CC BY 4.0

```bibtex
@misc{taza_uae_place_names_bench,
  author       = {{Taza}},
  title        = {UAE place names bench: official place names of the United Arab Emirates in Arabic and English, as a retrieval and matching benchmark},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-place-names-bench}},
  doi          = {10.5281/zenodo.25594806},
  note         = {Source: Taza (https://taza.ae), uae-place-names-bench, CC BY 4.0}
}
```

More open data from Taza: [taza.ae/open-data](https://taza.ae/open-data/?utm_source=huggingface&utm_medium=referral&utm_campaign=uae-place-names-bench&utm_content=card-more).
