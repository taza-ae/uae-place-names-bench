# Which two names should a map show?

**Taza Research** · 30 December 2026 · UAE place names · [Results](scores.csv) · [Every Snowflake query](examples.csv) · [Reproduce](#reproduce)

Type **البراحه** into a map that displays English district names. A search model returns *Yaraah* and *Muashrah Al Bahraana*. A simple spelling rule finds *Al Baraha*, the name in the register. If the map has room for two suggestions, should it give the second slot to the spelling rule?

We tried that switch on 1,207 Arabic and English queries. Eight of ten models put a correct answer on screen more often. The model with the highest original coverage, Snowflake Arctic Embed L v2.0, **lost 21 correct results overall**. Its original two suggestions still gave the highest coverage of any method tested, 994 of 1,207 queries (82.4%).

## What changed on screen

The first suggestion stays fixed. A gain means the new pair contains a correct name that the original pair missed. A loss means replacing the second suggestion removes the only correct answer on screen.

| Query | First suggestion | Original second | Replacement | What the register says |
|---|---|---|---|---|
| البراحه | Yaraah | Muashrah Al Bahraana | **Al Baraha** | Al Baraha · gain |
| الحبية الثالثة | Al Rowaiyah Third | **Al Hebiah Third** | Al Thanyah Third | Al Hebiah Third · loss |

Both examples use Snowflake. The second query shows a risk of judging the match by the ordinal alone. All three suggestions say *Third*. Only one names the right district. The [query table](examples.csv) identifies these cases as `qar0021` and `qar0052`.

| Snowflake queries | Original pair | Mixed pair | Gains | Losses | Net |
|---|---:|---:|---:|---:|---:|
| Arabic → English (494) | 412 | 409 | 27 | 30 | −3 |
| English → Arabic (713) | 582 | 564 | 47 | 65 | −18 |
| **Both (1,207)** | **994** | **973** | **74** | **95** | **−21** |

A product team that examined only failed searches would see 74 rescues and miss all 95 losses. Keep a sample of previously successful lookups when testing a new ranking rule.

## The same change across ten models

Counts are queries with at least one correct result in two slots. Each row uses the same 1,207 queries. A spelling rule filling both slots on its own covered 577 queries.

| Model | Original pair | Mixed pair | Gained | Lost | Net |
|---|---:|---:|---:|---:|---:|
| Snowflake Arctic Embed L v2.0 | 994 | 973 | 74 | 95 | −21 |
| LaBSE | 917 | 951 | 104 | 70 | +34 |
| BGE M3 | 907 | 907 | 109 | 109 | 0 |
| Arabic English E5 Small Retrieval v2 | 880 | 909 | 96 | 67 | +29 |
| Qwen3 Embedding 0.6B | 814 | 857 | 131 | 88 | +43 |
| Multilingual E5 Large Instruct | 808 | 889 | 144 | 63 | +81 |
| Multilingual E5 Small | 794 | 825 | 124 | 93 | +31 |
| Multilingual E5 Base | 737 | 818 | 156 | 75 | +81 |
| Arabic Triplet Matryoshka V2 | 283 | 548 | 295 | 30 | +265 |
| Paraphrase Multilingual MiniLM L12 v2 | 202 | 565 | 406 | 43 | +363 |

BGE M3 illustrates how much an aggregate can hide. Coverage stayed at 907, but 218 queries changed outcome. Arabic queries gained 12 on balance and English queries lost 12. For the two largest gains in the table, the simple spelling rule alone still covered more queries than the mixed pair.

## How to read the experiment

1. Take each model's saved first two distinct results. Keep the first result fixed.
2. The spelling baseline converts Arabic letters to Latin characters using a fixed table and compares weighted character trigrams. If its first choice duplicates the model's first, keep the original pair. Otherwise use the spelling choice in slot two. The rule never consults the answer key.
3. Count the query once if either suggestion belongs to its set of accepted document IDs. Multiple answers can be valid. Pool all 494 Arabic and 713 English queries with equal weight per query. The two directions have different sample sizes.
4. Compare successes on the same query before and after the substitution. The metric measures coverage. It cannot tell us which name a person would click.

This is an exploratory reanalysis of saved rankings. No new models were trained or rerun. The [source registers](../../SOURCES.md) cover 301 Dubai areas, 74 Ajman districts and 19 other entries. The same place can appear under several spellings. Case variants count separately. These observations are correlated and do not represent traffic frequencies. Treat the counts as descriptive of this fixed benchmark. The experiment covers neither street addresses nor live search sessions. Independent Arabic language review remains open.

## Reproduce

Run from the repository root with Python 3.9 or later. Only the standard library is needed.

```sh
python3 tools/results_table.py --check
python3 analysis/shortlist/reproduce.py --check
```

The first command checks the original model scores. The second verifies [input checksums](inputs.sha256) against the [pinned snapshot](https://github.com/taza-ae/uae-place-names-bench/tree/dfc53829b68fc3db3e8a9931e373ca6d4b309a00) and rebuilds the three tables in memory. Omit `--check` on the second command to write the CSVs.

* [scores.csv](scores.csv) contains 30 rows, one per model and direction plus each pooled result. Model IDs use a double underscore in place of the repository slash.
* [decisions.csv](decisions.csv) records 12,070 paired decisions. `first` scores the first model suggestion, `lexical` scores the spelling rule's own two suggestions, `standard` and `mixed` score the two policies. `shared_first` indicates a matching top choice. All seven outcome fields are binary.
* [examples.csv](examples.csv) gives every Snowflake query, both pairs and accepted target names. The `alternative` column is the actual second suggestion under the mixed rule.

[Benchmark methodology](../../METHOD.md) · [Original model results](../../results/RESULTS.md) · [Archived dataset](https://doi.org/10.5281/zenodo.25594806) · [Reuse terms](../../LICENSE-DATA.md)

Source for reporting: Taza Research, *Which two names should a map show?*, 30 December 2026. [Taza Research](https://taza.ae/research/)
