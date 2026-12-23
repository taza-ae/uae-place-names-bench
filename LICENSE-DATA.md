# Licence of the data and the documentation

The code is under the MIT licence, see [LICENSE](LICENSE). This file covers everything else.

## What is Taza's

The place ids, the grouping of spellings under one place, the sibling families, the queries, the relevance
judgements, the labelled pairs, the results and the documentation are the work of Taza (https://taza.ae/) and are
released under the **Creative Commons Attribution 4.0 International licence (CC BY 4.0)**:
https://creativecommons.org/licenses/by/4.0/

You may copy, share and adapt them for any purpose, including commercial use, if you give credit. In an app, a
leaderboard, a model card or an AI product this line with its link is enough:

> Source: Taza (https://taza.ae), uae-place-names-bench, CC BY 4.0

Say if you changed them. Nothing is asked beyond these licences.

## The names themselves

A place name is a fact, and the lists the names come from stay under their publishers' terms. If you copy the names
out of this repository, credit the publisher of each part as well.

| Part | Files | Publisher | Terms |
|---|---|---|---|
| Dubai areas, 301 places | `sources/dubai-area-names/`, rows with `source = dubai-area-names` | Dubai Land Department and Dubai Municipality, open data on the Dubai Data portal (https://data.dubai/), by way of Taza's [dubai-area-names](https://github.com/taza-ae/dubai-area-names) v1.1.1 | Dubai Open Data Licence. Credit the Dubai Land Department and Dubai Municipality; do not suggest they endorse your work. |
| Ajman districts, 74 places | `sources/ajman/`, rows with `source = ajman-open-data` | Department of Land and Real Estate Regulation, Government of Ajman, on the Ajman open data portal (https://data.ajman.ae/) | CC BY 4.0, as stated on each of the seven tables listed in `sources/ajman/FETCHED.json`. |
| Emirates and other places, 19 places | `sources/pcgn/`, rows with `source = pcgn-factfile` | UK Permanent Committee on Geographical Names, Toponymic Factfile: United Arab Emirates (September 2023) | © Crown copyright, Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). "Contains public sector information licensed under the Open Government Licence v3.0." |

This repository holds names, ids and counts of rows only. It holds no rows of any register.

None of the publishers named here has reviewed or endorsed this work.
