# Results

Made by `tools/results_table.py` from the files in `results/top10/` and `results/mteb/`. Do not edit by hand.

10 open embedding models and one baseline with no model, on 494 Arabic
queries, 713 English queries and 1,738 labelled pairs. The models
were run through MTEB 2.28.15 with `mteb/run_local.py`, each with the prompts MTEB registers for it.

## Main table

nDCG@10 is the main score of the retrieval task, average precision the main score of the pair task.

| Model | Size | Arabic → English nDCG@10 | English → Arabic nDCG@10 | Same place or not, AP |
|---|---:|---:|---:|---:|
| [Snowflake/snowflake-arctic-embed-l-v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 568M | 0.850 | 0.820 | 0.725 |
| [sentence-transformers/LaBSE](https://huggingface.co/sentence-transformers/LaBSE) | 471M | 0.839 | 0.735 | 0.743 |
| [mzahran1/arabic-english-e5-small-retrieval-v2](https://huggingface.co/mzahran1/arabic-english-e5-small-retrieval-v2) | 118M | 0.840 | 0.706 | 0.791 |
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | 568M | 0.768 | 0.765 | 0.744 |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 596M | 0.743 | 0.686 | 0.843 |
| [intfloat/multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 560M | 0.689 | 0.725 | 0.792 |
| [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 118M | 0.729 | 0.667 | 0.769 |
| [intfloat/multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 278M | 0.767 | 0.559 | 0.722 |
| [Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2](https://huggingface.co/Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2) | 135M | 0.313 | 0.247 | 0.566 |
| [sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 118M | 0.182 | 0.250 | 0.664 |
| No model: letter table and character trigrams |  | 0.527 | 0.551 | 0.603 |

## Siblings

220 of the 394 places have a sibling: a place whose name differs only by an ordinal, a number or a
direction (Al Barsha First, Al Barsha Second). Both directions together.

| Model | First answer right, places with a sibling | First answer right, places without | Wrong first answers that are a sibling |
|---|---:|---:|---:|
| [Snowflake/snowflake-arctic-embed-l-v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 79.2% | 65.0% | 1.2% (4 of 329) |
| [sentence-transformers/LaBSE](https://huggingface.co/sentence-transformers/LaBSE) | 71.6% | 60.6% | 0.7% (3 of 403) |
| [mzahran1/arabic-english-e5-small-retrieval-v2](https://huggingface.co/mzahran1/arabic-english-e5-small-retrieval-v2) | 71.2% | 56.8% | 0.0% (0 of 427) |
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | 67.8% | 55.8% | 0.7% (3 of 454) |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 66.9% | 44.2% | 3.2% (17 of 524) |
| [intfloat/multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 66.9% | 50.9% | 0.8% (4 of 487) |
| [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 62.8% | 46.9% | 0.4% (2 of 536) |
| [intfloat/multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 64.3% | 37.6% | 0.7% (4 of 577) |
| [Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2](https://huggingface.co/Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2) | 20.3% | 13.0% | 2.8% (28 of 1002) |
| [sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 14.9% | 8.6% | 0.2% (2 of 1062) |
| No model: letter table and character trigrams | 32.0% | 46.7% | 11.1% (82 of 740) |

## Names no model gets right first

82 of the 1,207 queries get no right first answer from any of the 10 models; the baseline without a model gets 33 of these 82. 28 queries are answered right first by every model.

| Query | Right answer | Right first in the baseline |
|---|---|---|
| أم المؤمنين | Um Almoameneen | no |
| الرقة | Al Rega | no |
| السلع | As Sila‘ | yes |
| الشمال | Al-Shumaal | no |
| الصناعيه | Al Sanaiyya | no |
| الضاحيه الجديده | Al-Dzahiyyah Al-Jadeedah | yes |
| العذبة | AL Athbah | yes |
| العسبق | Al Asbaq | yes |
| الميدان | Almeydan | yes |
| الواجهة البحرية | Al Wajehah Al Bhariyah | yes |
| الوحيدة | Al Waheda | yes |
| الوحيده | Al Waheda | no |
| الورقاء الأولى | Al Warqa First | yes |
| الورقاء الاولى | Al Warqa First | yes |
| الورقاء الثانية | Al Warqa Second | no |
| الورقاء الثانيه | Al Warqa Second | no |
| الوصل | Al Wasl | yes |
| ام المؤمنين | Um Almoameneen | no |
| جميرا باي | Island 2 | no |
| مدينة المطار | Madinat Al Mataar | no |
| نخلي | Anakhali | no |
| AL ATHBAH | العذبة | no |
| AL Athbah | العذبة | no |
| AL FAGAA | الفقع | yes |
| AL FAGA`A | الفقع | yes |
| AL HEBIAH SECOND | الحبيه الثانية | no |
| AL HEBIAH THIRD | الحبية الثالثة | no |
| AL QOUZ IND.FOURTH | القوز الصناعيه الرابعه | no |
| AL QOUZ IND.THIRD | القوز الصناعيه الثالثه | no |
| AL QOUZE IND.FIRST | القوز الصناعيه الاولى | no |
| AL QOUZE IND.FOURTH | القوز الصناعيه الرابعه | no |
| AL QOUZE IND.THIRD | القوز الصناعيه الثالثه | no |
| AL QUOZ IND. THIRD | القوز الصناعيه الثالثه | no |
| AL QUSAIS IND. FIRST | القصيص الصناعيه الاولى | no |
| AL QUSAIS IND. SECOND | القصيص الصناعيه الثانيه | no |
| AL SOUQ AL KABEER | السوق الكبير | yes |
| AL WAJEHA AL BAHRIAH | الواجهة البحرية | yes |
| AL WARQA'A THIRD | الورقاء الثالثه | no |
| AL WARQA`A THIRD | الورقاء الثالثه | no |
| AL WASL | الوصل | yes |
| AL WUHEIDA | الوحيده | no |
| ALEYAS | العياص | yes |
| Aalia | العالية | yes |
| Aamra | العامرة | yes |
| Al Asbaq | العسبق | yes |
| Al Athbah | العذبة | no |
| Al Eyas | العياص | yes |
| Al Faga'A | الفقع | yes |
| Al Hebiah Second | الحبيه الثانية | no |
| Al Merkadh | المركاض | yes |
| Al Sanaiyya | الصناعيه | no |
| Al Sil‘ | السلع | no |
| Al Suq Al Kabeer | السوق الكبير | yes |
| Al Waheda | الوحيده | no |
| Al Wajehah Al Bhariyah | الواجهة البحرية | no |
| Al Warqa First | الورقاء الاولى | no |
| Al Warqa Second | الورقاء الثانيه | no |
| Al Warqa Third | الورقاء الثالثه | no |
| Al Wasl | الوصل | yes |
| Al-Dzahiyyah Al-Jadeedah | الضاحيه الجديده | yes |
| Al-Murar Qadeem | المرر القديم | no |
| Al-Mustashfa West | المستشفى غرب | yes |
| Al-Shumaal | الشمال | no |
| Almeydan | الميدان | yes |
| As Sila‘ | السلع | no |
| As Sil‘ | السلع | no |
| JUMEIRA BAY | جزيرة 2 | no |
| Jabal Ali | جبل على | no |
| Jezirat Yas | سير بني ياس | no |
| Juzur al 'Alam | جزر العالم | no |
| MADINAT AL MATAAR | مدينة المطار | no |
| MADINAT LATIFA | مدينة لطيفة | no |
| Madinat Al Mataar | مدينة المطار | no |
| NADD HESSA | ند حصة | yes |
| NADD SHAMMA | ند شما | yes |
| Nad Shamma | ند شما | yes |
| Nadd Hessa | ند حصة | yes |
| OUD AL MUTEENA | عود المطينة | no |
| Palm Jumeirah | نخلة جميرا | no |
| Sila | السلع | no |
| Yaraah | يراح | yes |
| Yās | جزيرة ياس | yes |

## Every direction

| Model | Direction | nDCG@10 | MRR@10 | First answer right | In the first ten |
|---|---|---:|---:|---:|---:|
| [Snowflake/snowflake-arctic-embed-l-v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | Arabic → English | 0.850 | 0.821 | 75.9% | 93.9% |
| [Snowflake/snowflake-arctic-embed-l-v2.0](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | English → Arabic | 0.820 | 0.786 | 70.5% | 92.7% |
| [sentence-transformers/LaBSE](https://huggingface.co/sentence-transformers/LaBSE) | Arabic → English | 0.839 | 0.804 | 72.3% | 94.3% |
| [sentence-transformers/LaBSE](https://huggingface.co/sentence-transformers/LaBSE) | English → Arabic | 0.735 | 0.698 | 62.7% | 85.1% |
| [mzahran1/arabic-english-e5-small-retrieval-v2](https://huggingface.co/mzahran1/arabic-english-e5-small-retrieval-v2) | Arabic → English | 0.840 | 0.808 | 74.3% | 93.9% |
| [mzahran1/arabic-english-e5-small-retrieval-v2](https://huggingface.co/mzahran1/arabic-english-e5-small-retrieval-v2) | English → Arabic | 0.706 | 0.663 | 57.9% | 84.6% |
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | Arabic → English | 0.768 | 0.725 | 62.8% | 90.5% |
| [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | English → Arabic | 0.765 | 0.720 | 62.1% | 90.7% |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Arabic → English | 0.743 | 0.699 | 61.1% | 88.5% |
| [Qwen/Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | English → Arabic | 0.686 | 0.637 | 53.4% | 83.9% |
| [intfloat/multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | Arabic → English | 0.689 | 0.641 | 55.5% | 84.0% |
| [intfloat/multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | English → Arabic | 0.725 | 0.690 | 62.6% | 83.5% |
| [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | Arabic → English | 0.729 | 0.681 | 58.1% | 88.1% |
| [intfloat/multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | English → Arabic | 0.667 | 0.622 | 53.9% | 81.2% |
| [intfloat/multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | Arabic → English | 0.767 | 0.724 | 63.8% | 90.1% |
| [intfloat/multilingual-e5-base](https://huggingface.co/intfloat/multilingual-e5-base) | English → Arabic | 0.559 | 0.518 | 44.2% | 69.0% |
| [Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2](https://huggingface.co/Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2) | Arabic → English | 0.313 | 0.266 | 18.4% | 46.4% |
| [Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2](https://huggingface.co/Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2) | English → Arabic | 0.247 | 0.215 | 16.0% | 35.0% |
| [sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | Arabic → English | 0.182 | 0.146 | 9.3% | 30.2% |
| [sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | English → Arabic | 0.250 | 0.205 | 13.9% | 40.0% |
| No model: letter table and character trigrams | Arabic → English | 0.527 | 0.475 | 39.5% | 69.8% |
| No model: letter table and character trigrams | English → Arabic | 0.551 | 0.491 | 38.1% | 74.5% |

## How the figures were checked

- The retrieval figures above are computed by `bench.py` from the ten best documents kept for every query. For the
  embedding models they are compared with MTEB's own nDCG@10 in `results/mteb/`; `tools/results_table.py --check`
  fails if any differs by more than 0.002.
- Average precision of the pair task is MTEB's `max_ap` for the embedding models and `bench.py`'s for the baseline
  with no model.
- These scores show how these models rank and match the names in this set. They are not a ranking of the models in
  general.
