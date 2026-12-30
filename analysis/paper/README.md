# When a spelling match helps

**Arabic-English place retrieval in the UAE**<br>
Taza Research · Working paper 1.0 · 30 December 2026 · No external peer review

[Read the seven-page paper](taza-uae-place-names.pdf) · [Download the chart](last-slot.png) · [Edit the vector graphic](last-slot.svg) · [Get the counts](capacity.csv)

A map with two suggestions and a map with three suggestions can call for different search rules. We tested a small change on 1,207 recorded spellings. Keep every result except the last. Give that slot to the best spelling match if it adds a new name. Otherwise keep the original list.

![On 1,207 UAE place-name queries, a spelling match in the last slot cost Snowflake 21 successes at two slots and added 31 at three.](last-slot.png)

For Snowflake Arctic Embed L v2.0, a two-name list lost 95 matches and rescued 74. With three names, 29 matches disappeared and 60 appeared. Both policies always return the same number of names at a given cutoff.

The [two-slot study](../shortlist/) led us to test every cutoff from 2 to 10. With three slots all ten models improved their coverage on this collection. They also improved at cutoffs 4 through 10. Those comparisons reuse the same queries, so they share evidence. A searcher's ability to find the intended district on a live map remains an open question.

## Try the search rules

[Download the interactive chart](https://raw.githubusercontent.com/taza-ae/uae-place-names-bench/main/analysis/paper/taza-place-search.html) and open the saved HTML file in a browser. It works offline. Choose any of the ten models, a list length and a query language. The examples show the original last name and the proposed replacement. The data and chart can be used under the terms below.

**Try BGE-M3 with two suggestions.** The overall count stays at 907, yet the change adds 12 successful queries on balance for Arabic inputs and costs 12 for English inputs. With three suggestions, the same rule gains 30 and 25 respectively. These counts give each recorded spelling one vote. They do not represent the traffic mix of a live map.

Run `python analysis/paper/explorer.py --check` from the repository root to verify the chart against the saved rankings and published totals. Omit `--check` to rebuild it from `explorer.tpl`.

### The 218 searches behind an unchanged score

[Download the 218 cases (CSV)](taza-bge-m3-218-changes.csv) · [Check the underlying names and credits](../../LICENSE-DATA.md)

For البراحة, the second suggestion changed from *Bahya* to *Al Baraha*. For البرشاء الثانية, *Al Barsha Second* gave way to *Al Thanyah First*. The first change brought in the right place. The second removed it.

| Query language | Queries | Correct before | Correct after | Gained | Lost |
|---|---:|---:|---:|---:|---:|
| Arabic | 494 | 376 | 388 | 49 | 37 |
| English | 713 | 531 | 519 | 60 | 72 |
| Both | 1,207 | 907 | 907 | 109 | 109 |

Each row in the download shows the first suggestion, the two alternatives for the second spot and the change in coverage (+1 or −1). The other 989 spellings kept their success status, though the suggestions themselves could change. The exact balance depends on the mix of spellings. Run `python analysis/paper/changes.py --check` to verify this file.

## Reporting the result

A success means at least one accepted target name appeared in the list. The first column below gives the model-only count. The second uses the spelling rule. The comparison always uses 1,207 queries. The Arabic and English subsets contribute 494 and 713 queries respectively.

| Snowflake suggestions | Model | Mixed | Newly covered | Lost | Net |
|---:|---:|---:|---:|---:|---:|
| 2 | 994 | 973 | 74 | 95 | −21 |
| 3 | 1,038 | 1,069 | 60 | 29 | +31 |
| 5 | 1,075 | 1,118 | 51 | 8 | +43 |
| 10 | 1,125 | 1,150 | 29 | 4 | +25 |

The benchmark covers 394 place records, including 301 Dubai areas and 74 Ajman districts. Each query is a recorded spelling, including capitalization variants. These are offline tests. They measure availability of an accepted name and cannot establish gains in clicks, navigation or real-world accuracy.

**Suggested credit**<br>
Source: [Taza Research](https://taza.ae/research/), [When a spelling match helps](https://github.com/taza-ae/uae-place-names-bench/tree/main/analysis/paper), 30 December 2026. Chart and analysis CC BY 4.0. Indicate changes if you adapt them. See [original data credits](../../LICENSE-DATA.md).

## Files and methods

| File | Unit and interpretation |
|---|---|
| [capacity.csv](capacity.csv) | 90 model and list-length combinations. Original, mixed and spelling-only coverage. Net equals gains minus losses. |
| [query_outcomes.csv](query_outcomes.csv) | 12,070 model and query combinations. For each k, model_k, hybrid_k and letters_k are success indicators. Join on direction and query ID to the [retrieval files](../../bench/retrieval/). |
| [weighting.csv](weighting.csv) | 320 comparisons. For place, family and case-folded spellings, average over the queries in each group first. Then give each group equal weight. Case folding is a grouping rule only. |
| [intervals.csv](intervals.csv) | 20 paired family bootstrap summaries. Point estimates and bounds are changes in percentage points. |
| [leave_one_family_out.csv](leave_one_family_out.csv) | 4,760 checks, one omitted family at a time. The final column counts the net gain across remaining queries. |
| [paper-inputs.sha256](paper-inputs.sha256) | Input checksums, including the original archived rankings and the two-slot decisions. |

For source and family comparisons, three ambiguous spellings are excluded. Those are *Mushrif*, *مشرف* and *Yas Island*. This leaves 1,204 queries, 393 represented place IDs and 238 families. The [source inventory](../../SOURCES.md) and [construction rules](../../METHOD.md) explain how the records, names, families and hard negatives were assembled. Family labels come from simplified English names and can group unrelated places or miss related ones. Independent review of the full Arabic inventory is still outstanding.

The resampling check draws 238 families with replacement, keeping all their queries. The change in each draw is the sum of paired differences divided by the number of sampled queries, multiplied by 100. The 2.5th and 97.5th percentiles use nearest ranks among 10,000 draws, seed 20261230. There is no correction for multiple comparisons. These are descriptive sensitivity checks given the available families.

## Reproduce from the repository root

Python 3.9 or later, standard library only. The commands recompute the scores from saved rankings and verify the published tables without writing any new data. No model downloads are required.

```sh
python3 tools/build.py --check
python3 tools/results_table.py --check
python3 analysis/shortlist/reproduce.py --check
python3 analysis/paper/sensitivity.py --check
python3 -m unittest discover -s tests
```

Omit `--check` on the fourth command to regenerate the five paper tables. Run `python3 analysis/paper/figure.py` to regenerate the SVG. [The independent rank check](../../tests/test_paper.py) derives gains and losses directly from the first correct rank and the position of the lexical candidate. The [pinned input revision](https://github.com/taza-ae/uae-place-names-bench/tree/8375c6bb0f93633bc61815c9052a02dee941a45b) predates this analysis.

[Dataset DOI](https://doi.org/10.5281/zenodo.25594806) · [Original results and model identifiers](../../results/RESULTS.md) · [Local task definitions](../../mteb/) · [BibTeX for this paper](paper.bib)

The DOI identifies the underlying dataset. Cite the working paper separately. The two evaluation tasks run locally with MTEB and remain outside its official task collection.
