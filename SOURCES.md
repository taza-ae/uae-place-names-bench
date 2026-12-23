# Sources

Every name in this benchmark is copied from a list that a government body published as open data. Nothing comes from
GeoNames, Wikidata, OpenStreetMap or a web search.

| Part | Places | Publisher and list | Read from | Terms |
|---|---:|---|---|---|
| Dubai areas | 301 | Dubai Land Department and Dubai Municipality: the area list and the name fields of eight open registers on the [Dubai Data portal](https://data.dubai/) | Taza's [dubai-area-names](https://github.com/taza-ae/dubai-area-names) release v1.1.1, files `data/areas.csv` and `data/variants.csv`, copied unchanged into [`sources/dubai-area-names/`](sources/dubai-area-names/) | Dubai Open Data Licence |
| Ajman districts | 74 | Department of Land and Real Estate Regulation, Government of Ajman: seven tables on the [Ajman open data portal](https://data.ajman.ae/) | The portal's public API, with [`tools/fetch_ajman.py`](tools/fetch_ajman.py). Only the four name fields are read, grouped and counted: [`sources/ajman/name_pairs.csv`](sources/ajman/name_pairs.csv). The table ids, the portal's licence field and the day of reading are in [`sources/ajman/FETCHED.json`](sources/ajman/FETCHED.json) | CC BY 4.0 on each table |
| Emirates and other places | 19 | UK Permanent Committee on Geographical Names: [Toponymic Factfile, United Arab Emirates](https://www.gov.uk/government/publications/toponymic-factfiles), September 2023 | Copied by hand from two tables of the PDF: [`sources/pcgn/places.csv`](sources/pcgn/places.csv), notes in [`sources/pcgn/README.md`](sources/pcgn/README.md) | Open Government Licence v3.0 |

## What each source gives

- **Dubai.** The Land Department's area list gives one English and one Arabic name for each of 301 areas. The
  registers then write the same areas in other ways: upper case, other transliterations, Municipality community
  names. `dubai-area-names` files each spelling under its area with the number of register rows that use it. The three
  island areas also carry the PCGN spellings (Nakhlat Jumayrā and others).
- **Ajman.** The land tables name the district of every row in English and in Arabic. A district is taken as one
  place with every spelling the tables use for it. Ajman's `districts-area` table is not used: the portal states no
  licence for it.
- **PCGN factfile.** The seven emirates and twelve other places (cities, towns, islands), each with the BGN/PCGN
  romanization, the Arabic name, the English conventional name where one exists and the variant spellings.

## Not used, and why

- **GeoNames and Wikidata.** Large general gazetteers built from them already exist for Arabic place names (see
  "Other work" in the README). This benchmark is about how official registers write names.
- **Abu Dhabi, Sharjah, Ras Al Khaimah, Fujairah and Umm Al Quwain district lists.** We found no open list with both
  scripts and a stated licence. They will be added when one is found; the emirates themselves and their main towns
  are in through the PCGN factfile.
- **Master communities, projects and buildings.** They are names of developments, not of places on an official list
  of areas, and are outside this benchmark.
- **Names of people or companies.** None of the sources' person or company fields is read.
