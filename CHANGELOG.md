# Changelog

## 30 December 2026 · Analysis

- Published [a working paper](analysis/paper/) on lengths 2 through 10 with a paired family bootstrap, source comparisons, per-query outcomes, a reusable chart and independent rank checks. The original data are unchanged.

- Added [a two-suggestion comparison](analysis/shortlist/) for all ten archived model runs and clarified the upstream status of the two tasks. The dataset and original rankings are unchanged.

## 1.0.2 (24 December 2026)

- Hugging Face: the `places` and `names` tables open again. They were CSV among JSON lines, and the loader read them as
  JSON and stopped. Every config is JSON lines now.
- `data/names.csv`: `seen_in` names the registers in words, not by the table names of the portals.
- No change in the names, the benchmark files or the results.

## 1.0.1 (24 December 2026)

- First release archived on Zenodo, with a DOI. No change in the data, the benchmark files or the results.
- The MTEB task classes point to the published revision of the Hugging Face dataset.

## 1.0.0 (23 December 2026)

First edition.

- 394 places: 301 areas of Dubai (dubai-area-names v1.1.1), 74 districts of Ajman (seven open tables of the
  Department of Land and Real Estate Regulation, read on 23 December 2026) and 19 emirates and other places of the
  PCGN toponymic factfile of September 2023.
- 715 English and 495 Arabic spellings; 220 places have a sibling.
- Retrieval task in two directions (494 Arabic and 713 English queries, 393 documents each) and a pair task of
  1,738 labelled pairs.
- Scorer, MTEB task classes, a baseline without a model and results of open embedding models.
