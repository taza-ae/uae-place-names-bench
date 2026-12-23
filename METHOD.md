# Method

How the files in `data/` and `bench/` are made from `sources/`. One script does it,
[`tools/build.py`](tools/build.py), with the standard library only. Two runs give the same bytes, and
`python tools/build.py --check` fails if the files on disk differ from what the sources give.

## 1. Places

A place is one entry of an official list.

- **Dubai.** One place per area of the Dubai Land Department area list (301). Its official names are the
  Department's English and Arabic names. Its other spellings are all rows of `variants.csv` of dubai-area-names with
  `kind = area`: what the Land Department's registers and the Municipality's community list write for the same area.
  Master communities are not read.
- **Ajman.** The land tables carry an English and an Arabic district name on each row. We count each combination,
  keep those with letters of the right script in each field, and drop a combination used on one row only or on under
  5% of the rows of its Arabic name: such rows are slips of the register, for example a district filed under a
  neighbour's English name. The combinations left are joined into places: two spellings belong to one place if a
  kept combination links them. The official name of a place is its most used spelling in each script. The build stops
  if spellings with different numbers ("Jurf 1", "Jurf 2") would fall into one place. Sector names (East, Mid,
  Northern) are not read: they are direction words, not places.
- **PCGN factfile.** One place per row of the two tables copied. The official English name is the conventional name
  where the factfile gives one (Abu Dhabi) and the romanization where it does not (Kalbā). The romanization, the
  conventional name and the variant names are all kept as spellings.

A spelling is kept as written: case, hamza forms, the two ways of writing a final ta marbuta or ya, and digits stay
as the register has them. Only outer spaces are removed and inner runs of spaces made one.

## 2. Families and siblings

`family` is the English name in lower case, without accents, without the words first to tenth, north, south, east,
west (and their -ern forms), new, old, and without numbers. Places that share a family are siblings: Al Barsha
First, Al Barsha Second and Al Barsha South Fourth; Jurf 1 and Jurf 2. The family is used for the analysis of errors
and never for the judgements.

The family is taken from the official English name as written, so two spellings of one root (Al Barsha, Al Barshaa)
make two families. The count of siblings is therefore a lower bound.

## 3. Retrieval task

For each direction:

- **Documents:** every distinct official name in the document script. Two places with the same official name in that
  script share one document.
- **Queries:** every distinct spelling in the query script, official or not. A spelling used for two places is one
  query with two answers.
- **Judgements:** a query is relevant to the documents of the places it is a spelling of, and to no other.

Upper-case and mixed-case forms of one English name are separate queries, because registers do write both and a
matcher meets both.

## 4. Pair task

- **Positives:** for each place, every Arabic spelling with every English spelling, one English spelling per
  case-insensitive form. Places whose official name is shared with another place, and spellings used for two places,
  are left out, so that a label cannot be argued with.
- **Hard negatives:** each positive gets up to two. In `nearest_english` the Arabic spelling is paired with the
  official English name of the other place whose English name is most similar; in `nearest_arabic` the English
  spelling is paired with the official Arabic name of the other place whose Arabic name is most similar. Similarity
  is the Jaccard overlap of character trigrams of the folded names. A candidate that shares any spelling with the
  place is skipped. Most negatives are therefore siblings or names one letter apart.

## 5. Scores

- **Retrieval:** nDCG@10 is the main score, as in MTEB. `bench.py` also gives MRR@10, the share of queries whose
  first answer is right, and the share with a right answer in the first ten.
- **Pairs:** average precision of the similarity as a detector of "same place" is the main score (`max_ap` in MTEB).
  `bench.py` also gives the best accuracy a single threshold reaches.
- **Siblings:** `tools/results_table.py` splits the first-answer rate by whether the place has a sibling, and counts
  how many wrong first answers are a sibling of the right place.

## 6. The baseline with no model

[`baselines/lexical.py`](baselines/lexical.py) writes each Arabic name in Latin letters with a fixed table of one
string per letter, then ranks by the cosine of character-trigram vectors weighted by rarity. It knows no vowels and
does not know that الاولى means First. It marks what letters alone achieve.

## 7. Embedding models

[`mteb/run_local.py`](mteb/run_local.py) loads each model with `mteb.get_model`, so that it runs with the prompts
MTEB registers for it, and evaluates the two task classes in [`mteb/`](mteb/) on the local copy of the dataset that
[`tools/build_hf.py`](tools/build_hf.py) lays out. MTEB's scores are saved whole, and the ten best documents per
query are kept so that `bench.py` can score every run again. `tools/results_table.py --check` fails if the two
scorers differ by more than 0.002 in nDCG@10.

## 8. Checks before a release

- `python tools/build.py --check`
- `python -m unittest discover -s tests`: ids are unique, every query has an answer, every judgement points at an
  existing document, both scripts are where they should be, no pair is both positive and negative, the scorer gives
  known values on small cases, and the published baseline is reproduced.
- `python tools/results_table.py --check`

## 9. Limits

- **Two emirates in depth.** Dubai and Ajman have district-level lists; the other five emirates are present as
  emirates and main towns only.
- **Official lists only.** Everyday names that no list carries (Marina for Marsa Dubai) are not here: this benchmark
  does not test them.
- **The Arabic has not had a native speaker's review.** The names are copied, not written by us, but the choice of
  which spellings belong together in Ajman is ours.
- **Small.** 394 places. A model can be right on all of them and still fail on streets, buildings or people's
  names.
- **Registers contain mistakes.** A spelling mistake in a register is kept as a query when it is clearly the same
  place; that is part of the task.
